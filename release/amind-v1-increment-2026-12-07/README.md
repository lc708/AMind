# AMind 1.5.0 · 2026-12-07

本次以 2026-10-30 为基线，保留全部历史记录和 54 条人工校准样本。日常检索使用技能随附的 SQLite 索引。

- [更新说明与范围](reports/update.zh-CN.md)
- [新增来源明细](reports/source-inventory.md)
- [抓取和版本判断](delta/source-decisions.jsonl)
- [选段复核](curation/claim-reviews.jsonl)
- [有效期和历史查询](curation/current-status.jsonl)
- [三项技能更新与验证](../../reviews/2026-12-07-update/report.zh-CN.md)

运行 `python3 -B scripts/verify_amind_increment.py` 验证当前发布。构建流程由 `refresh_amind_snapshot.py`、`curate_amind_december.py` 和 `package_amind_snapshot.py` 实现。保留发布目录不变，新采集应另建日期目录并使用相应的审阅决定。
