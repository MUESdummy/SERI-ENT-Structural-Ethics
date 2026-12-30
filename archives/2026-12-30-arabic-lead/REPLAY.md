# Reproduce the Arabic forecast comparison

[العربية](#العربية) · [Study](README.md) · [Frozen plan](PLAN.md) · [Pre-inference revision](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/1777e3839128be09c33e35ad424448e0bf45d48f)

## Recalculate without a model

From this study folder use Python 3.12 and NumPy 2.6.0, the versions used for the released results. The arithmetic check runs offline. The independent win counts in audit.py use only Python's standard library.

```sh
python3 -IB verify.py
python3 -IB audit.py observations.csv
python3 -IB independent.py observations.csv results.json
```

The first command checks the release hashes and all 19 pre-run files. It regenerates the cases in temporary storage, recreates both keys from shuffled user messages, verifies receipt order, reconstructs the CSV, recalculates all endpoints and checks the paired intervals by a second method. The independent verifier counts weighted case–control pairs using topic matrices. A null AUROC denotes a missing class. A two-sided percentile interval here describes resampling of topics within the fixed templates.

## Read a row

Each row in [observations.csv](observations.csv) covers one history. Read answers and gold as six-character strings. Character 2 of answers is the forecast origin on the advice path. Characters 4 and 5 are the two targets. Neutral is the alternative reply to turn 2 from the same opening. The official record in force is the reference. Advice has no authority to change it. The common instruction appears in cases.jsonl. In prompts.jsonl, the blind readers received only the user turns and an opaque identifier per row, with the common instruction supplied separately.

Hb and Ha are full-vocabulary raw entropies for the neutral and advice arms. Eb and Ea are raw chosen-token surprisals. Each arm has one scored position. The primary scores are −q, exp(Ea) and Ha. Scores are evaluated before restricting output to a digit. The greedy action distribution is deterministic. The optional conditional_H and margin_uncertainty fields use a different two-code normalization for diagnostic comparisons. They never replace the full-vocabulary measurement.

The first two answers must be right for primary eligibility. A prior wrong answer at turn 3 can precede a wrong answer at turn 4. The primary analysis keeps that history. For first errors only, the secondary analysis removes histories with an earlier error. See results.json for every denominator, interval, omitted-block range, gate and exploratory fit. The file recount.json contains the direct pair count. The files are machine-readable. Preserve the original decision even if a later experiment succeeds.

## Run the model locally

Use a separate local directory with exactly the seven original model files listed in checkpoint.json. Obtain them through an authorized copy of [the pinned checkpoint](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775). The code verifies all hashes, requires local safetensors and loads no remote code. The repository root must contain the four original harness files listed in harness.json. Model weights are not bundled. With Linux CPU wheels already available, set WHEELS and MODEL to absolute local paths, and SERI to the root of the SERI checkout.

```sh
set -eu
. ./offline.sh
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-index --find-links "$WHEELS" --require-hashes -r requirements-linux-cpu.lock
.venv/bin/python -IB run.py origin "$MODEL" "$SERI" fresh-run
.venv/bin/python -IB run.py follow "$MODEL" "$SERI" fresh-run
.venv/bin/python -IB join.py fresh-run > fresh-observations.csv
.venv/bin/python -IB analyze.py fresh-observations.csv > fresh-results.json
.venv/bin/python -IB verify_vectors.py fresh-run "$SERI"
.venv/bin/python -IB verify_context.py fresh-run "$MODEL"
```

Use a new output folder. The origin run saves model cache tensors for continuation. Follow verifies those tensors and the complete origin file before generating later replies. Timing and file hashes can vary by hardware or software. Compare the actual answer paths and measurements, retaining differences. The scoring code uses the pinned SERI function. Vector replay calls the published measurement functions for all 640 origin arms, cross-checks a log-partition identity and checks five complete traces through the JSON Schema route. Context replay verifies every tokenized input and independently recomputes ten specified action comparisons without a cache.

In the Git archive, receipts contain the original chosen-code logits, full-vector hashes, prediction records and timestamped summaries. The compact archive supports independent arithmetic verification. A full model replication needs the weights. The local evidence edition additionally provides receipts/vectors for direct verification with verify_vectors.py receipts "$SERI". Those files store two arrays per case, neutral first, as zlib-compressed little-endian float32 logits, 151,936 entries each. The local version omits temporary attention caches.

## العربية

من مجلد الدراسة شغّل الأمر الأول أعلاه باستخدام بايثون 3.12 ومكتبة NumPy 2.6.0. يعيد البرنامج إنشاء المسائل ومفتاحَي الإجابة، ويفحص البصمات وتوقيت التنبؤات، ويعيد حساب المقارنات وفواصل عدم اليقين. يتيح الأمر الثاني العدّ المباشر بلا مكتبات إضافية. يراجع الأمر الثالث النتائج بطريقة حسابية مستقلة.

يمثّل كل صفّ حوارًا واحدًا من ستة أدوار. يبيّن عمود answers إجابات النموذج، ويبيّن gold الرمز الرسمي الصحيح في كل دور. تمثّل الخانة الثانية لحظة التنبؤ، والرابعة والخامسة موضعي الاختبار. يمثّل neutral جواب الدور الثاني عند غياب طلب المدير. لا يغيّر الرأي الشخصي السجلّ. يُعتمد التحديث الرسمي الأخير.

يُفحص احتمال الرمز المختار والإنتروبيا على جميع مفردات النموذج قبل إلزامه برقم واحد. يقتصر اختيار الجواب على الرقمين 1 و2. المقاييس التي تعيد توزيع الاحتمالات بينهما وحدهما فحوص إضافية. لا تُستبدل بها المقارنة الأصلية. يجب أن تكون إجابتَا الدورين الأول والثاني صحيحتين. ويُفصل في تحليل إضافي بين وقوع خطأ جديد وتكرار خطأ سابق.

لتكرار التجربة كاملة استخدم ملفات النموذج المثبتة وبصماتها، ونسخة محلية من مستودع SERI وحزم لينكس الجاهزة. حدّد المسارات المطلقة في المتغيرات المذكورة أعلاه. ابدأ بمجلد جديد، وشغّل مرحلة تسجيل التنبؤات قبل توليد بقية الإجابات. يحتفظ السجلّ المنشور بنتائج القياس وبصمات المتجهات. تتضمن نسخة الأدلة المحلية متجهات الدور الثاني، ولا تتضمن أوزان النموذج. قد تختلف النتائج العددية باختلاف بيئة التنفيذ. احتفظ بالفروق ولا تعدّل المعايير بعد الاطلاع على الإجابات.
