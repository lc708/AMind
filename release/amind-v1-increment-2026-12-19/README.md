# AMind 1.6.0 · December 19, 2026

This release adds 238 analysis units to the [December 7 snapshot](../amind-v1-increment-2026-12-07/manifest.json). Collection ended on December 19 in Singapore. The latest confirmed publication day is December 18. Eight of the 97 source entry points remain incompletely checked.

- [中文更新报告](reports/update.zh-CN.md) and [source inventory](reports/source-inventory.zh-CN.md)
- [Disposition of each captured document](delta/source-decisions.jsonl) and [recovery of earlier gaps](audits/prior-gaps.json)
- [Source checkpoints](audits/checkpoint-verification.json), [curation](curation/curation-audit.json) and [release manifest](manifest.json)
- [Offline checks](../../reviews/2026-12-19-update/validation/final.json) and [retrieval guidance](../../skills/amind/references/increment-2026-12-19.md)

The merged tables in `data/` preserve all prior evidence. The new rows, passage processing and version relationships are in `delta/`. The repository contains the source captures and audit records. The installable skill bundles its own index, passages and eligibility decisions. Run the following from the repository root with Git LFS data present.

```bash
python3 -B scripts/verify_amind_snapshot.py --release release/amind-v1-increment-2026-12-19
python3 -B skills/amind/scripts/query.py summary
python3 -B skills/amind/scripts/query.py search "FDE" --current --limit 5 --json
```
