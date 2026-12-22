---
name: amind-fde
description: "Research Anthropic's Forward Deployed Engineering (FDE) practice, Notes from the Field, employee interviews and Frontier Deployed Engineer training. Use for enterprise AI discovery, use-case selection, customer workflow redesign, infrastructure readiness, pilot ROI, shadow runs, go-live decisions, adoption, handoff and FDE team design. 适用于前线部署、客户共创、企业 AI 场景筛选、基础设施与试点验收、上线交接和 FDE 团队建设。"
license: Apache-2.0 for original skill material. See LICENSE.txt.
metadata:
  version: "0.5.0"
  series: "AMind"
---

# AMind FDE

从一个可观察的客户结果出发，判断当前能做什么、谁能决定、还缺哪一份证据。按用户语言回答。研究问题直接给有出处的结论，交付问题给已经填入项目事实的工作成果。只展开当前决策需要的部分。

评估试点验收或事故复盘时，按[交付前的证据检查](references/readiness.md)区分预览样本、正式评测与事后审查。运行 `python3 scripts/evidence.py --id incident --json` 可取得带主库编号的示例。

## 选择入口

| 用户想解决的问题 | 先读 | 交付 |
|---|---|---|
| Anthropic 怎么做，谁说过什么，有何分歧 | [来源与归属](references/sources.md) | 观点、原始链接、人物、日期、段落或时间码、适用限制 |
| 值不值得做，先投哪个客户或场景 | [筛选与调研](references/discovery.md) | 机会比较、简单替代方案、前置条件、收益情景 |
| 怎么访谈，需求与例外如何落到方案里 | [筛选与调研](references/discovery.md) | 访谈问题、现状和目标流程、智能体需求文档（ARD） |
| 项目卡在数据、工具接入或容量，首周要找谁 | [交付准备](references/readiness.md) | 按阶段列出负责人、验证凭据与尚未解决的依赖 |
| 如何试点、评测、上线、扩大或交接 | [试点与运营](references/delivery.md) | 验收表、放行建议、回退方案、运营责任 |
| 要不要组建 FDE 团队，如何招聘和复用 | [团队与产品反馈](references/team.md) | 岗位边界、工作样题、交接与产品决策记录 |

具体格式见[交付模板](assets/field-kit.md)。完整示例见[虚构门店案例](references/example.md)。命令均相对本技能根目录，Python 3.9+ 标准库即可运行。无需安装其他技能。

## 工作方式

1. 识别当前阶段和待决定的**具体动作**。先利用用户已给的流程、样本、数据与权限信息。区分已知事实、待客户确认的假设和建议。材料不足时先给可做的部分，并说明哪项信息会改变决定。
2. 对涉及 Anthropic 的实质性主张，用 `python3 scripts/evidence.py --id agents` 或关键词查[专题索引](references/evidence.json)，按[归属规则](references/sources.md)附来源。不要把本技能的模板、数字、决策选项或客户个案说成 Anthropic 的统一要求。用户要近期动态时核对原站和出处日期。
3. 交付任务先比较现成产品、规则、单次模型调用、固定流程和自主智能体。只在需要时增加复杂度。把客户业务价值和供应方是否值得派 FDE 分开判断。
4. 分开记录离线原型、获准的生产影子运行、有限放行和扩大权限。前一阶段的批准不自动延伸到下一阶段。影子结果不驱动实际业务动作。不得虚构测量、签字、客户授权或已执行状态。
5. 结尾给下一步动作、责任角色、完成凭据及停止或重审条件。引用尽量紧邻主张。一般咨询无需整套表格。

## 复核试点证据

涉及客户样本、MCP 技能、数据留存和人工复核时，按[交付准备](references/readiness.md)核实具体配置。用 `python3 scripts/evidence.py --id mcpskills` 查 12 月公告，用 `--kind archive` 追溯 2023 年的政策答复。历史做法只用于提出核对问题。区分首次独立完成和多次尝试后完成，转交评测时附上每题尝试次数。

## 核对外部指标

用 `python3 scripts/evidence.py "课程完成"`、`"经济指数"` 或 `"评分器"` 查原文定位。客户使用数据与外部样本分开呈现。客户培训完成情况、上手能力和业务结果分别验收。参考[核对口径](references/readiness.md)，有完整本地月度文件时用 `scripts/economic_index.py` 核验版本、行数和时间范围。

## 与系列协作

广泛政策判断可交给 `$amind`，实现连接器、应用和运行流程用 `$amind-engineering`，构建评分器、复跑和比较用 `$eval-improve`。交给工程的是触发、输入输出、权限和回退边界，交给评测的是分层样本、判据、反例和版本。拿回结果后由 FDE 汇总客户决策证据。没有这些技能也能独立输出交付方案。纯代码问题或单独调评分器无需启动整套客户流程。
