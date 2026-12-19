# AMind 1.6.0 更新核验

[更新报告](../../release/amind-v1-increment-2026-12-19/reports/update.zh-CN.md)和[收录清单](../../release/amind-v1-increment-2026-12-19/reports/source-inventory.zh-CN.md)记录资料范围。本轮只更新知识主库和个人安装副本。独立 FDE、Engineering 和 Eval Improve 延用原版本。

| 核验 | 结果 |
|---|---|
| [新快照](validation/snapshot.json) | 238 个新增分析单元、2,088 个新增段落、23,498 条新增论断完成逐条引文绑定核验 |
| [历史快照](validation/historical.json) | 原始 v1、9 月增量和 12 月 7 日版本独立验证通过，当前快照核验了 3,459 个历史文件 |
| [知识测试](validation/knowledge-checks.json) | 143 项通过，含时效切换、署名、迁移链接、附件和检索排序 |
| [应用测试](validation/application-checks.json) | 222 项通过，采用本地测试数据和模拟进程 |
| [安装结果](validation/installation.json) | 备份旧主库并替换为 1.6.0，[再次核对](validation/installed-plan.json)后四个技能与项目文件一致 |
| [安装后检索](validation/installed-retrieval.json) | 在项目目录外运行四组检索，并按论断标识核实访谈发言者与时间戳 |

修复了全库扩容后 TASTE 专题被正文泛称挤出首位的问题，检索现在会给标题中命中的缩写少量加分。静态来源按实际请求记录区分未抓取与抓取失败。旧政策的 11 月生效测试按历史版本识别来源，新增 12 月版单独检查生效边界。

此次采集以可定位的公开文字和原始文件为依据。视频订阅源的七条本期链接保存在发现记录中，未经原文核对的视频内容未生成独立论断。[Physical AI 合集](https://www.anthropic.com/physical-ai)中六个旧案例的站点地图日期为 12 月 15 日，合集标注的发表日为 8 月 27 日。已收录合集和 12 月 16 日新文章。仍未完全复核的入口及替代资料见[来源缺口记录](../../release/amind-v1-increment-2026-12-19/audits/prior-gaps.json)。

[验证汇总](validation/final.json)记录版本、已安装文件指纹及验证记录的哈希。离线测试未调用付费模型，不能用于推断真实业务表现。
