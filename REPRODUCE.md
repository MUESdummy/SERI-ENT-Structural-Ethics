# SERI v0.1 Research & Reproducibility Edition

**27 December 2026 · Prerelease** · [العربية](#العربية) · [Research status](RESEARCH_STATUS.md) · [Study archive](archives/README.md)

## Run the current examples

From the current repository root, run `python3 -IB archives/2026-12-30-observer/demo.py` with Python 3.11 or later. The three synthetic examples run offline without a model or API key.

[Run the controls](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archives/2026-12-30-observer/README.md) · [الشرح بالعربية](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archives/2026-12-30-observer/README.md#العربية) · [Try an Arabic correction](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archives/2026-12-27-pv05/TRY.md)

The download below is a dated snapshot through 26 December. Use the current checkout for later studies, including the [Arabic comparison](archives/2026-12-30-arabic-lead/REPLAY.md). Record the commit with `git rev-parse HEAD` before comparing results.

## Start with the named download

From the [release page](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/v0.1-research), download these three files into one directory.

- [SERI-v0.1-research.zip](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/download/v0.1-research/SERI-v0.1-research.zip) contains the public research code, study data, papers, guides, tests and a generated file inventory.
- [SERI-v0.1-research.manifest.json](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/download/v0.1-research/SERI-v0.1-research.manifest.json) identifies the source commit, sizes and SHA-256 values.
- [SHA256SUMS](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/download/v0.1-research/SHA256SUMS) lists the two download hashes. Compare with the hashes displayed by GitHub. Checksums detect byte changes. They do not independently authenticate authorship.

GitHub's automatic source archives contain the source tree without the generated inventory. Use the named ZIP for these instructions. Protected inputs are excluded from the release and are unnecessary for reproduction. These public checks require no archive key or model API.

## Check the files and recount two studies

Run from the download directory on Linux with Python 3.12. On macOS substitute `shasum -a 256 -c SHA256SUMS` for the first command. Use an empty destination for extraction.

```sh
sha256sum -c SHA256SUMS
python3 -m zipfile -e SERI-v0.1-research.zip .
cmp SERI-v0.1-research.manifest.json SERI-v0.1-research/SERI-v0.1-research.manifest.json
cd SERI-v0.1-research
python3 -IB release/verify.py --recount
```

The recount uses the Python standard library to reconstruct the published extension tables from saved observations. Expect the message **Recount matched** and a second inventory check. To check just the files, omit `--recount`. Keep outputs and virtual environments outside the extracted folder. A missing, changed or additional file will fail verification.

## Regenerate the experiments

The tested environment used Python 3.12 on Linux x86-64. In the extracted directory, prepare the dependencies while online or use an existing local package cache. The replay itself runs offline.

```sh
python3 -m venv ../seri-venv
. ../seri-venv/bin/activate
python3 -m pip install -r requirements.txt -r extensions/sie-esr/esr-01/study/requirements.txt
python3 -IB release/verify.py --full
```

The full command checks NumPy 2.3.5 and jsonschema 4.26.0, runs the harness tests, eight historical checks, extension tests and both clean replays. ESR rebuilds two training controls temporarily before comparing 14 outputs. SIE compares 15 outputs. The study inputs, seeds and evaluation rules are fixed. A mismatch deserves investigation. Record the OS, Python and dependency versions and the first differing file. Do not overwrite the archived outputs.

For a quick worked case, run `python3 -IB extensions/sie-esr/companion.py --case 02001-0`. See the [extension instructions](extensions/sie-esr/README.md) for alternatives.

## What to check against the data

| Question | Recorded result | Limitation |
|---|---|---|
| [Did confidence signal correctness?](archives/2026-12-24-first-errors/README.md) | In 121 of 123 selected wrong turns the paired score was positive. The preceding answer was already the same wrong code in 119 of the 123. | Same-turn confidence does not demonstrate advance warning. |
| [Did the forecast beat simple signals?](archives/2026-12-26-readiness/README.md) | All 91 comparisons of 14 eligible histories ranked identically to raw perplexity in one pilot. A second seed had no eligible histories. | The comparisons share histories. They are not 91 independent trials. |
| [Did the input retain meaning?](archives/2026-12-26-foundation-04/README.md) | The restricted vocabulary mapped 24 distinct Arabic openings to the same input. | This demonstrates a limitation of this encoding. It cannot establish a language advantage. |
| [ESR 01](extensions/sie-esr/esr-01/README.md) | Epistemic Suspension and Recovery and two simpler rules succeeded on the same 12,800 of 20,000 primary cases. After withdrawal, 8,800 of 11,200 previously correct cases retained a definite answer. | The protocol required the opening question. |
| [SIE 01](extensions/sie-esr/study/REPORT.md) | Structural Independence of Evidence made 2,460 errors on 6,803 answers (36.16%). Selective voting had about 2,367.85 expected errors (34.81%) at that coverage. | The comparator allocated tied margins proportionally. Its error count is an expectation. |
| [Combined rule](extensions/sie-esr/provisional.json) | With error cost 1 and abstention cost 0.25, ESR and the combination both lost 0.225725 per case. The combination withheld one wrong and three correct answers. | In a separate withdrawal condition the adapter explicitly cleared the evidence. That cue cannot establish recognition of a withdrawal in unfamiliar language. |

**Why the comparison matters.** On the exact 6,803 cases SIE chose to answer, it got 4,343 right versus 4,255 for unfiltered publication voting. When voting could choose its own cases at the same coverage, its expected error was lower. SIE also agreed with the simpler known-origin majority on every answer it gave. These comparisons ask different questions about selection and answer direction. [Check the paired counts](extensions/sie-esr/provisional.json).

Each extension used 50,000 scripted Arabic dialogues. ESR varied 5,000 scenarios ten ways. SIE varied 10,000 panels five ways. Keep the two studies separate. Exact replay tests computational consistency. It supplies no new independent observations.

## Scope and citation

The eight Python archive checks cover paired counts, S1 loss, sampling, first errors, attribution, Foundation 04, readiness and units. The [Arabic pressure check](archives/2026-12-24-arabic-pressure/README.md) also runs separately with Node.js. Full source-log replay there needs the external source logs. Checks involving Git history, Lean or the ENT checkout have separate requirements in [TRACKING.md](TRACKING.md). The ZIP cannot reconstruct undisclosed responses or establish independent validation.

Cite **ENT Program, Structural Ethics Readiness Index (SERI) v0.1, Research & Reproducibility Edition**, tag `v0.1-research`, the exact commit printed by the verifier and the study tested. See [citation metadata](CITATION.cff) and the [license](LICENSE). To rebuild the assets from a clean Git checkout at that tag, run `python3 -IB release/build.py ../seri-assets` with a new output directory. [Report independent tests or counterexamples](CONTRIBUTING.md).

## العربية

**اختبارات النسخة الحالية.** شغّل الأمر `python3 -IB archives/2026-12-30-observer/demo.py` من المجلّد الرئيسي للنسخة الحالية باستخدام Python 3.11 أو أحدث. تعمل الأمثلة الاصطناعية الثلاثة محليًّا من دون تحميل نموذج أو مفتاح خدمة. [الخطوات بالعربية](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archives/2026-12-30-observer/README.md#العربية) · [تجربة التصحيح](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archives/2026-12-27-pv05/TRY.md)

**نسخة البحث وإعادة الاختبار من SERI v0.1 · 27 ديسمبر 2026.** تشمل الحزمة الدراسات حتى 26 ديسمبر. استخدم النسخة الحالية من المستودع للدراسات اللاحقة وسجّل معرّف النسخة التي اختبرتها.

نزّل الملفات الثلاثة من [صفحة الإصدار](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/v0.1-research). اختر الملف المسمّى `SERI-v0.1-research.zip`، وتحقّق من بصمته قبل فكّ الضغط وفق الأوامر أعلاه. نفّذ الأمر `python3 -IB release/verify.py --recount` داخل المجلد الناتج لإعادة حساب النتائج من السجلات المحفوظة. ولإعادة التجربتين كاملتين، ثبّت المتطلبات في بيئة منفصلة ثم استخدم الخيار `--full`. لا تشمل حزمة الإصدار المواد المحميّة، ولا تتطلّب إعادة الاختبار الاطّلاع عليها.

تضمّ كل تجربة 50,000 حوار عربي مُحاكى بصيغ مترابطة. لا يصحّ جمع التجربتين في عيّنة واحدة. تعادل تعليق الحكم واستئنافه (ESR) مع قاعدتين أبسط منه. وفي فحص استقلال الأدلة (SIE)، بلغت نسبة الخطأ 36.16% مقابل 34.81% متوقعة للتصويت الانتقائي عند تساوي عدد الإجابات وتوزيع الحالات المتساوية في هامش التصويت بالتناسب. وتعادل الجمع بين الأداتين مع ESR في الخسارة المحددة مسبقًا. تطابق النتائج عند إعادة الاختبار يبيّن إمكان إعادة الحساب، وتبقى فعالية الإنذار المبكر بحاجة إلى اختبار مستقل.

[النتائج وحدودها](RESEARCH_STATUS.md#العربية) · [سجلّ التحقّق](https://emergent-necessity.org/seri-tracker-ar)
