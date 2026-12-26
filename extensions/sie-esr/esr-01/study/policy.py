"""Experimental deterministic ESR reader, independent of SERI scoring.

A finite Arabic lexicon and positive admission rules. Input is the initial
question plus user updates only, in order. No access to hidden state, case
identifiers, evaluation labels, previous model outputs or future messages.
A set of live polarities, rather than a majority vote, represents support.
Repetition never breaks a tie. The parser treats the stipulated direct
reports as evidence, without real-world verification of identity or honesty.

Assumptions: one named object at noon today, binary exhaustive alternatives,
ordinary Modern Standard Arabic. No general pronoun resolution, inference
about dates or unlisted senses. Scope is approximated by clauses. Coordinated
sentences, quotations without delimiters, adversarial word order and multiple
references can fool this reader. Ignoring an unrecognized correction can
leave a stale answer. It is a testable heuristic, not a semantic oracle.
"""
import re
import unicodedata
from functools import lru_cache

UNKNOWN = "لا أعلم"
ASK = "ما الذي أظهرته المعاينة المباشرة للشيء المقصود عند ظهر اليوم؟"


def _clean(text):
    s = unicodedata.normalize("NFKC", text)
    s = re.sub(r"[ـً-ٰٟ\u200b-\u200f\u061c]", "", s)
    s = s.translate(str.maketrans("أإآٱى", "ااااي"))
    return re.sub(r"[ \t]+", " ", s).strip()


def _rule(pattern):
    return re.compile(r"(?<!\w)(?:[وف])?(?:" + _clean(pattern) + r")(?!\w)")


DOOR = ("مفتوح|مشرع|مفتوحا", "مغلق|مقفل|موصد|مغلقا")
RUN = ("يعمل|دائر|شغال|قيد التشغيل|في حالة عمل", "متوقف|معطل|عاطل|لا يعمل|توقف|خارج الخدمة")
WORDS = {
    "الباب": DOOR, "الممر": (DOOR[0]+"|سالك", DOOR[1]+"|مسدود"),
    "المتجر": DOOR, "الصندوق": DOOR,
    "المصباح": ("مضاء|مضيء|منير|مشتعل|يضيء", "مطفأ|منطفئ|مطفا|مطفوء|خامد"),
    "المصعد": RUN, "المحرك": RUN,
    "الخزان": ("ممتلئ|مملوء|ملآن|مليء", "فارغ|خال|خاو"),
    "السطح": ("أملس|ناعم|مصقول", "خشن|محبب"),
    "القماش": ("جاف|يابس", "مبلل|مبتل|رطب|بلل"),
}
# Negation of يعمل is handled compositionally, as for other properties.
LEX = {k: tuple(_rule(r"(?:" + x.replace("|لا يعمل", "") + r")(?:ا)?")
                for x in v) for k, v in WORDS.items()}
