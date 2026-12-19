# AMind 1.6.0 知识更新

**采集截至 2026 年 12 月 19 日 16:51（新加坡时间）。** 以 [12 月 7 日版](../../amind-v1-increment-2026-12-07/reports/update.zh-CN.md) 为基线。新收录资料中，能确认的最晚发表日为 12 月 18 日。12 月 19 日当天尚未结束，采集后发布的资料留待下轮复查。

[逐条来源清单](source-inventory.zh-CN.md)列出本次收录的 238 个分析单元。每个单元对应一份可定位的文章、报告、附件或版本。同一项研究的介绍页、论文页和 PDF 可以分别收录，综合判断时按研究去重。

| 收录范围 | 单元数 | 说明 |
|---|---:|---|
| 12 月 8 日至采集时新发表 | 134 | 58 个其他来源单元，76 条 Claude 发布说明 |
| 12 月 7 日漏收 | 9 | 现场交付文章、Import AI 484、社科研究的三个载体、四条发布说明 |
| 12 月 7 日以前的补录 | 38 | 代码现代化、工作论文、产品文章、访谈等 |
| 首次收录，发表日不详 | 48 | 保留可核实的月份、生效日或观察时间 |
| 既有作品修订版 | 9 | 保留旧版，明确各版适用范围 |
| **合计** | **238** | **229 个首次收录单元和 9 个修订版本** |

| 数据 | 12 月 7 日 | 本次增加 | 当前 |
|---|---:|---:|---:|
| 分析单元 | 1,698 | 238 | 1,936 |
| 原文段落 | 22,886 | 2,088 | 24,974 |
| 可检索论断 | 157,496 | 23,498 | 180,994 |
| 时效记录 | 163 | 80 | 243 |
| 人工审核 Gold 样本 | 54 | 0 | 54 |

## 哪些资料会改变检索结果

