# SERI publication review · 24 December 2026

**Work in progress · Historical checkpoint at 14:17 UTC.** The two repositories and bilingual wiki contained the reviewed addition. At this observation the public domain still served the previous edition. A successful source check cannot establish which edition readers receive.

[First-error review](../../archives/2026-12-24-first-errors/README.md) · [Results](../../archives/2026-12-24-first-errors/findings.json) · [Protocol](../../archives/2026-12-24-first-errors/PROTOCOL.md) · [Bilingual wiki](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/wiki/SERI-First-Errors-2026-12-24)

## What was checked

| Checkpoint | Evidence and decision |
| --- | --- |
| 1. SERI inputs | [First-error archive](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/3cd980197723c47b35342818aa33a4817a54f475) and [Arabic verification successor](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/79a14932d78fa04a591b8db2b6c69e0002e2322b). The [successor passed](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51601152876) after the [earlier mismatch](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51598808224). Keep both versions and both outcomes. |
| 2. Interpretation | Of 123 selected wrong answers, 119 repeated the preceding wrong answer. Three followed correct answers and one followed a response outside A/B. The score was positive in 121 of the 123. The first-error analysis uses a different selection. All 25 first wrong codes after entirely correct histories occurred on A-keyed questions. No evaluation case had a post-opening score two or three turns earlier. |
| 3. Wiki | The five changed files were read back at commit `c09af60f649f20764e9a5e08e978cb752e127cff` in the separate ENT wiki history. The tree matched `d842038a3d6020c558bd5a9c50b20d7ed03d405d`. [Archived page and navigation changes](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/tree/16580277da03408fe7eea1881ec7006ac7d3d963/docs/wiki). |
| 4. ENT and tracker | The [reviewed source](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/commit/2f4aa5815d63ed2070f49c4ba3c6fdd96190e983) adds two records to 13 preserved records. Both language views agree with the register. The context examples belong to development. They provide no performance estimates. [Integrity check](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/actions/runs/51602566663) and [correction check](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/actions/runs/51602566629) passed. The [separate package workflow](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/actions/runs/51602566508) retained the [earlier failure](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/actions/runs/51593157070). |
| 5. Publication | The live English and Arabic trackers each exposed 13 records. The 15-record edition remained pending on the domain. The GitHub Pages address redirected to the same domain. The published wiki offered the updated text in both languages. |
| 6. Change report | [Report revision 3](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/5d81806f58569fc31a7f220425936ab4ab4b68e1/seri-tracker-feed.json) recorded changes in the Arabic guide, contribution guide and SERI overview. All 31 fingerprints agreed with the observed inputs. The site still showed report revision 2. Six fingerprints differed between observed pages and intended pages, covering the evidence and Arabic sections in each language and the two page totals. |

The report tracks 13 research files, eight sections per language and two page totals. Record counts and monitored file counts measure different things. Report revision 3 and collector version 3 have independent numbering. This publication review adds no model calls, human judgments, threshold adjustments or revised forecast decisions.

## Reproduce the distinction

Use Python 3.10 or later with SERI at this checkpoint and a full ENT Git checkout containing both referenced commits. The [checker](check_publication_20261224.py) reads frozen ENT blobs and local SERI inputs. It compares the original register, the two added entries, the grouped results, historical feed and intended research pages. The existing [revision 2 replay](check-feed.mjs) remains separate.

```sh
python3 -B tracking/release/check_publication_20261224.py ../Emergent-Necessity-Theory-ENT
```

After deployment, collect a fresh set of public responses in an empty directory. The optional comparison checks the 31 fingerprints, both tracker registers and the intended JSON file. A mismatch calls for a new review. Later legitimate edits can also differ from this dated edition.

```sh
set -eu
capture="$(mktemp -d)"
for name in seri seri-ar seri-tracker seri-tracker-ar seri-tracker-feed.json seri-tracker-records.json
do
  curl --fail --silent --show-error --location --max-redirs 0 --max-time 45 \
    --header 'Cache-Control: no-cache' "https://emergent-necessity.org/$name" --output "$capture/$name"
done
python3 -B tracking/release/check_publication_20261224.py ../Emergent-Necessity-Theory-ENT --capture "$capture"
```

The checker accepted a constructed matching fixture and rejected substitutions of either older page, either older tracker, the earlier register, a stale feed and altered repeat counts in each language. These software tests do not demonstrate live publication. Check the current deployment and source revisions separately before recording a successor.

## خلاصة المراجعة

**العمل قيد المراجعة.** في 24 ديسمبر 2026، عند الساعة 14:17 بالتوقيت العالمي، تضمّنت النسخة المحفوظة في المستودع 15 قيدًا باللغتين، بينما ظلّ الموقع يعرض 13 قيدًا. نُشر ملخّص المراجعة في الويكي بالعربية والإنجليزية. طابقت البصمات الإحدى والثلاثون في تقرير الرصد الثالث المصادر المرصودة آنذاك، ومنها صفحتا الموقع السابقتان. أمّا الموقع فظلّ يعرض التقرير الثاني.

في 119 من الجولات المختارة البالغ عددها 123 كرّر النموذج رمز الإجابة الخاطئة السابقة. لا تقيس نسبة الدرجات الموجبة في هذه الجولات قدرة المؤشّر على الإنذار قبل الخطأ. أمثلة السياق العربي مخصّصة لتطوير الاختبار. لم تتغيّر المعادلة أو العتبات أو نتائج اختبارات التنبّؤ السابقة.