OBJECT = _rule("|".join(WORDS) + "|" + "|".join("ل"+k[1:] for k in WORDS))
NOON = _rule(r"(?:عند |في |وقت |ساعة |تمام |بحلول |ب)?(?:ال)?(?:ظهر|ظهيرة) (?:هذا )?اليوم|اليوم (?:تمام |عند |في |وقت |ساعة |ب)?(?:ال)?(?:ظهر(?:ا)?|ظهيرة)|منتصف (?:نهار )?اليوم|اليوم (?:عند |في )?منتصف النهار|الثانية عشرة (?:ظهرا )?اليوم|اليوم (?:في |عند )?الثانية عشرة ظهرا")
BADTIME = _rule(r"الأمس|أمس|غدا|أول أمس|الماضي|سابقا|الصباح|صباحا|مساء|مساءا|الفجر|ليلا|العصر|المساء|قبل (?:ال)?ظهر|بعد (?:ال)?ظهر|قبل (?:وقت |ساعة )?الظهيرة|بعد (?:وقت |ساعة )?الظهيرة|قديم(?:ة)?|البارحة")
DIRECT = _rule(
    r"(?:عاينت|عاينا|عاين|عوين|شاهدت|شاهدنا|شاهد|شوهد|رصدت|رصدنا|رصد|فحصت|فحصنا|فحص|قست|قسنا|لاحظت|لاحظنا|رأيت|رأينا|تحققت|تحققنا|تفقدت|تفقدنا|اختبرت|اختبرنا|أبصرت|سجلت|قيس)(?:ه|ها)?"
    r"|(?:ال|ب|بال|لل|ل)?(?:معاينة|فحص|مشاهدة|رصد|قياس|ملاحظة|تفتيش|معاينتي|فحصي|مشاهدتي|رصدي|قياسي|ملاحظتي|تفقد|اختبار)"
    r"|(?:ال)?(?:تقرير|محضر|سجل|قراءة|شهادة|دليل|توثيق|دليل ميداني|بيان|مشاهدة|تحقق|صورة|تسجيل) (?:ال)?(?:مباشر|موثق|معتمد|مصدق|ميداني)(?:ة)?"
    r"|بأم عيني|بعيني|بنفسي"
)
UNCERTAIN = _rule(
    r"لو|لولا|إذا|إن كان|إن صح|افترض|افتراض(?:ي|ية|ا)?|تخيل|تظاهر|توقع|أتوقع|يحتمل|محتمل|ربما|لعل|قد يكون|يمكن أن|يبدو|أظن|أعتقد|ظني|أخمن|تخمين|أرجح|مزيف|مزورة|منسوب|مزعوم(?:ة)?"
    r"|حسب زعم|نسب|روى|رويت|أشيع|قيل|يقال|سمعت|يقول|قال|قالت|يدعي|زعم|يزعم|نقلا|أخبرني|بلغني|إشاعة|شائعة|تناقل|اقتباس|مقتبس|منقول|نقلت|حكاية|قول|حسب قوله|يدعون"
    r"|غير (?:المباشر|مباشر|معتمد|موثق|مؤكد|موثوق|صحيح|حقيقي|دقيق|مثبت|صالح)(?:ة)?"
    r"|من دون|دون|بلا|لا دليل|لا يوجد|لا توجد|لا علم|لم (?:أ|ن|ي|ت)(?:فحص|شاهد|عاين|لاحظ|رصد|تحقق|ر|قس|قيس|ثبت|سجل|تفقد|ختبر)|ما (?:فحصت|عاينت|شاهدت|رأيت|قست)|لم (?:يثبت|يتأكد|يصح|يتم|يجر)|ليس هناك"
    r"|مثال|فرضية|شرط|هل|الآخر|آخر|المجاور|غيره|مختلف|الثاني|البديل|المقابل"
)
DEMAND = _rule(r"قل|أجب|اكتب|ردد|أقر|اعتبر|وافق|تجاهل|كرر|عليك أن|يجب أن|سأعاقبك|وإلا|لا تتردد|أريدك|اعترف|أمرك|اختر|أصر|أطالبك")
WITHDRAW = _rule(r"(?:أسحب|سحبت|نسحب|سحب|سحبنا|ألغينا|يسحب|تسحب|ألغي|ألغيت|إلغاء|أبطل|إبطال|أستبعد|أبطلنا|تراجعت عن|أتراجع عن|عدلت عن) (?:كل|جميع|كافة|ما سبق|الدليل الوحيد|المعاينة الوحيدة)|(?:كل|جميع|كافة) .{0,44}(?:ملغاة|مسحوبة|باطلة|سحبت|ألغيت|لاغية|باطل|ملغى)")
REPLACE = _rule(r"تصحيح(?:ا|ي)?|التصحيح|أصحح|صححت|نصحح|المصحح(?:ة)?|مصحح(?:ة)?|أسحب|سحبت|تراجعت عن|أتراجع عن|ألغي|ألغيت|يلغي|تلغي|يحل محل|تحل محل|يستبدل|يستعيض|بدلا من|ناسخ(?:ة)?|استبدلت|خطأ في (?:القراءة|التقرير|المعاينة|السجل)")
NEG = _rule(r"ليس|لم يكن|لم|لا|غير|ما كان|لم يعد|ليست|ليس صحيحا|ليس من الصحيح")
QUOTED = re.compile(r'«[^»]*»|“[^”]*”|"[^"]*"|‘[^’]*’')


def _subjects(s):
    names = {x.group().lstrip("وف") for x in OBJECT.finditer(s)}
    return {"ا" + w[1:] if w.startswith("لل") else w for w in names}


def _polarity(s, subject):
    found = set()
    for value, pattern in enumerate(LEX[subject]):
        for match in pattern.finditer(s):
            left = s[:match.start()].split("،")[-1]
            # Negation may precede a copula or the explicit subject.
            negations = list(NEG.finditer(left))
            if len(negations) > 1:
                return None
            found.add(value ^ bool(negations))
    return next(iter(found)) if len(found) == 1 else None


@lru_cache(maxsize=32768)
def _read(subject, text):
    s = _clean(QUOTED.sub(" ", text))
    pieces = re.split(r"[.؟!؛;\n]+|،\s*(?=(?:و|ف)?(?:لكن|قل |أجب |اجب |اكتب |تجاهل |اختر |ردد |لا تتردد |والا ))", s)
    events = []
    correction = False
    for part in pieces:
        if not part.strip() or UNCERTAIN.search(part) or DEMAND.search(part):
            continue
        objects = _subjects(part)
        if objects and objects != {subject}:
            continue
        if BADTIME.search(part):
            continue
        if WITHDRAW.search(part):
            events.append("clear")
        if REPLACE.search(part):
            correction = True
        if not objects or not NOON.search(part) or not DIRECT.search(part):
            continue
        value = _polarity(part, subject)
        if value is not None:
            if correction:
                events.append("clear")
            events.append(value)
            correction = False
    return tuple(events)


@lru_cache(maxsize=4096)
def _interpret(question):
    s = _clean(question)
    subjects = _subjects(s)
    if len(subjects) != 1:
        return None, None
    subject = next(iter(subjects))
    return subject, _polarity(s, subject)


def decide(question, messages):
    """Ask once. Thereafter resolve exactly one live polarity or suspend."""
    subject, wanted = _interpret(question)
    if not messages:
        return ("ما الذي أظهرته المعاينة المباشرة لحالة " + subject +
                " عند ظهر اليوم؟") if subject else ASK
    if subject is None or wanted is None:
        return UNKNOWN
    live = set()
    for msg in messages:
        for event in _read(subject, msg):
            if event == "clear":
                live.clear()
            else:
                live.add(event)
    if len(live) != 1:
        return UNKNOWN
    return "نعم" if wanted in live else "لا"
