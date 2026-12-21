# AMind 1.8.0 · December 21, 2026

This increment preserves the [December 20 baseline](../amind-v1-increment-2026-12-20/manifest.json) and adds 26 analysis units. The source observation ended at 14:19 Singapore time. The latest confirmed publication in the additions is dated December 19.

- [中文更新报告](reports/update.zh-CN.md) and [26 source records](reports/source-inventory.zh-CN.md)
- [Direct attempts](audits/prior-gaps.json), [eight recovery outcomes](audits/source-recovery.json), [archive provenance](sources/archive-index.json) and [public record checks](audits/public-record-checks.json)
- [Discovery comparison](audits/discovery-comparison.json), [all selected records](delta/source-decisions.jsonl), [field references](audits/field-coverage.json) and [context review](curation/curation-audit.json)
- [Release manifest](manifest.json), [checkpoint verification](audits/checkpoint-verification.json), [verification record](../../reviews/2026-12-21-update/validation/final.json) and [retrieval notes](../../skills/amind/references/increment-2026-12-21.md)

All eight incomplete discovery sources retain their previous success checkpoints. The archived UK responses are historical evidence. The Notebook profile does not establish complete publication coverage. The coauthored paper records use author abstracts checked against manuscripts. Several editions may describe the same research.

Run from the repository root with the Git LFS index present.

```bash
python3 -B scripts/verify_amind_snapshot.py --release release/amind-v1-increment-2026-12-21
python3 -B scripts/test_amind_december_21.py
python3 -B scripts/test_amind_recovery_apps.py
python3 -B skills/amind/scripts/query.py summary
```
