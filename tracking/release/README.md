# Where the public SERI tracker gets its numbers

The [English tracker](https://emergent-necessity.org/seri-tracker) and [المتابع بالعربية](https://emergent-necessity.org/seri-tracker-ar) use public files in the ENT repository. The access-controlled Sites workspace uses a separate Git history. Its source ID identifies the collector. It cannot be checked out from the public research repository. No private journal, prompts, credentials, access settings or sealed records were copied here.

## First-error publication review · Work in progress

[24 December checkpoint and Arabic summary](PUBLICATION-2026-12-24.md) · [Replay the report and check a fresh capture](check_publication_20261224.py). At the observation, the source contained 15 public records and the domain still showed 13. Preserve this difference when interpreting revision 3.

## Edition 3 on 24 December 2026

[The release record](tracker-3.json) identifies the collector commit and tree, the SERI research revision, the ENT publication revision and the exact [public feed](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/660d07877a671868924acb4d492417efdbe81044/seri-tracker-feed.json) at feed revision 2. The Site version and feed counter measure different things.

| Input | What a change tells you |
| --- | --- |
| 13 named research files in this repository | A change in source bytes. The files include the harness, schema, methods, Arabic notes, paired observations, exclusions and forecast losses. |
| Eight sections per language | A change in the defined text or links for that language. The release records each observed local link rewrite made by the host. |
| Two page totals | A change in the ordered sequence of section IDs, headings and text fingerprints. |
| Feed revisions | A detected change between observations. An edit and reversal between observations can be missed. The public feed retains up to 60 change entries. Git retains committed editions. |

Use Node 22 or newer with the two full Git histories. From this checkout, run the following with the path to the ENT checkout.

```sh
node tracking/release/check-feed.mjs . ../Emergent-Necessity-Theory-ENT
```

For comparison with a saved public capture, add the directory containing the original responses named `seri`, `seri-ar` and `seri-tracker-feed.json`. A newer revision will differ. Preserve it separately and investigate instead of replacing the old reference. The historical verifier reads pinned Git objects, independently rebuilds all 31 fingerprints and compares the optional captured pages without rewriting them. It never contacts the restricted workspace. The tracker compares selected text and links. It cannot establish translation fidelity, correctness, or predictive value.

## ما الذي يتتبّعه السجل؟

يربط هذا السجل نسخة أداة المتابعة بمصادر البحث وبالصفحتين المنشورتين. يقارن بصمات ١٣ ملفًا، وثمانية أقسام في كل لغة، وبصمة إجمالية لكل صفحة. قد يتغيّر شكل الرابط عند النشر، لذلك وثّقنا كل تحويل على حدة. اختلاف البصمة يستدعي مراجعة المصدر. ولا يثبت تطابق البصمات أن المعنى واحد في اللغتين أو أن المؤشر يتنبأ بالخطأ. تبقى سجلات المراجعة المقيّدة منفصلة.

## Current publication and archive checks · 24 December 2026

The earlier observation above concerns revision 3. [Revision 4](../archive/2026-12-24-sync/README.md) contains 15 public records in each language. The 31 monitored fingerprints and the separate sealed-file checks have different scopes. The latter do not publish protected material.
