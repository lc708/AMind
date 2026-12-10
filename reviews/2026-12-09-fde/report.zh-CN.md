# AMind FDE 0.1.0 交付与来源核对

2026-12-09 · [技能入口](../../skills/amind-fde/SKILL.md) · [交付工作表](../../skills/amind-fde/assets/field-kit.md) · [门店调拨示例](../../skills/amind-fde/references/example.md) · [离线索引](../../skills/amind-fde/references/evidence.json)

**这次补齐了当日官方合集可见的 4 篇文章。** 专题收录 22 个来源、45 条中文转述，涵盖官方交付方法、公开发言、招聘和培训、合作伙伴、客户案例、研究与工程经验。22 个来源中包含合集页与个人身份页，不能理解为 22 篇独立研究。AMind 1.5.0 的主库仍停在 12 月 7 日。查这个专题请用 `$amind-fde`。

## 本次补了哪些缺口

此前 12 月 7 日的主库快照没有纳入当天发布的 Sticha 主文，9 月 23 日的现代化文章也曾被依赖修改日期的发现流程遗漏。本次从 [Notes from the Field](https://claude.com/resources/collections/notes-from-the-field) 的正文链接枚举，不以 sitemap 修改日期决定是否入选。逐页核对作者与日期，用合集页的四个文章路径和索引做集合相等检查。

| 公开原文 | 对应条目 | 可以据此回答 |
|---|---|---|
| [Abby Sticha，2026-12-07](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents) | agents-01 至 13 | 如何从想法走到生产。第 1 步筛选，第 2 至 5 步调研设计，第 6 至 10 步构建评测和影子运行，第 11 步签批，第 12 至 13 步推广维护 |
| [William Hu，2026-11-13](https://claude.com/resources/articles/building-always-on-agents) | always-01 至 02 | 如何处理跨次状态、事件、唤醒和等待审批 |
| [Diane Sarkis，2026-10-22](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop) | fold-01 至 02 | 哪些拆分值得合并，什么时候仍有并行与上下文隔离的价值 |
| [Jonah Ezekiel、Lexie Tonelli，2026-09-23](https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects) | modern-01 至 02 | 如何分别规定变更正确性、合入权限和分批验证 |

交叉检查了 12 月 7 日主库的段落。包含 Forward Deployed、Frontier Deployed 或 FDE 的 7 个分析单元中，6 个对应下方的 Academy、Accenture、DXC、UST、EPAM 与 HCLTech 来源。另 1 份公共政策 PDF 提到广义派驻支持，不能据此还原 Anthropic 的客户交付制度，未列为专题证据。客户页面底部的相关推荐同样不作为正文命中。

## 谁说过什么

- [Amandeep Khurana，The Product Podcast E310，2026-09-02](https://www.buzzsprout.com/90361/episodes/19741274-anthropic-member-of-technical-staff-on-leading-forward-deployed-engineers-turning-down-2x-pay-and-why-leaders-are-becoming-ics-again-amandeep-khurana-e310) 的节目页逐字稿在 00:09:33 讨论对结果负责、留下产品反馈和可复用方案，00:13:32 讨论使命、开辟新场景和产品信号。按答话起点定位。[次日节目摘要](https://productschool.substack.com/p/anthropic-member-of-technical-staff)用于交叉核对，同一访谈只计一份。
- Kevin Bai 的[个人文章](https://fdepod.substack.com/p/test)谈不同角色能力的结合，[演讲整理](https://www.ai.engineer/talks/KwhgfwOSToQ-forward-deployed-engineering-101)讨论客户自建能力与平台复用，[个人主页](https://zkevinbai.com/)用于身份核对。发言按个人经验处理，演讲整理不当作直接引语。
- [Claude Frontier Academy](https://www.anthropic.com/news/claude-frontier-academy) 的项目说明、Steve Corfield 的具名意见和埃森哲 Ram Ramalingam 的伙伴发言分别定位。[DXC 公告](https://www.anthropic.com/news/dxc-anthropic-alliance)另标 Paul Smith 发言。离线输入「言论」可跨页面找到这些发言人。
- [日本 FDE 职位](https://job-boards.greenhouse.io/anthropic/jobs/5497409008)与 [Staff FDE 职位](https://job-boards.greenhouse.io/anthropic/jobs/5449229008)展示不同岗位的调研、交付、架构与反馈职责。岗位用 Forward，Academy 项目用 Frontier。动态招聘页不证明全公司的汇报关系。

## 间接证据能支持到哪里

[Accenture](https://www.anthropic.com/news/anthropic-accenture-partnership)、[UST](https://www.anthropic.com/news/ust-claude)、[EPAM 所在的认证公告](https://claude.com/resources/articles/four-role-based-claude-certifications)、[HCLTech](https://claude.com/resources/articles/hcltech-joins-claude-partner-network)及上面的 DXC 公告说明伙伴如何配置人才和试验环境。总培训人数不能当作 FDE 人数，计划不能当作已实现收益。

[企业服务公司公告](https://www.anthropic.com/news/enterprise-ai-services-company)说明小组联合交付模式。[Curative 案例](https://claude.com/resources/articles/how-curative-is-building-a-national-provider-network-with-agents-on-claude)示范例外升级。未据此认定 FDE 参与了该案例。[Working with AI](https://www.anthropic.com/research/working-with-ai)提供企业采用的定性访谈。[架构文章](https://www.anthropic.com/engineering/building-effective-agents)和[评测文章](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)只作相邻方法依据。

**覆盖边界。** 可以核实观察日合集完整，无法穷尽全部个人发言、未发布的活动实录、已撤下的岗位和没有署名的客户协作。日期未标的页面保留空值。公开页面内容可能变化。[采集记录](sources.json)保存网址、当次 HTML 字节数与 SHA-256、合集路径和 45 个定位词。交付包不分发全文。采集时已逐条检查定位、具名发言人及已标日期，哈希仅标识当次抓取，离线测试只能复核记录一致性。每条转述是否充分仍要结合上下文判断。

## 验证结果

- 技能结构校验通过。[应用层测试记录](application-checks.json)涵盖 222 项离线测试，其中 11 项为 FDE 专项，涵盖独立复制、来源一致性、跨语言检索、逐条追溯、零分母、未知现金回报和异常输入。首轮发现搜索「代码现代化」时合集排在专文之前，调整排序后重跑通过。
- 单独进行一次模拟售后决策试用。输入月 3,000 单、采用率 40%、每单人工 10 分钟降至 6 分钟、单次 0.6 元、每月运维 800 元、集成费 16,000 元。输出月释放 80 小时、月运行费 1,520 元，现金回本期未知。对演示 48/50 被接受、退换货政策未统一的情境，建议保留人工发送并补充例外验收，正确追溯两处访谈时间码。这次试用独立于离线测试，不能预测真实客户收益。
- [安装回读](installation.json)确认本机只新增 amind-fde。四包内容与仓库逐文件一致，再次预览全部为 unchanged。安装后从其他目录离线验证了合集、访谈定位和测算样例。未对真实客户环境执行任何操作。

## 在仓库复核

```bash
python3 -B skills/amind-fde/scripts/evidence.py --kind field --list
python3 -B skills/amind-fde/scripts/evidence.py 言论
python3 -B skills/amind-fde/scripts/evidence.py --id agents-10
python3 -B skills/amind-fde/scripts/pilot_value.py skills/amind-fde/assets/pilot.json
python3 -B scripts/test_amind_fde.py
python3 -B scripts/verify_amind_application_skills.py --output .codex-tmp/application-checks.json
python3 -B scripts/install_amind_series.py --with-knowledge
```
