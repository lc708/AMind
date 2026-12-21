# AMind 1.9.0 · 2026-12-22

The Singapore observation window closes at 02:06:45 on December 22. This release preserves the December 21 edition and adds 216 units, 1,818 passages and 8,900 machine-extracted claims. All 54 original Gold rows remain unchanged.

- Read the [update](reports/update.zh-CN.md), [source inventory](reports/source-inventory.zh-CN.md) and [channel decisions](audits/channels.json).
- Inspect [source coverage](audits/checkpoint-verification.json), [selected bodies](audits/collection-summary.json), [prior gaps](audits/prior-gaps.json) and [field evidence](audits/field-coverage.json).
- The [manifest](manifest.json) binds this snapshot to the shipped knowledge index. Run `python3 -B scripts/verify_amind_snapshot.py --release release/amind-v1-increment-2026-12-22` in the repository root to replay the captures and verify the merged evidence.
- [Validation receipts](../../reviews/2026-12-22-update/validation/final.json) cover the four skills. The [Economic Index check](../../reviews/2026-12-22-update/validation/economic-index.json) records all three official file digests, counts and selected aggregate cells. The large CSV files stay with the publisher.
