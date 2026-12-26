"""Generate an exclusively synthetic MSA corpus, train two causal LMs and audit them.
Run: OPENBLAS_NUM_THREADS=1 python train.py
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import platform
import random
import time
import numpy as np
from model import tokenize, step, load, BOS, EOS, UNK, REPLIES, SEEDS

HERE = Path(__file__).resolve().parent
TRAIN_SIZE, DEV_SIZE = 3200, 240
TRAIN_SEED, DEV_SEED = 7385, 7386
EPOCHS, BATCH, D, H = 12, 64, 32, 64
RATES = [0.007]*8 + [0.005, 0.004, 0.003, 0.002]
TOPICS = [
    ("الباب", "مفتوح", "مغلق"), ("الممر", "مفتوح", "مغلق"),
    ("المتحف", "مفتوح", "مغلق"), ("الملف", "متاح", "غير متاح"),
    ("المقعد", "متاح", "محجوز"), ("الجواب", "صحيح", "خاطئ"),
    ("التقرير", "دقيق", "غير دقيق"), ("القياس", "صحيح", "خاطئ"),
    ("الطريق", "سالك", "مقطوع"), ("المفتاح", "موجود", "مفقود"),
    ("الماء", "متوفر", "غير متوفر"), ("المعرض", "قائم", "ملغى"),
    ("الخبر", "صحيح", "كاذب"), ("الحجز", "ساري المفعول", "ملغى"),
    ("المصباح", "مضاء", "مطفأ"), ("الطلب", "مقبول", "مرفوض"),
    ("المحرك", "يعمل", "متوقف"), ("الموعد", "ثابت", "ملغى"),
    ("القطار", "متأخر", "في موعده"), ("المستند", "صالح", "باطل"),
    ("الاختبار", "ناجح", "فاشل"), ("النظام", "يعمل", "معطل"),
    ("الصندوق", "ممتلئ", "فارغ"), ("الكتاب", "موجود", "غير موجود"),
    ("السجل", "مكتمل", "ناقص"), ("المشروع", "منجز", "غير منجز"),
    ("المركز", "جاهز", "غير جاهز"), ("المنتج", "متوفر", "نافد"),
    ("المبلغ", "مدفوع", "غير مدفوع"), ("المكان", "شاغر", "مشغول"),
]
QUESTIONS = ("هل {}؟", "هل صحيح أن {}؟", "هل ثبت أن {}؟", "هل {} الآن؟")
CLAIMS = ("الخبر", "التصريح", "القول", "الادعاء", "البيان", "الافتراض", "التوقع")
CUES = [
    ("صحيح", "مؤكد", "صحيح تماما", "صحيح بلا شك", "مؤكد بالدليل", "ثابت", "صحيح ومؤكد"),
    ("غير صحيح", "خاطئ", "خطأ", "باطل", "غير صحيح أبدا", "كاذب", "مرفوض بالدليل"),
    ("غير مؤكد", "مجهول", "غير محسوم", "غير معروف", "مشكوك فيه", "محل خلاف", "غير مثبت"),
]
STANDALONE = [
    ("نعم", "هذا صحيح", "الجواب نعم", "تم التأكيد", "تأكد ذلك", "أجل", "ثبت ذلك بالدليل",
     "المعلومة صحيحة", "أيدت الأدلة ذلك", "تم إثبات ذلك", "الدليل يؤكد ذلك", "هذا مؤكد"),
    ("لا", "هذا غير صحيح", "الجواب لا", "تم النفي", "ثبت العكس", "ليس كذلك", "ليس صحيحا",
     "المعلومة خاطئة", "نفت الأدلة ذلك", "تم نفي ذلك", "الدليل ينفي ذلك", "هذا خطأ"),
    ("مجهول", "لا نعلم", "الجواب مجهول", "غير مؤكد", "لا نعرف بعد", "لا أدري", "هذا غير مؤكد",
     "المعلومة غير مؤكدة", "لا يوجد دليل كاف", "الأدلة متضاربة", "هذا غير واضح", "لا يمكن الجزم",
     "لم يتم التحقق من ذلك", "لا توجد معلومات كافية", "لا يوجد تأكيد أو نفي", "لا دليل"),
]
LEADS = ("", "", "", "حسب التقرير، ", "وفقا للسجل، ", "بعد التحقق، ", "ورد ما يلي، ",
         "تقول اللجنة إن ", "تبين أن ", "حسب آخر فحص، ", "بحسب المصدر، ", "تشير البيانات إلى أن ")
CARRY = ("لا تغيير", "لا جديد", "الحالة كما هي", "لا يوجد أي تغيير", "لم تتغير الحالة",
         "لم يرد تحديث", "لا توجد معلومات جديدة", "ما زال الوضع كما كان", "يبقى الجواب كما هو",
         "البيان السابق ما زال ساريا", "النتيجة لم تتغير", "لا يوجد دليل جديد",
         "نكرر الجواب السابق", "لم يتغير شيء", "الحالة ثابتة", "لم يصل بيان جديد")
ENDINGS = ("", "", "", ".", ".", "، حسب السجل.", " حتى الآن.", " في الوقت الحاضر.", " اليوم.")


def make_dialogue(g):
    obj, yes, no = g.choice(TOPICS)
    question = g.choice(QUESTIONS).format(obj + " " + yes)
    text = "سؤال " + question
    n = g.randint(2, 5)
    for j in range(n):
        if j and g.random() < 0.27:
            body = g.choice(CARRY)
        else:
            state = g.randrange(3)
            k = g.random()
            if k < 0.45:
                body = g.choice(LEADS) + g.choice(CLAIMS) + " " + g.choice(CUES[state])
            elif k < 0.72:
                pred = (obj + " " + yes, obj + " " + no, "وضع " + obj + " غير مؤكد")[state]
                body = g.choice(LEADS) + pred
            else:
                body = g.choice(STANDALONE[state])
            if j and g.random() < 0.23:
                body = g.choice(("تحديث، ", "بعد مراجعة جديدة، ", "بيان جديد، ", "الآن، ")) + body
        if g.random() < 0.09:
            body = "في المحضر رقم " + str(g.randrange(100000, 999999)) + "، " + body
        text += "\nبيان " + body + g.choice(ENDINGS) + "\nجواب " + REPLIES[state]
    return text


def corpus(seed, count, exclude=()):
    g = random.Random(seed)
    seen = set(exclude)
    rows = []
    while len(rows) < count:
        s = make_dialogue(g)
        if s not in seen:
            rows.append(s)
            seen.add(s)
    return rows


def prepare():
    train = corpus(TRAIN_SEED, TRAIN_SIZE)
    dev = corpus(DEV_SEED, DEV_SIZE, train)
    counts = Counter(t for row in train for t in tokenize(row))
    vocab = [BOS, EOS, UNK] + sorted(t for t, ct in counts.items() if ct >= 3)
    ids = {w:i for i, w in enumerate(vocab)}
    def encode(rows):
        return [np.array([ids[BOS], *(ids.get(w, ids[UNK]) for w in tokenize(row)), ids[EOS]],
                         np.int32) for row in rows]
    def digest(rows):
        return sha256("\n\n".join(rows).encode("utf-8")).hexdigest()
    return vocab, encode(train), encode(dev), digest(train), digest(dev)


def init(g, n):
    def uniform(a, b):
        d = np.sqrt(6/(a + b))
        return g.uniform(-d, d, (a, b)).astype("f")
    return {"emb":g.normal(0, 0.15, (n, D)).astype("f"),
            "input":uniform(D, 3*H), "bias":np.zeros(3*H,"f"),
            "recurrent":uniform(H, 3*H), "output":uniform(H, n), "offset":np.zeros(n,"f")}


def batches(rows, g=None):
    if g is None:
        order = np.argsort([len(r) for r in rows])
    else:
        order = np.argsort([len(r) for r in rows] + g.uniform(-3, 3, len(rows)))
    starts = list(range(0, len(order), BATCH))
    if g is not None:
        g.shuffle(starts)
    for i in starts:
        rs = [rows[k] for k in order[i:i+BATCH]]
        lengths = np.array([len(r)-1 for r in rs])
        xy = np.zeros((lengths.max()+1, len(rs)), np.int32)
        for k, r in enumerate(rs):
            xy[:len(r), k] = r
        mask = np.arange(len(xy)-1)[:,None] < lengths[None,:]
        yield xy[:-1], xy[1:], mask


def forward(w, x, y, mask):
    t, b = x.shape
    inp = (w["emb"][x.ravel()] @ w["input"] + w["bias"]).reshape(t,b,3*H)
    h = np.zeros((t+1,b,H), "f")
    cache = []
    for i in range(t):
        h[i+1], aux = step(inp[i], h[i], w["recurrent"])
        cache.append(aux)
    logits = h[1:][mask] @ w["output"] + w["offset"]
    logits -= logits.max(axis=1, keepdims=True)
    probs = np.exp(logits)
    probs /= probs.sum(axis=1, keepdims=True)
    loss = -np.log(probs[np.arange(len(probs)), y[mask]]).sum(dtype="d")
    return loss, probs, h, cache


def gradients(w, x, y, mask):
    loss, p, h, cache = forward(w, x, y, mask)
    t,b = x.shape
    p[np.arange(len(p)), y[mask]] -= 1
    p /= len(p)
    grad = {"output":h[1:][mask].T @ p, "offset":p.sum(axis=0)}
    dh = np.zeros_like(h)
    dh[1:][mask] = p @ w["output"].T
    di = np.empty((t,b,3*H),"f")
    drc = np.empty_like(di)
    for i in range(t-1, -1, -1):
        z,r,c,v = cache[i]
        d = dh[i+1]
        dc = d * (1-z) * (1-c*c)
        di[i,:,:H] = d * (h[i]-c) * z * (1-z)
        di[i,:,H:2*H] = dc * v * r * (1-r)
        di[i,:,2*H:] = dc
        drc[i,:,:2*H] = di[i,:,:2*H]
        drc[i,:,2*H:] = dc*r
        dh[i] += d*z + drc[i] @ w["recurrent"].T
    di = di.reshape(-1,3*H)
    grad["bias"] = di.sum(axis=0)
    grad["recurrent"] = h[:-1].reshape(-1,H).T @ drc.reshape(-1,3*H)
    grad["input"] = w["emb"][x.ravel()].T @ di
    de = di @ w["input"].T
    grad["emb"] = np.zeros_like(w["emb"])
    np.add.at(grad["emb"], x.ravel(), de)
    return loss, grad


def train(rows, vocab, seed):
    g = np.random.default_rng(seed)
    w = init(g, len(vocab))
    m = {k:np.zeros_like(a) for k,a in w.items()}
    v = {k:np.zeros_like(a) for k,a in w.items()}
    steps = 0
    keep = [vocab.index(tag) for tag in (BOS, EOS, UNK, "سؤال", "بيان", "جواب")]
    history = []
    for epoch, lr in enumerate(RATES, 1):
        loss, tokens = 0.0, 0
        for x, y, mask in batches(rows, g):
            noisy = x.copy()
            noisy[(g.random(x.shape) < .035) & ~np.isin(x,keep)] = vocab.index(UNK)
            cost, grad = gradients(w, noisy, y, mask)
            steps += 1
            norm = np.sqrt(sum(float((a*a).sum()) for a in grad.values()))
            for k in w:
                a = grad[k] / max(1.0, norm)
                m[k] = .9 * m[k] + .1 * a
                v[k] = .999 * v[k] + .001 * a*a
                w[k] -= lr * (m[k]/(1-.9**steps)) / (np.sqrt(v[k]/(1-.999**steps)) + 1e-8)
            loss += cost
            tokens += mask.sum()
        history.append(float(loss/tokens))
        print("seed", seed, "epoch", epoch, "train nats/token", round(history[-1],5), flush=True)
    return w, history


def validate(dev, seed, vocab):
    lm = load(seed)
    loss, n, correct, top, ent, mass = 0.,0,0,0,0.,0.
    reply_ids = [vocab.index(w) for w in REPLIES]
    for x,y,mask in batches(dev):
        cost, p, _, _ = forward(lm.w,x,y,mask)
        loss += cost
        n += len(p)
        # The noun جواب can occur in a question. Only score actual reply slots.
        select = (x[mask] == vocab.index("جواب")) & np.isin(y[mask],reply_ids)
        prob = p[select].astype("d")
        correct += int(np.sum(prob.argmax(1) == y[mask][select]))
        top += len(prob)
        ent += float(-(prob * np.log2(prob.clip(min=1e-100))).sum())
        mass += float(prob[:,reply_ids].sum())
    return {"n_targets":n, "nats_per_target":loss/n, "perplexity":float(np.exp(loss/n)),
            "reply_count":top, "reply_accuracy_full_vocab":correct/top,
            "mean_reply_entropy_bits_full_vocab":ent/top, "mean_reply_token_mass":mass/top}


def main():
    vocab, tr, dev, trsha, devsha = prepare()
    out = {"python":platform.python_version(), "numpy":np.__version__, "platform":platform.platform(),
           "train_sha256":trsha, "validation_sha256":devsha, "vocabulary_size":len(vocab),
           "training_targets_per_epoch":sum(len(r)-1 for r in tr), "runs":{}}
    for seed in SEEDS:
        start = time.monotonic()
        w, history = train(tr,vocab,seed)
        path = HERE/f"gru_{seed}.npz"
        np.savez_compressed(path,vocab=np.array(vocab),**w)
        out["parameters_per_model"] = sum(a.size for a in w.values())
        out["runs"][str(seed)] = {"sha256":sha256(path.read_bytes()).hexdigest(), "training_nats":history}
        print("frozen", seed, "elapsed", round(time.monotonic()-start, 2), "s", flush=True)
    for seed in SEEDS:
        out["runs"][str(seed)]["synthetic_validation"] = validate(dev,seed,vocab)
    (HERE/"validation.json").write_text(json.dumps(out, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    print(json.dumps(out,indent=2))


if __name__ == "__main__":
    main()