- **现场交付**　[Notes from the Field](https://claude.com/resources/collections/notes-from-the-field) 的五篇文章均可在主库检索。新增 [Abby Sticha 的项目交付方法](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents)、[Alexander Bricken 的基础设施经验](https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build)及[代码现代化准备](https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects)。常驻代理文章保留新旧版本，合并子代理的文章沿用已有正文。实际使用时可分别追问验收条件、数据权限、运行依赖及责任人。
- **代理工程与评测**　[代码审查数据](https://claude.dev/blog/our-prs-doubled-every-45-days/)中的回退统计未计入后续提交修复。[团队评测做法](https://claude.com/resources/articles/how-teams-evaluate-new-models)保留评分人和任务条件。用这些资料设计评测时，应先确定失败口径和观察周期。
- **经济与科研**　[12 月经济指数](https://www.anthropic.com/research/economic-index-december-2026-report)、[内部代理使用情况](https://www.anthropic.com/institute/scaling-agents)和[社科随机试验](https://www.anthropic.com/research/social-science-rct)分别涉及行业变化、内部活动和项目产出。项目启动、论文投稿和行业生产率各有统计口径，不能由其中一个直接推算其余指标。
- **对齐与风险**　补入[预训练数据研究](https://alignment.anthropic.com/2026/pretraining-misalignment/)、[信息隐瞒披露](https://alignment.anthropic.com/reports/active-concealment-of-information/)和[风险评估更新](https://www.anthropic.com/news/risk-report-updates)。12 月 10 日的更新保留了对失准风险的低评级，但置信度下降。自动化 AI 研发的风险判断调整为不确定。12 月 18 日[下一代 Opus 的相关公告](https://www.anthropic.com/news/expanding-safeguards-ai-research)按未来计划检索。
- **政策版本**　[负责任扩展政策目录](https://www.anthropic.com/responsible-scaling-policy)与 PDF 页首逐一核对了 1.0 至 3.4 共九版的生效日期。上一版的结束时间按下一版生效日推定。[路线图](https://www.anthropic.com/responsible-scaling-policy/roadmap)分别处理 12 月 15 日的签名范围更正、安全子目标完成和对齐子目标部分完成，以及 12 月 18 日的提案节点。提案完成不能推断法律已通过。[使用政策](https://www.anthropic.com/legal/aup)和[隐私政策](https://www.anthropic.com/legal/privacy)分别于 12 月 8 日和 10 日切换版本。
- **产品时效**　[Claude Tag 在 Slack 正式发布](https://claude.com/changelog/claude-tag-in-slack-is-generally-available)和 [Duet 结束研究预览](https://claude.com/changelog/claude-duet-out-of-research-preview)按 12 月 8 日和 10 日切换，地区、套餐和管理员设置继续生效。六条涉及未来生效日期的论断默认不进入当前结果，可用 `--include-inactive` 查阅预告。后续实施情况仍需另查。

## 上次遗漏与本次覆盖边界

[上次未推进的 16 个入口](../audits/prior-gaps.json)逐一重试，8 个完成复核，8 个保留原检查时间。本次共检查 97 个入口，89 个通过。一个网站可以有多个入口。失败数表示入口配置数量，无法据此推算缺少的文章数。

| 入口 | 数量 | 本次结果 |
|---|---:|---|
| 透明度及人工指定来源 | 5 | 已恢复。旧附件地址跳至首页，从官方目录找回 RSP 2.0，SHA-256 与上次保存的原件相同。首页未作为 PDF 入库。 |
| Boris Cherny、Cat Wu 的旧署名链接 | 2 | 已核对。现分别指向产品文档和另一篇已有文章，未把新页面内容归给原作者。 |
| Yuntao Bai 的 arXiv 姓名检索 | 1 | 已恢复。返回 19 条，未见窗口期新发表条目。姓名相同不足以确认作者身份。 |
| Anthropic Notebook | 3 | 主页、当前入口和站点地图连接失败。 |
| Dario Amodei 归档页及署名来源组 | 2 | 归档页返回 404。主页和站点地图覆盖七篇已收录作品，五份声明复查后无须新增。参议院证词直链未能重新获取，保留[政府出版局存档](https://www.govinfo.gov/app/details/CHRG-118shrg53503/CHRG-118shrg53503)中的旧版。 |
| Jared Kaplan 的约翰斯·霍普金斯大学来源 | 2 | [个人目录](https://physics-astronomy.jhu.edu/directory/jared-kaplan/)与履历返回 403，保留既有资料。 |
| 旧政策链接组 | 1 | 10 个旧链接返回 404。已核对[现行透明度入口](https://www.anthropic.com/transparency/voluntary-commitments)和模型训练告知页，无法确认每个旧页面的完整内容。 |

在 8,098 个去重网址中按发表、变更、专题和历史缺口信号选取正文，另含人工指定的核对目标。261 个选定网址及 11 个附件均取得响应和文本。除入库的 238 个单元外，14 个正文未变，12 个只有版式或编辑变化，7 个是迁移地址，1 个使用替代附件。6 个开发者博客迁移地址已与原网址的当前正文核对。完整处置见[正文记录](../delta/source-decisions.jsonl)和[采集清单](../audits/source-fetches.jsonl)。

- [旧风险报告与系统卡](../audits/report-checks.json)另核对了 15 份文件。8 份与已存原件的 SHA-256 相同，1 份能校验旧资源文件标识。另 6 份与旧版正文高度重合，保留下载件及差异核对数据，未将它们视为逐字相同或本期新报告。
- [现场交付专题核对](../audits/field-coverage.json)覆盖独立 FDE 索引的 22 个入口。20 项内容在主库有对应资料，另两项分别为合集导航和个人身份参考。访谈按说话人与时间戳归属，招聘信息仅限具体岗位。独立 FDE 技能仍为 12 月 9 日版。
- 本次新增七个发现入口，涵盖对齐披露、交付合集、产品发布说明、开发者博客第 2 和第 3 页、工作论文和文章订阅源。未重新枚举全部历史网络存档。下次应从 12 月 19 日当天重查晚发条目，再纳入 12 月 20 日起的新内容，同时重试失败入口。

## 如何复查

[源文校验](../audits/source-binding-verification.json)覆盖新增的 23,498 条论断和 2,088 个段落，检查引文、原文位置和内容哈希。[上下文复核](../curation/curation-audit.json)由 AI 完成，额外复核 33 条论断，并给 202 个来源添加范围说明。机器核验能验证引文对应关系，不能代替逐条人工事实核查。既有 54 条人工审核样本保留原样。

从项目根目录运行以下命令，或使用已安装技能目录内的 `scripts/query.py`。

```bash
python3 -B skills/amind/scripts/query.py summary
python3 -B skills/amind/scripts/query.py search "FDE" --current --limit 5 --json
python3 -B skills/amind/scripts/query.py search "Claude Tag Slack" --as-of 2026-12-08 --limit 5 --json
python3 -B skills/amind/scripts/query.py show nuwa1-claim-ea3bc0785cff318fa7713e83 --passage --json
python3 -B scripts/verify_amind_increment.py
```

[完整校验结果](../../../reviews/2026-12-19-update/validation/final.json)包含历史快照、当前索引、离线测试及本机安装一致性检查。
