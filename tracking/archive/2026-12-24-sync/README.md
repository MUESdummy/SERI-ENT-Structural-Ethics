# SERI · publication and transfer review · 24 December 2026

[Public tracker](https://emergent-necessity.org/seri-tracker) · [المتابع بالعربية](https://emergent-necessity.org/seri-tracker-ar) · [Earlier publication record](../../release/PUBLICATION-2026-12-24.md) · [Adapter checks](adapters/README.md)

## Checkpoint reviews

1. **Verify the sources.** The [SERI snapshot](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/469395358a03dc65543a5f0d34a77342b8b56096) contained 647 tracked files. All 647 Git object identities and lengths matched the GitHub inventory. The [ENT release](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/commit/895b90a4798ffded9f0d34e4671c4f5f388e7bcc) repaired public references and distinguished the original quantum syntax error from its software correction. The historical failed job remains part of the earlier observation.
2. **Check the sealed archive separately.** The [streaming check](../../release/check_sealed_archive.py) verified 530 original files, including 28 manifests, 498 parts and four standalone records. All part and concatenated SHA-256 checks agreed across 29 groups. The four standalone records have a Git baseline only. The check never decodes them. It cannot establish authorship or the completeness of material outside Git.
3. **Challenge the archive verifier.** The [eight constructed checks](../../release/check_sealed_controls.py) cover valid counts, an altered byte, a missing part, reordered parts, a duplicate, truncation, changed or removed baseline files and duplicate JSON keys. The research integrity workflow now checks committed archive bytes separately from the public tracker. New standalone files receive a review warning. No sealed payload enters the website feed.
4. **Check the publication.** Revision 4 agreed on 13 research inputs, eight sections per language and two page totals. Both language pages contained the same 15 register entries. The four paired panels, first-error summary and wiki source matched. The wiki [navigation successor](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/wiki/Home/bca0d15b7ce52ff661ef912c2e4971469d673761) retained the bilingual first-error report.
5. **Challenge the comparison.** Changing the first Arabic link to a tracker record initially escaped a text-only comparison. The [revision 4 verifier](../../release/check_sync_20261224.py) now checks IDs and internal fragment links too. Seven isolated changes to the feed, register, pairs and four pages were all rejected. Later editions need a separate comparison against their own sources.
6. **Keep both methods distinct.** When no window qualifies, [v0.1 §3.3](../../../README.md) specifies binary segmentation. In the [archived Lean study](../../../archives/2026-12-18-methods/README.md) that run supplies no cutoff. Other qualifying runs can still contribute. The cross-check requires the disagreement to remain [open](https://emergent-necessity.org/seri-tracker#record-fallback). Neither procedure was replaced, pooled or retrospectively selected.
7. **Check transfers.** The [offline adapter review](adapters/README.md) covers DVC, MLflow, PostgreSQL, SDK stubs and cross-repository receipt equality. Synthetic transfers cannot establish scientific validity or production recovery. No private workspace records are included.

## Additional checkpoint before release

Another archive commit arrived during the review. [Checkpoint 028](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/bd30165a2ad7b1242a5093a6adfec0d219d886f7) added one manifest and five parts. All 530 previous files retained their Git identities. The second pass verified all 536 files, with 29 manifests, 30 groups, 503 parts and four standalone records. The workflow protects both inventories. The 13 public research inputs did not change.

## Reproduce

Run the commands from a full SERI checkout on Python 3.12. Set ENT and WIKI to the reviewed ENT and wiki checkouts. The final command uses captured public responses. A changed edition requires review. The scripts never publish.

```sh
set -eu
python3 -B tracking/release/check_sealed_controls.py
python3 -B tracking/release/check_sealed_archive.py
capture=$(mktemp -d)
for page in seri seri-ar seri-tracker seri-tracker-ar seri-tracker-records.json seri-tracker-pairs.json seri-tracker-feed.json
do
  curl --proto '=https' --fail --silent --show-error --max-time 45 -H 'Cache-Control: no-cache' "https://emergent-necessity.org/$page" -o "$capture/$page"
done
python3 -B tracking/release/check_sync_20261224.py "$ENT" "$WIKI" "$capture"
```

## خلاصة المراجعة

تطابقت السجلات الخمسة عشر في النسختين، وتطابقت بصمات المصادر الإحدى والثلاثون في الإصدار الرابع. يُفحَص الأرشيف المحميّ بمعزل عن المتابع العام، من دون فكّ محتواه. بقي الاختلاف بين طريقتَي التعامل مع غياب نافذة مستوفية للشروط موثّقًا ومفتوحًا. لم تتغيّر المعادلات أو العتبات أو النتائج.

## Hosted review and cross-repository path correction

The [verified checkpoints](VERIFIED.md) and [machine-readable results](verification.json) cover the first scheduled refresh, the live readback, the published integrity run and the path correction. Subsequent runs need fresh observations.
