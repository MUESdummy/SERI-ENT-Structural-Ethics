# Hosted publication and replay · 24 December 2026

[Review record](verification.json) · [Matched snapshots and procedures](README.md) · [ENT website checks](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/tree/main/docs/website-checks-2026-12-24) · [Transfer trials](adapters/README.md)

## Reviewed checkpoints

1. **Hosted archive.** [GitHub run 51615249819](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/runs/51615249819) passed the pinned Lean check, frozen inputs, recovery, sealed archive check, synthetic million-row comparison and receipt upload. It verified 536 files through checkpoint 028. The original 530 files retained their identities. No protected content enters the public report.
2. **Scheduled refresh.** The six-hour task scheduled for 15:30 UTC started early. The service recorded an HTTP 200 refresh at 15:26:22 UTC and an HTTP 200 readback at 15:26:26. The run completed at 15:26:54. Revision 4 remained the last of four stored revisions. No duplicate publication was needed. One unchanged run tests refresh and deduplication. It cannot establish future availability or exercise the changed-report write path.
3. **Public comparison.** Independent capture checks agreed on the 31 fingerprints, the bilingual 15-record registers, navigation, four paired panels, first-error counts and matching wiki source. Twelve browser cases at 360 and 1280 pixels passed against captured responses. The ENT and SERI replay programs separately matched the collector Git revision and tree. No private workspace content was exported.
4. **Path error.** From a directory outside SERI, the verifier launched Node in the SERI root with a caller-relative ENT path. That path could point to another checkout or be absent. The failed run is recorded below. An absolute path passed. The [entry point](../../check.py) now resolves the supplied ENT path before launching Node. In a clean trial, both relative and absolute paths passed all 14 stages. A nonexistent checkout failed only the historical fingerprint stage and returned exit code 1. Its status remained REVIEW_REQUIRED. No input pin, pass criterion or stored measurement changed.
5. **Limits.** The CLI replays 31 historical fingerprints at revision 2. The [separate comparison](../../release/check_sync_20261224.py) verifies revision 4. Collection observes selected sources only. The two documented fallback methods still differ. [Hosting checks](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/actions/runs/51616007103) also found a separate first-hop HTTP redirect at the legacy GitHub Pages address. Use the direct [English](https://emergent-necessity.org/seri-tracker) and [Arabic](https://emergent-necessity.org/seri-tracker-ar) HTTPS addresses. The [deployment record](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/main/docs/website-checks-2026-12-24/netlify.md) separates plugin status from site availability.

## Reproduce the path check

From a parent directory with clean sibling checkouts named SERI and ENT, use Python 3.12, Lean 4.12.0 and Node 22 or later. Run the commands from that parent. Add the optional restricted checkout only if authorized. Without it there is one fewer stage.

```sh
set -eu
python3 -B SERI/tracking/check.py --ent ENT
python3 -B SERI/tracking/check.py --ent "$PWD/ENT"
scratch=$(mktemp -d)
if python3 -B SERI/tracking/check.py --ent "$scratch/absent" --receipt "$scratch/result.json"
then
  exit 1
else
  test "$?" = 1
fi
python3 - "$scratch/result.json" <<'PY'
import json, sys
with open(sys.argv[1]) as stream:
    report = json.load(stream)
failed = [r["check"] for r in report["checks"] if r["outcome"] != "PASS"]
if report["status"] != "REVIEW_REQUIRED" or failed != ["31 archived public tracker fingerprints"]:
    raise SystemExit("unexpected control outcome")
PY
```

## خلاصة التحقق

اكتمل التحديث المجدول وتطابقت القراءة اللاحقة مع الإصدار الرابع، فلم يُنشأ سجل مكرّر. جرى تصحيح مسار مستودع النظرية عند تشغيل أداة التحقق من مجلّد آخر. نجح المساران المطلق والنسبي ورفض الفحص المسار المفقود. ما زال الخلاف المنهجي موثّقًا، ولم تتغير المعادلات أو العتبات أو النتائج.

## Recurring workflow runtime · 24 December 2026

GitHub reported that it had forced Node 20 actions onto Node 24. The recurring checks now use [checkout 6.1.0](https://github.com/actions/checkout/releases/tag/v6.1.0) and [setup-python 6.3.0](https://github.com/actions/setup-python/releases/tag/v6.3.0) where applicable. The review matched the full commit IDs to release tags and checked each action's declared Node 24 runtime. The upload action already targeted Node 24.

The parsed workflows were identical after removing only these two action version identifiers. Triggers, permissions, job names, conditions, dependency selections, test commands, timeouts and artifact requirements were unchanged. The earlier jobs and warnings remain in GitHub Actions. Check the new hosted run before attributing a pass to these versions.

[Hosted verification](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/actions/workflows/research-integrity.yml)
