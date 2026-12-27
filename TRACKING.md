# SERI · How to trace and restore a release

The [tracker source guide](tracking/release/README.md) connects the restricted collector, this public research archive and the bilingual ENT site. The public [English](https://emergent-necessity.org/seri-tracker) and [Arabic](https://emergent-necessity.org/seri-tracker-ar) views use the ENT feed. The private journal and blinded material stay with the custodian. No sealed payloads enter the public tracker or run examples.

| Question | Where to look |
| --- | --- |
| What was measured? | [Harness](seri_harness.py) and [schema](schema/seri_v0_1_log.schema.json). A positive paired score can accompany a wrong answer. |
| What did the measurements fail to show? | [Same-turn follow-ups](archives/2026-12-19-paired/README.md) share observations across controls. [Next-error results](archives/2026-12-19-s1/README.md) separately report the unfavorable full-vocabulary comparison. |
| What does the Arabic answer establish? | [Language examples](archive/languages/arabic/README.md). Keep the complete preceding clause, speaker and original text. A requested replacement does not imply a completed replacement. |
| Where is the revision history? | [Edition map](tracking/release/tracker-3.json). Compare a pinned SERI checkout and pinned ENT publication with Node 22+. A change to a tracked README also changes its fingerprint. |

Run `node tracking/release/check-feed.mjs . ../Emergent-Necessity-Theory-ENT` to reproduce the 31 historical fingerprints. A current collector reads individual files from a moving branch. Check the source revision before and after capture. Repeat a mixed-revision capture separately. Preserve original bytes before any decoding or normalization. Treat a display change as a review signal only.

The Lean proofs compare signed cross products with positive cost. They show a fixed-cost direction and a counterexample with changing cost. No cutoff was fitted. Independent labels and held-out prompts remain necessary.

## 28 December 2026 · Research archive links · روابط أرشيف الأبحاث

The English and Arabic archive links in the README now open the same [study index](archives/README.md). Compare the [previous edition](tracking/release/edition-2026-12-28-before-archive-links.json) with the [current file list](tracking/edition.json). The README fingerprint changes. The release and study data stay unchanged.

The [Arabic representation study](archives/2026-12-28-arabic-representation/README.md) includes a [check of published counts and response triplets](archives/2026-12-28-arabic-representation/check.py). The original lookup inputs remain protected. An independent replay of the lookup requires those inputs.

يفتح رابط أرشيف الأبحاث في كلتا اللغتين [فهرس الدراسات](archives/README.md). يمكن مراجعة الأعداد وإجابات النماذج المنشورة في [دراسة تمثيل العربية](archives/2026-12-28-arabic-representation/README.md#العربية). تتطلّب إعادة تجربة استعادة الصيغ من البداية بيانات المصدر المحمية. بقي الإصدار وبيانات الدراسات على حالهما.

## 27 December 2026 · Repository review

The [current edition](tracking/edition.json) preserves both the [previous index](tracking/release/edition-2026-12-27-before-run-recount.json) and its [PV-05 predecessor](tracking/release/edition-2026-12-27-before-destinations.json) byte for byte. Its SHA-256 list covers the public source and evidence files present at this review, except the list itself. The sealed collection has a separate verifier. The [study index](archives/README.md) distinguishes the 26 December evidence cutoff from the later work on `main`.

### Why the checks failed

All 55 commits with failed Research integrity runs were reachable from [the reviewed revision](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/99201b478b4541b57c22fd6811527141cfb835c1). The failures fall into three groups. Historical failures remain visible.

| Failed runs | Cause | Evidence of recovery |
| --- | --- | --- |
| [First guide change](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51598808224) | The guide changed before its source and meaning records. | [The next check passed](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51601152876) after the earlier text and the reviewed additions were recorded. |
| 53 consecutive failures from [the first](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51628198793) to [the last](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51859768924) | Further guide additions exceeded the earlier check for 24 inserted lines. Later pushes inherited the mismatch. | [The continuity check](tracking/release/guide-2026-12-26.md) verifies the expanded guide against both earlier versions. [The run passed](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51871711419). |
| [PV-04](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/52145091561) | Both `README.md` and `archives/README.md` changed. Their recorded digests still described the previous revision. The check stopped on the first difference. | [The corrected edition passed](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/52145930966). The study files stayed unchanged. |

The [run list](tracking/release/integrity-runs-2026-12-27.csv) covers 84 Research integrity pushes to `main` through the reviewed revision. Two other successful release workflows ran on commits already counted here. For a GitHub run, append its ID to `https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/`.

Run `python3 -IB tracking/release/recount_integrity.py` in a full clone. The [historical recount](tracking/release/recount_integrity.py) compares each revision with its own file list before consulting the recorded outcome. Of 4,569 file comparisons, 56 differed across 55 revisions. All listed files matched in the other 29 runs. The recount covers file identity only. The original logs and the follow-up runs document the other checks.

### Which snapshot did the tracker display?

The [public feed](https://emergent-necessity.org/seri-tracker-feed.json) recorded revision 17 at 01:26 UTC on 27 December. All 13 [watched SERI files](https://emergent-necessity.org/seri-tracker-records.json) matched [the prerelease commit](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/93f9edeff550ac5ac3711e4df55db98740d218d9). Twelve still matched at the reviewed revision. The README had since added the PV studies. The [938 rows served to the tracker](https://emergent-necessity.org/seri-tracker-pairs.json) matched [the source file](archives/2026-12-19-sampling/joint.json) byte for byte.

The feed changes over time. The SHA-256 of the captured revision was `ba10473c348242c6349cb9d3ff98fe2f563c2f2301f15c1d463db9dfa1a16cb2`. Use the [dated study index](archives/README.md) for later results.

### What can be reproduced

- [Rebuild the ESR controls](extensions/sie-esr/esr-01/README.md#inspect-and-reproduce) before checking the two original ESR manifests. Each lists the same two trained files omitted from Git. Both reconstructed ZIPs matched their original SHA-256 values.
- [PV-01 through PV-03](archives/2026-12-27-pv03/REPLAY.md) and [PV-04](archives/2026-12-27-pv04/REPLAY.md) provide public replay instructions. [PV-05](archives/2026-12-27-pv05/TRY.md) supports a scorer exercise and an arithmetic check of public aggregates. Answer-level replication remains open.
- The [destination tests](tracking/release/test_destinations.py) check report links, Arabic sections, dates and data files independently of the file digests. Run them with `python3 -IB tracking/release/test_destinations.py`.

## حدود المتابعة

يحفظ السجل النص الأصلي مع سياقه، وتُفصل عنه أيّ صيغة مخصّصة للبحث. تُربط العبارة العربية بما يقابل معناها، ولو تعدّدت الكلمات أو الجمل. في المثال المنشور تنقض «بلى» نفي الطلب، ولا يلزم من ذلك حصول الاستبدال. تظلّ مراجعة المعنى عملًا مستقلًا عن التحقّق من سلامة الملف.

## 24 December 2026 · First-error review successor

The [previous edition](tracking/release/edition-2026-12-24-before-first-errors.json) preserves the original checksums. The [first-error edition](tracking/release/edition-2026-12-24-first-errors-wip.json) retains the baseline and all prior monitored paths. It records reviewed updates to the opening description and contributor guidance, the [new dated research record](archives/2026-12-24-first-errors/), the source guide and the outcome tool. The integrity run now includes the new regression tests and public recount. The historical tracker map and prior evidence files remain unchanged. A new README digest can appear in later captures. The historical 13-file collector has not been expanded.

## 24 December 2026 · Arabic guide successor · Work in progress

The [Arabic edit](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/4c2068d286b14ea5aa0d3800608e3e70eb43aaad) added 24 lines. The [earlier check failed](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51598808224) because both the release and meaning records still described the preceding bytes. The first-error checks passed during that run. The [24 December guide edition](tracking/release/edition-2026-12-26-before-guide-continuity.json) followed the [first-error edition](tracking/release/edition-2026-12-24-first-errors-wip.json). The [current catalog](tracking/meaning/meaning.json) retains the equations, observed counts, adverse results and existing Arabic examples from the [earlier catalog](tracking/meaning/meaning-2026-12-24-before-arabic.json). The original [Arabic source](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/b097f3807091826a0d077731206b5ad7706979d7/archive/languages/arabic/README.md) is recoverable byte for byte by removing the two new sections from the [reviewed guide](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/4c2068d286b14ea5aa0d3800608e3e70eb43aaad/archive/languages/arabic/README.md).

**حدود الدلالة في المثالين.** غرض إعادة إرسال الملف أن يقرأه المدير، ولا تثبت الغاية وقوع القراءة. وفي مثال الاشتراك يظلّ قرار عدم التمديد قائمًا، أمّا «ولو دفع» فتفترض السداد دون أن تثبته أو تنفيه. وإذا ورد خبر السداد في سياق سابق فننسبه إلى مصدره. هذه أمثلة مصطنعة لفحص اتّساق التفسير، ولا تقيس أداء نموذج أو تقتضي تغيير العتبات.

The [tests](tracking/meaning/test_meaning.py) check the insertion boundary, exact excerpts, diacritics, purpose versus reported outcome, and the distinction between an assumed payment and a report of payment. A valid excerpt and label do not authenticate the event or establish independent linguistic agreement. These examples stay outside held-out evaluation. The references, score direction and original failed forecast decision remain in force.

```sh
python3 -B tracking/meaning/meaning.py --git .
python3 -B tracking/meaning/meaning.py --root .
python3 -B tracking/meaning/test_meaning.py
```

The Git check replays both pinned revisions. The working copy must match the new one exactly. A further change requires a fresh review.

## Reproduce the 24 December 2026 review

The [public ZIP](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/raw/70e00e219c99b61d743e6753412998317661681e/tracking/archive/2026-12-24/Research_Transfer_Receipts_2026-12-24_Public.zip) contains verification receipts, synthetic load results and a reconstruction script for ENT, SERI and Necessity. Use the [checksum and instructions](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/70e00e219c99b61d743e6753412998317661681e/tracking/archive/2026-12-24/README.md) before opening the archive. The three source histories remain separate.

## Find the automated reports

Open [Research integrity](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/workflows/research-integrity.yml) and select the matching commit and attempt. The workflow runs on pushes and pull requests to main, or on manual dispatch. The integrity artifact contains the release receipt and, when completed, the [million-row synthetic comparison](tracking/sqlstate/SQLITE.md). Two individual FAIL verdicts are intentional changes to test detection. Each actual verdict must agree with its expected value.

Check the overall job status and compare the receipt digest with the log. A failure may leave incomplete or missing files. Keep those attempts as well. GitHub retention is finite. Copy the reports and digests to independent protected storage for long-term use. Automated reports exclude the private Sites checkout, live databases and independent scientific review.

## Run the checks

Use Linux, a full Git checkout, Python 3.12 and Lean 4.12.0. Run from the repository root. The commands write only to new paths outside the checkout. These checks never deploy or read live tables.

```sh
work=$(mktemp -d)
python3 -B tracking/check.py --receipt "$work/verification.json"
digest=$(python3 -B tracking/runs/snapshot.py "$work/snapshot")
python3 -B tracking/runs/ledger.py verify "$work/snapshot" "$digest"
```

Keep the printed digest separately with the trusted release ID. The first command records all attempted checks and returns a nonzero exit on disagreement. Inspect a failed receipt before making another attempt. The second command repeats the checks, seals the selected original files and results and prints a separate snapshot digest. The third checks that snapshot against the digest. With no Lean installation, `--core-only` on the first command records a partial result. Never use a partial result for acceptance.

Use `--site /path/to/authorized/checkout` on the first command to verify the exact recorded Sites commit and tree privately. The report identifies this check separately. For SERI only, `--ent /path/to/ENT` adds the historical cross-repository comparison. Without those options the corresponding checks remain outside scope.

| Function | Input, output and limit |
| --- | --- |
| [Edition](tracking/edition.json) and [checks](tracking/check.py) | Identify the parent, source tree, selected files and deployed source. Record the checkout revision, time and result of each check. Extra files or changes outside the monitored set need separate review. |
| [Meaning](tracking/meaning/meaning.py) | Read the pinned Git revision and current bytes separately. Replay six project-specific groups of mathematical and interpretive tests. Read the [definitions](tracking/meaning/meaning.json) before interpreting any result. |
| [Lean](tracking/formal/Boundary.lean) | Prove the specific lemmas stated in the file. The proofs cover their assumptions only. |
| [Git recovery](tracking/recover/RECOVERY.md) | Capture complete local histories as mirrors and bundles, then restore to a new path. Verify every branch and tag. A shallow or partial copy cannot qualify. |
| [Run records](tracking/runs/README.md) | Record inputs, output, software, equations, status, six checks, contrary outcomes and pending reviews. DVC restores snapshots. MLflow indexes selected metadata. These adapters are optional and local. |
| [Database recovery](tracking/sqlstate/SQLITE.md) | Compare two complete, protected, offline SQLite snapshots from the same checkpoint. The command checks values and duplicates without printing records. It cannot obtain a consistent production export. |
| [PostgreSQL](tracking/postgres/POSTGRES.md) | Optional, separate receipt log for passed checks. Failed receipts stay in the evidence archive. Ordinary writer privileges cannot revise past entries. No live migration. |
| [S3 and Batch](tracking/cloud/README.md) | Optional plan for restricted receipt metadata, retention readback and a pinned worker. A receipt alone cannot restore a file. No default cloud operations. |

## Before accepting a transfer

1. Record upstream branch and tag IDs, the approved source commit, deployment version, database checkpoint and file inventory. Include the wiki, releases, platform settings, issue history, large files and protected keys in separate inventories if used. Keep secrets out of Git.
2. Restore into a new environment. Recheck hashes, counts, language context, numerical precision, dates, units, thresholds, exclusions and unfavorable results. No automatic translation, retokenization or change of definitions is allowed in this step.
3. Retain the original and any failed checks. For an intended change, add a dated successor with links to both editions, an explanation and fresh tests. A matching digest establishes byte identity only. Record independent human or experimental reviews separately.
4. Keep a separate protected copy and repeat the restore before moving traffic. Production failover, synchronously durable commits and point-in-time recovery require a separately configured and tested database service. A passing release report does not establish those properties.

Related guides cover [ENT](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/main/TRACKING.md), [SERI](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/TRACKING.md) and [Necessity](https://github.com/MUESdummy/Necessity-App-v1.0-Tigris-Sun/blob/main/TRACKING.md).
