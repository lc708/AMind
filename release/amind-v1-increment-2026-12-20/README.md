# AMind 1.7.0 · December 20, 2026

This increment appends nine backfilled works and three later editions to the [December 19 baseline](../amind-v1-increment-2026-12-19/manifest.json). The latest confirmed publication day remains December 18. The observation cutoff is 01:21 Singapore time on December 20. Eight entry points remain incomplete.

- [中文报告](reports/update.zh-CN.md) and [source inventory](reports/source-inventory.zh-CN.md)
- [Discovery comparison](audits/discovery-comparison.json), [previous gaps](audits/prior-gaps.json), [FDE and companion references](audits/field-coverage.json)
- [Source dispositions](delta/source-decisions.jsonl), [context review](curation/curation-audit.json), [checkpoint verification](audits/checkpoint-verification.json)
- [Release manifest](manifest.json), [offline verification](../../reviews/2026-12-20-update/validation/final.json) and [retrieval notes](../../skills/amind/references/increment-2026-12-20.md)

The merged tables in `data/` preserve all prior rows. The 403 added claim rows include passages retained in later editions. Use the eligibility windows to select current evidence and group related editions by work ID. The observed wording of the Academy restores credits present in the earlier raw HTML. No publication date is inferred from a crawl timestamp.

```bash
python3 -B scripts/verify_amind_snapshot.py --release release/amind-v1-increment-2026-12-20
python3 -B scripts/test_amind_december_20.py
python3 -B skills/amind/scripts/query.py summary
```
