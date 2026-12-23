---
type: zhihu_draft
article_id: 20261223-ai-how-agents-are-transforming-work-2b6976
edition_date: '2026-12-23'
track: ai
status: draft
source_note: '[[2026-12-23_AI_how-agents-are-transforming-work]]'
tags:
- zhihu-draft
- track/ai
---

# 【海外深度精读】智能体如何正在重塑工作

### 备选标题
1. 【海外深度精读】智能体如何正在重塑工作
2. 智能体如何正在重塑工作：来自 Drew Johnston, David Holtz, et al. 的一手长文拆解
3. 为什么这篇关于「AI」的长文值得精读？——《智能体如何正在重塑工作》全译与评注

---

## 导语：为什么今天必读这篇

今天精选一篇来自 OpenAI (via X)、作者 Drew Johnston, David Holtz, et al. 的深度长文《How agents are transforming work》。OpenAI 经济研究团队基于 Codex 真实采用数据，刻画智能体如何把知识工作从短交互推向长时程委派，并给出非开发者跨越采用与跨职能劳动扩张的硬证据，是理解 Agent 经济潜力的关键长文。

## 三条核心洞察 (TL;DR)

- Agentic AI 把工作单元从短聊变成可独立运行数分钟至数小时的委派任务。
- 在 OpenAI 内部，Codex 已占每周输出 token 的 99.8%，法务/招聘等非技术部门也以它为主工具。
- 非开发者采用增速超过开发者；智能体降低跨任务边界成本，扩展个体可完成的工作集合。

---

## 全文深度精读

## 智能体如何正在重塑工作

一篇新的经济研究论文，度量 Codex 在前沿场景下的经济潜力。

智能体式 AI（Agentic AI）把知识工作的基本单元，从一次次短交互，变成可委派的长时程任务。聊天机器人的交互往往短促且自洽；而智能体可以独立运行数分钟乃至数小时，编排工具调用、与环境交互，并迭代逼近解决方案。因此，智能体正迅速成为最强大的工作向 AI 工具。

> **原文金句：** Agentic AI changes the unit of knowledge work from single interactions to delegated, long-horizon tasks. Chatbot interactions are often short and self-contained. Agents can operate independently for minutes or hours while orchestrating tool calls, interacting with environments, and iterating towards solutions. As a result, agents are quickly becoming the most powerful AI tool for work.

过去一年，我们在 OpenAI 内部亲眼见证了这一转变。Codex 向公众发布后的最初几个月，ChatGPT 仍是公司内部默认的工作 AI 工具。直到 2025 年 8 月，OpenAI 普通员工花在 Codex 上的 token 仍不到 10%。而现在，包括法务与招聘等非技术部门在内的每一个部门，都把 Codex 当作主要的工作 AI 工具。这一模式，反映了我们在智能体工具能力扩展、门槛降低之后，对未来工作形态的判断。

