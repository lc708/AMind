# 证据路线与归属

独立快照观察于 2026-12-22，共 45 个来源、101 条中文转述。原文权利归各自权利人。使用[离线索引](evidence.json)时，先看出处类型、发言主体和限制，再给结论。索引中的短定位词可在原页搜索。没有发布日期的页面仅报观察日。专题与 AMind 主库各自版本化。

12 月 22 日补录的 13 条转述均带有 `amind_claim_id`，可用主库查询对应段落。查完整集版本用 `benchrevision`，查预览重叠用 `benchpreview`，查预测留痕用 `prospective`。调查与复测见 `incident`，逐条核对引文见 `sessionreview`，操作手册与授权见 `approvaltrace`。这些资料为用户提供可借鉴的做法，不能据此声称客户或 Anthropic 团队已经采用某一流程。

```bash
python3 scripts/evidence.py --list
python3 scripts/evidence.py --kind field --list
python3 scripts/evidence.py --id agents-10
python3 scripts/evidence.py --kind interview --json
python3 scripts/evidence.py 言论
python3 scripts/evidence.py 复用
python3 scripts/evidence.py 影子 验收
```

输入简短关键词，空格表示需同时匹配。用「言论」找具名发言，speaker 字段指发言人，author 字段保留文章或节目归属。脚本按来源显示最相关的条目，使用 `--id` 加来源名查看该来源全部观点。无命中时退出码为 1，缩短词组、改用人名、查类型或回到原站。搜不到无法证明没说过。

## 先找原始出处

- `index` 是 [Notes from the Field 合集](https://claude.com/resources/collections/notes-from-the-field)。`field` 的五篇分别为 `agents`（投产全过程）、[infra](https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build)（数据、容量和评测准备）、`modern`（现代化）、`fold`（合并子智能体）和 `always`（常驻）。归入合集不等于确认具体作者岗位。
- `episode` 是 Amandeep Khurana 访谈，按节目页答话起点定位。`primer`、`talk` 和 `kevin` 分别为 Kevin Bai 的个人文章、主办方整理的演讲和身份自述。不要把后两者当作同一观点的独立验证，也不要将整理稿写成直接引语。
- `academy` 同时包含机构项目说明和具名高管观点，按条目归属。项目名使用 **Frontier** Deployed Engineer，岗位 `job`、`usrole`、`staff`、`manager` 使用 **Forward** Deployed Engineer。报告中文时保留涉及的原名。只在上下文明确时将 FD 解释为此主题。
- `partner` 覆盖 Accenture、DXC、UST、EPAM 和 HCLTech。区分承诺、试验、实现和测量。`services` 是相关交付模式。`curative` 是客户案例。`work` 是定性研究。`build` 和 `evals` 是相邻工程经验。保持这些边界，即使用户只问一句「Anthropic 觉得呢」。
- `network` 是伙伴支持计划，`cresta` 描述客户自己的驻场团队。看模型选型和复跑用 `six`，内部代理使用研究用 `scaling`。
- 其他企业的做法只在要求比较时另列。不得用第三方故事补写 Anthropic 内部决策。

## 表达结论

直接陈述用 **[公开立场]** 并写清主体，如「Khurana 在访谈中描述」。标注标题链接、发布日期（未知时用观察日）、条目 ID 和定位。涉及精确措辞先查原页。不能核实就转述并说明。**[强框架推断]** 需要至少两件独立作品并说清连接理由，同一文章多步或采访转载只算一次。新客户建议标 **[探索性外推]**，说明依赖的条件与会推翻判断的证据。项目测量与用户陈述另标来源。

例如，`fold-02` 给出保留分工的条件，`curative-01` 展示一个分设复核的案例。可据此设计单循环与独立复核的对比试验。两篇均不能证明某个新客户一定需要多个智能体。

## 查新时防漏

先打开合集逐条枚举文章，核对作者、正文、发布日期和变更。再查 Anthropic 新闻、研究、工程、Claude 客户故事、招聘、公开讲座与访谈原始节目页。检索 Forward/Frontier Deployed、FDE、Applied AI、technical deployment lead 和文中署名，兼查不含缩写的交付案例。职位用招聘编号核对，标题空格差异和地区变体容易误判。不要依赖 sitemap 的 lastmod 或只看标题。去除地区镜像、相关链接误命中、同一节目转载。记录新增、变更、不可核验和排除原因。保留旧 ID，原文改意时另建版本并标明继承关系。动态网页和个人发言无法保证穷尽。

## 12 月 21 日补录

- `taskmix` 连接[多位作者的经济研究](https://arxiv.org/abs/2503.04761)。外部任务分布有助于提出候选场景。选型和收益估算要回到客户样本。
- `mcpskills` 连接[技能正式发布公告](https://claude.com/changelog/skills-from-mcp-servers-are-generally-available)。当前产品设置另查[客户端说明](https://code.claude.com/docs/en/mcp#mcp-skills-default-change)。
- `retention`、`modelcard`、`edgecases` 是英国政府政策回应的存档。每条保留原始地址、存档地址和抓取时间。没有依据把信件日期当作网页发布日期。对照今日流程的核对步骤属于 AMind 建议。
- 新增条目的 `amind_claim_id` 可在主库用 `query.py show <ID> --passage` 核对。三篇存档在主库搜索时使用 `--include-inactive`。本技能仍可单独安装。

## 12 月 22 日补充

在 [Academy 管理接口](https://platform.claude.com/docs/en/manage-claude/academy-enrollments) 核对培训记录，用[经济指数](https://huggingface.co/datasets/Anthropic/EconomicIndex/blob/main/v1.0/README.md)明确外部样本边界。参照[对齐评测](https://alignment.anthropic.com/training/evaluations/)、[延迟实验](https://platform.claude.com/cookbook/latency-optimization-latency-optimization)及 [Jan Leike 的个人分析](https://aligned.substack.com/p/crisp-and-fuzzy-tasks)设计试点判据。五个来源共新增 12 条可回溯至主库的转述。