![使用 Codex 的活跃用户占比](https://slowcorpus.com/images/20261223-ai-how-agents-are-transforming-work-2b6976/fig_001.png)
*图：使用 Codex 的活跃用户占比*

![来自 Codex 的输出 token 占比](https://slowcorpus.com/images/20261223-ai-how-agents-are-transforming-work-2b6976/fig_002.png)
*图：来自 Codex 的输出 token 占比*

Codex 的采用与其能力同步增长。随着更强模型与新产品功能接入，Codex 能够承担的生产性任务集合不断扩大。在个人用户、组织用户以及 OpenAI 员工三类群体中，我们记录了过去一年的四个趋势：

- 人们用 Codex 做更长时程的工作。到 2026 年 5 月，抽样个人用户中有 80.6% 至少发起过一次估计超过 30 分钟人力工作的 Codex 请求，70.2% 至少有一次估计超过一小时，25.6% 至少有一次估计超过八小时。
- Codex 成为 OpenAI 每个部门的主要 AI 工具。工程团队最先转向，法务、财务与招聘约在 2026 年 4 月也跨越到以 Codex 为主。对普通 OpenAI 员工而言，Codex 现已占其输出 token 的 85% 以上。由于 Codex 用户往往比非用户消耗更多 token，它在总体 token 中的份额更高：Codex 占 OpenAI 内部每周输出 token 的 99.8%。
- 非开发者采用增长尤其迅猛，超过开发者。自 2025 年 8 月以来，非开发者用户在个人侧增长了 137 倍，在组织侧增长了 189 倍，在 OpenAI 内部增长了 12 倍。
- Codex 让 OpenAI 员工能做超出其岗位描述的任务。技术向使用仍以工程师为主，但非技术用户也经常用 Codex 承担编码或技术执行，包括自动化、数据转换、工具搭建、调试与结构化分析。
## 智能体在更难的任务上工作更久

2026 年 5 月，超过 70% 的用户请求 Codex 完成一项若由人来做会超过一小时的任务¹。随着 Codex 独立处理长上下文工作的能力提升，用户从短交互转向更难、时程更长的任务。

下图估计了跨越四个人力时间门槛的个人用户占比：超过 30 分钟、超过一小时、超过四小时、超过八小时²。从 2025 年 12 月到 2026 年 5 月，发起过估计对应超过 30 分钟人力工作请求的用户占比升至 80.6%；超过一小时的升至 70.2%；对应超过八小时的请求占比从低基数起步、增长最快。

![超过人类时间阈值的请求](https://slowcorpus.com/images/20261223-ai-how-agents-are-transforming-work-2b6976/fig_003.png)
*图：超过人类时间阈值的请求*

智能体使用的增长也体现在每日 Codex 运行时长上。在 OpenAI 的日活用户中，最重度用户会在单日请求 Codex 运行许多小时的智能体工作。到 2026 年 6 月，第 99 百分位用户经常每天产生超过 60 小时的 Codex 智能体回合，并分布在多个并行智能体上。随着 Codex 更强大、更可并行，用户从一次只问一个答案，转向在一天中编排多项智能体任务。

![按日活跃用户 (DAU) 百分位划分的 Codex 智能体回合时长](https://slowcorpus.com/images/20261223-ai-how-agents-are-transforming-work-2b6976/fig_004.png)
*图：按日活跃用户 (DAU) 百分位划分的 Codex 智能体回合时长*

## 采用仍在从工程师扩展到 OpenAI 的其余部门

OpenAI 的工程师最先、也较渐进地采用 Codex。到 2025 年 12 月，公司平均工程师已把对 OpenAI 产品使用的大部分转向 Codex。如今，平均工程师有 99% 的输出 token 来自 Codex 而非 ChatGPT。法务、财务与招聘更晚（约 2026 年 4 月）才跨到以 Codex 为主，但过渡更快。如今 OpenAI 的平均律师或招聘同事，有超过 85% 的输出 token 来自 Codex。

![自 2025 年 8 月以来 OpenAI 各部门在 Codex 上的工作占比](https://slowcorpus.com/images/20261223-ai-how-agents-are-transforming-work-2b6976/fig_005.png)
*图：自 2025 年 8 月以来 OpenAI 各部门在 Codex 上的工作占比*

过去六个月，OpenAI 内部的 Codex 使用进一步加深、加强。在活跃内部用户中，各部门合计输出 token 的变化急剧上升。研究部门跳升最大：到 2026 年 6 月，中位数使用量是 2025 年 11 月的 56 倍。客户支持上升 32 倍，工程上升 27 倍；法务增长更渐进，仍达到 11 月水平的 13 倍。

![自 2025 年 11 月以来各部门合计输出 token 的变化](https://slowcorpus.com/images/20261223-ai-how-agents-are-transforming-work-2b6976/fig_006.png)
*图：自 2025 年 11 月以来各部门合计输出 token 的变化*

这两个模式合在一起说明：Codex 如何改变了 OpenAI 用 AI 做生产性工作的方式。全公司用户正把聊天机器人换成智能体作为主要 AI 交互形态，并部署指数级增长的智能体劳动力。

> **原文金句：** These two patterns together illustrate how Codex has transformed how OpenAI uses AI to do productive work. Across the company, users are switching from chatbots to agents as their primary form of AI interaction and are deploying an exponentially growing amount of agentic labor.

## 非开发者是增长最快的用户群体

在所有用户群体——OpenAI、组织与个人——中，Codex 使用都从开发者起步，这本是编码工具的自然受众。但随着 Codex 扩展到更通用的知识工作，非开发者的采用增长得更快。如下方用户增长图所示，在个人、组织与 OpenAI 人群中，每周非开发者用户的增长都快于开发者。到 2026 年 6 月初，个人侧非开发者用户自 2025 年 8 月起增长了 137 倍；组织侧非开发者增长了 189 倍；OpenAI 内部非开发者增长了 12 倍——后者起点本就远高于平均。

这一转变并不意味着每个非开发者都像工程师那样使用 Codex；它意味着更多非开发者开始把 Codex 用于某种智能体式工作。

![开发者](https://slowcorpus.com/images/20261223-ai-how-agents-are-transforming-work-2b6976/fig_007.png)
*图：开发者*

![非开发者](https://slowcorpus.com/images/20261223-ai-how-agents-are-transforming-work-2b6976/fig_008.png)
*图：非开发者*

## Codex 正在扩展可生产工作的边界

Codex 让非技术部门能够加速那些过去受制于技术专长瓶颈的工作流。下方热力图比较了 OpenAI 内部推断出的职业，与 Codex 输出所代表的工作类型。对数据科学与研究而言，工程/编码是最大类别；对财务与业务运营、市场、运营及其他部门而言，知识工作是最大类别。

与此同时，智能体工具可以扩展个体工作者能做的事。例如，业务职能员工用 Codex 完成的工作中，超过四分之一是工程或编码。智能体降低了跨越任务边界的成本，帮助人们去做过去需要更多专业技术支持的相邻工作。

## 这对智能体的经济潜力意味着什么

非工程师员工更多使用智能体工具，扩展了这些工作者能做之事的前沿。这对决定如何重设工作流的企业、对学习哪些技能更有价值的员工，以及对试图理解 AI 如何改变劳动力市场的政策制定者与研究者，都很重要。

我们的论文展示了前沿用户如何在前沿采用有能力的智能体工具。结果表明：当人们能够广泛、低摩擦地使用有能力的智能体工具时，随着工具变强，人们会用它们做更长、更复杂、更跨职能的工作。随着时间推移，这很可能就是未来工作的样子。

> **原文金句：** Our paper shows how frontier users adopt capable agentic tools at the frontier. Our results demonstrate what unfolds when people have broad, low-friction access to capable agentic tools: as the tools improve, people use them for longer, more complex, and more cross-functional work. As time goes on, this is likely to be what the future of work looks like.

## 引用

> 论文引用出处：Drew Johnston and David Holtz and Alex Martin Richmond and Christopher Ong and Prasanna Tambe and Aaron Chatterji (2026)，《The Shift to Agentic AI: Evidence from Codex》，OpenAI。原文 PDF：https://cdn.openai.com/pdf/5d1e1489-21c0-43e4-9d42-f87efdbf0082/the-shift-to-agentic-ai-evidence-from-codex.pdf
> 
> **原文：** *Paper Citation: Drew Johnston and David Holtz and Alex Martin Richmond and Christopher Ong and Prasanna Tambe and Aaron Chatterji (2026), "The Shift to Agentic AI: Evidence from Codex", OpenAI. https://cdn.openai.com/pdf/5d1e1489-21c0-43e4-9d42-f87efdbf0082/the-shift-to-agentic-ai-evidence-from-codex.pdf*

---

## 核心术语与高价值英文表达速查

- **Agentic AI（智能体式人工智能）**：能独立编排工具、与环境交互并在长时程上迭代求解的 AI 形态，相对短交互聊天机器人。
- **long-horizon tasks（长时程任务）**：估计需要数十分钟至数小时人力才能完成的委派工作，是衡量智能体能力的关键维度。
- **output tokens（输出 token）**：文中用来度量各部门 AI 使用强度与主工具切换的核心用量指标。
- **non-developer adoption（非开发者采用）**：编码工具走向通用知识工作后，增长最快的用户扩张曲线。
- **cross-functional work（跨职能工作）**：智能体降低任务边界成本后，员工去做岗位描述之外相邻技术执行的现象。

---

## 原文出处与版权声明

- **原文标题**：How agents are transforming work
- **原作者**：Drew Johnston, David Holtz, et al. (@OpenAI)
- **来源平台**：OpenAI (via X) ｜ **发布时间**：2026-06-25
- **原文直达链接**：https://openai.com/index/how-agents-are-transforming-work
- **声明**：本文为个人学习与双语精读笔记编译整理，观点与版权归原作者所有，强烈推荐点击原文链接支持作者。
