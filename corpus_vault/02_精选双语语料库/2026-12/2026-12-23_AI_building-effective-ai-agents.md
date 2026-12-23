---
type: bilingual_article
article_id: 20261223-ai-building-effective-ai-agents-7d24e5
edition_date: '2026-12-23'
track: ai
title: 构建有效的 AI Agent：从简单可组合模式出发
title_orig: Building effective AI agents
source_platform: Anthropic Engineering (via X)
author: Erik Schluntz & Barry Zhang
author_handle: '@AnthropicAI'
original_url: https://x.com/AnthropicAI
canonical_url: https://www.anthropic.com/engineering/building-effective-agents
published_at: '2024-12-19'
source_lang: en
word_count: 2818
reading_minutes: 13
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 构建有效的 AI Agent：从简单可组合模式出发
#### Building effective AI agents

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：Anthropic Engineering (via X) ｜ **作者**：Erik Schluntz & Barry Zhang (@AnthropicAI)
> - **发布时间**：2024-12-19 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~2818 词（约 13 分钟）
> - **原文链接**：[阅读原文](https://www.anthropic.com/engineering/building-effective-agents) ｜ [X 原帖](https://x.com/AnthropicAI)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-23_AI_building-effective-ai-agents_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261223-ai-building-effective-ai-agents-7d24e5-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261223-ai-building-effective-ai-agents-7d24e5-a4.pdf]]

## 今日入选理由

Anthropic 一线工程师总结的 Agent 架构黄金指南：清晰界定 Workflow 与自主 Agent 边界，反驳过度封装框架，给出 5 种可组合编排模式与 ACI 工具接口设计原则，极具长期工程参考价值。

## 核心洞察 (TL;DR)

- 最成功的实现往往不用复杂框架，而是用简单、可组合的模式；许多应用优化单次LLM调用，加上检索与上下文示例就已足够。
- Workflow沿预定义代码路径编排，强调可预测与一致；Agent由模型动态决定流程和工具使用，适合步骤数无法预知的开放问题，但会牺牲延迟、成本并放大误差。
- 生产中常见提示链、路由、并行化、编排者-工作者、评估者-优化者五种模式；落地应保持设计简单、显式展示规划，并精心打磨工具文档这一Agent-计算机接口。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261223-ai-building-effective-ai-agents-7d24e5` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
Note: Much of the tooling landscape described in this post has changed since December 2024. For our current approach, see how we built Claude Managed Agentsand the Managed Agents documentation. Over the past year, we've worked with dozens of teams building large language model (LLM) agents across industries. Consistently, the most successful implementations weren't using complex frameworks or specialized libraries. Instead, they were building with simple, composable patterns.
> 说明：自 2024 年 12 月以来，本文所描述的工具生态已发生很大变化。关于我们当前的做法，请参阅我们如何构建 Claude Managed Agents 以及 Managed Agents 文档。过去一年里，我们与数十个团队共事，他们在各行各业构建大语言模型 (LLM) 智能体 (agent)。始终如一的是，最成功的实现并未使用复杂框架或专用库。相反，他们采用简单、可组合的模式来构建。

<!-- block:p002 type:paragraph -->
In this post, we share what we’ve learned from working with our customers and building agents ourselves, and give practical advice for developers on building effective agents.
> 在本文中，我们分享与客户合作以及亲自构建智能体过程中的所学，并为开发者提供关于构建高效智能体的实用建议。

<!-- block:h003 type:heading -->
### What are agents?
> 什么是智能体？

<!-- block:p004 type:paragraph -->
"Agent" can be defined in several ways. Some customers define agents as fully autonomous systems that operate independently over extended periods, using various tools to accomplish complex tasks. Others use the term to describe more prescriptive implementations that follow predefined workflows. At Anthropic, we categorize all these variations as agentic systems, but draw an important architectural distinction between workflows and agents:
> “智能体 (Agent)”可以有多种定义。一些客户将智能体定义为完全自主的系统，能够在较长时间内独立运行，并使用各种工具完成复杂任务。另一些人则用该术语描述更为规定性的实现，即遵循预定义的工作流 (workflow)。在 Anthropic，我们将所有这些变体都归类为智能体系统 (agentic systems)，但在工作流与智能体之间划出一条重要的架构区分：

<!-- block:l005 type:list_item -->
- Workflows are systems where LLMs and tools are orchestrated through predefined code paths.
> 工作流是通过预定义代码路径来编排 LLM 与工具的系统。

<!-- block:l006 type:list_item -->
- Agents, on the other hand, are systems where LLMs dynamically direct their own processes and tool usage, maintaining control over how they accomplish tasks.
> 另一方面，智能体是由 LLM 动态主导自身流程与工具使用、并掌控如何完成任务的系统。

<!-- block:p007 type:paragraph -->
Below, we will explore both types of agentic systems in detail. In Appendix 1 (“Agents in Practice”), we describe two domains where customers have found particular value in using these kinds of systems.
> 下文将详细探讨这两类智能体系统。在附录 1（“实践中的智能体 (Agents in Practice)”）中，我们描述了客户在使用这类系统时发现特别有价值的两个领域。

<!-- block:h008 type:heading -->
### When (and when not) to use agents
> 何时使用智能体（以及何时不用）

<!-- block:p009 type:paragraph -->
When building applications with LLMs, we recommend finding the simplest solution possible, and only increasing complexity when needed. This might mean not building agentic systems at all. Agentic systems often trade latency and cost for better task performance, and you should consider when this tradeoff makes sense.
> 在使用 LLM 构建应用时，我们建议尽可能寻找最简单的解决方案，只在必要时才增加复杂度。这可能意味着根本不构建智能体系统。智能体系统常常以延迟和成本换取更好的任务表现，你应当考虑这种权衡在何时是合理的。

<!-- block:p010 type:paragraph -->
When more complexity is warranted, workflows offer predictability and consistency for well-defined tasks, whereas agents are the better option when flexibility and model-driven decision-making are needed at scale. For many applications, however, optimizing single LLM calls with retrieval and in-context examples is usually enough.
> 当更高的复杂度确有必要时，工作流能为定义明确的任务提供可预测性与一致性，而在需要大规模灵活性以及由模型驱动的决策时，智能体是更好的选择。不过，对许多应用而言，通过检索 (retrieval) 与上下文示例 (in-context examples) 来优化单次 LLM 调用通常就已足够。

<!-- block:h011 type:heading -->
### When and how to use frameworks
> 何时以及如何使用框架

<!-- block:p012 type:paragraph -->
There are many frameworks that make agentic systems easier to implement, including:
> 有许多框架可以让智能体系统更容易实现，包括：

<!-- block:l013 type:list_item -->
- The Claude Agent SDK;
> Claude Agent SDK；

<!-- block:l014 type:list_item -->
- Strands Agents SDK by AWS;
> AWS 的 Strands Agents SDK；

<!-- block:l015 type:list_item -->
- Rivet, a drag and drop GUI LLM workflow builder; and
> Rivet，一款拖拽式图形用户界面 (GUI) 的大语言模型 (LLM) 工作流构建器；以及

<!-- block:l016 type:list_item -->
- Vellum, another GUI tool for building and testing complex workflows.
> Vellum，另一款用于构建和测试复杂工作流的图形用户界面工具。

<!-- block:p017 type:paragraph -->
These frameworks make it easy to get started by simplifying standard low-level tasks like calling LLMs, defining and parsing tools, and chaining calls together. However, they often create extra layers of abstraction that can obscure the underlying prompts and responses, making them harder to debug. They can also make it tempting to add complexity when a simpler setup would suffice.
> 这些框架通过简化调用大语言模型、定义与解析工具、以及将多次调用串联起来等标准底层任务，让上手变得容易。然而，它们往往会增加额外的抽象层，从而掩盖底层的提示词 (prompt) 与响应，使调试更加困难。它们也可能诱使你在更简单的方案就已足够时，反而增加复杂度。

<!-- block:p018 type:paragraph -->
We suggest that developers start by using LLM APIs directly: many patterns can be implemented in a few lines of code. If you do use a framework, ensure you understand the underlying code. Incorrect assumptions about what's under the hood are a common source of customer error.
> 我们建议开发者从直接使用大语言模型 API 入手：许多模式只需几行代码即可实现。如果你确实使用框架，请确保理解其底层代码。对“引擎盖下”实际发生了什么做出错误假设，是客户出错的常见来源。

<!-- block:p019 type:paragraph -->
See our cookbook for some sample implementations.
> 请参阅我们的实战手册 (cookbook)，其中提供了一些示例实现。

<!-- block:h020 type:heading -->
### Building blocks, workflows, and agents
> 构建模块、工作流与智能体

<!-- block:p021 type:paragraph -->
In this section, we’ll explore the common patterns for agentic systems we’ve seen in production. We'll start with our foundational building block—the augmented LLM—and progressively increase complexity, from simple compositional workflows to autonomous agents.
> 在本节中，我们将探讨我们在生产环境中见到的智能体系统 (agentic systems) 的常见模式。我们将从基础构建模块——增强型大语言模型 (augmented LLM)——开始，并逐步提升复杂度，从简单的组合式工作流一直到自主智能体。

<!-- block:h022 type:heading -->
#### Building block: The augmented LLM
> 构建模块：增强型大语言模型

<!-- block:p023 type:paragraph -->
The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory. Our current models can actively use these capabilities—generating their own search queries, selecting appropriate tools, and determining what information to retain.
> 智能体系统的基本构建模块，是经过检索 (retrieval)、工具 (tools) 与记忆 (memory) 等增强能力强化的大语言模型。我们当前的模型能够主动运用这些能力——自行生成搜索查询、选择合适的工具，并决定保留哪些信息。

<!-- block:i001 type:image -->
![[20261223-ai-building-effective-ai-agents-7d24e5_fig_001.png]]
*The augmented LLM*
> 增强型大语言模型 (Augmented LLM)

<!-- block:p024 type:paragraph -->
We recommend focusing on two key aspects of the implementation: tailoring these capabilities to your specific use case and ensuring they provide an easy, well-documented interface for your LLM. While there are many ways to implement these augmentations, one approach is through our recently released Model Context Protocol, which allows developers to integrate with a growing ecosystem of third-party tools with a simple client implementation.
> 我们建议在实现上聚焦两个方面：将这些能力针对你的具体用例进行定制，并确保它们为大语言模型提供易于使用、文档完善的接口。实现这些增强能力的方式有很多，其中一种是通过我们最近发布的模型上下文协议 (Model Context Protocol)，它允许开发者借助简单的客户端实现，接入不断壮大的第三方工具生态。

<!-- block:p025 type:paragraph -->
For the remainder of this post, we'll assume each LLM call has access to these augmented capabilities.
> 在本文余下部分，我们将假定每一次大语言模型调用都能使用这些增强能力。

<!-- block:h026 type:heading -->
#### Workflow: Prompt chaining
> 工作流：提示链

<!-- block:p027 type:paragraph -->
Prompt chaining decomposes a task into a sequence of steps, where each LLM call processes the output of the previous one. You can add programmatic checks (see "gate” in the diagram below) on any intermediate steps to ensure that the process is still on track.
> 提示链 (Prompt chaining) 将任务分解为一系列步骤，其中每一次大语言模型调用都处理上一次调用的输出。你可以在任意中间步骤加入程序化检查（见下图中的“门控 (gate)”），以确保流程仍在正轨上。

<!-- block:i002 type:image -->
![[20261223-ai-building-effective-ai-agents-7d24e5_fig_002.png]]
*The prompt chaining workflow*
> 提示链工作流 (Prompt Chaining)

<!-- block:p028 type:paragraph -->
When to use this workflow: This workflow is ideal for situations where the task can be easily and cleanly decomposed into fixed subtasks. The main goal is to trade off latency for higher accuracy, by making each LLM call an easier task.
> 何时使用此工作流：当任务可以轻松、清晰地分解为固定子任务时，此工作流最为理想。其主要目标是以延迟换取更高的准确率，让每一次大语言模型调用都成为一项更简单的任务。

<!-- block:p029 type:paragraph -->
Examples where prompt chaining is useful:
> 提示词链式调用 (Prompt Chaining) 适用的示例：

<!-- block:l030 type:list_item -->
- Generating Marketing copy, then translating it into a different language.
> 先生成营销文案，再将其翻译成另一种语言。

<!-- block:l031 type:list_item -->
- Writing an outline of a document, checking that the outline meets certain criteria, then writing the document based on the outline.
> 先撰写文档大纲，检查大纲是否满足特定标准，再依据大纲撰写文档。

<!-- block:h032 type:heading -->
#### Workflow: Routing
> 工作流：路由 (Routing)

<!-- block:p033 type:paragraph -->
Routing classifies an input and directs it to a specialized followup task. This workflow allows for separation of concerns, and building more specialized prompts. Without this workflow, optimizing for one kind of input can hurt performance on other inputs.
> 路由会对输入进行分类，并将其导向专门的后续任务。这种工作流有助于实现关注点分离，并构建更专门化的提示词。若没有这种工作流，针对某一类输入进行优化，可能会损害对其他输入的表现。

<!-- block:i003 type:image -->
![[20261223-ai-building-effective-ai-agents-7d24e5_fig_003.png]]
*The routing workflow*
> 路由工作流 (Routing)

<!-- block:p034 type:paragraph -->
When to use this workflow: Routing works well for complex tasks where there are distinct categories that are better handled separately, and where classification can be handled accurately, either by an LLM or a more traditional classification model/algorithm.
> 何时使用此工作流：当复杂任务中存在更适合分别处理的明确类别，且分类可由大语言模型 (LLM) 或更传统的分类模型/算法准确完成时，路由效果良好。

<!-- block:p035 type:paragraph -->
Examples where routing is useful:
> 路由适用的示例：

<!-- block:l036 type:list_item -->
- Directing different types of customer service queries (general questions, refund requests, technical support) into different downstream processes, prompts, and tools.
> 将不同类型的客服查询（一般问题、退款请求、技术支持）导向不同的下游流程、提示词和工具。

<!-- block:l037 type:list_item -->
- Routing easy/common questions to smaller, cost-efficient models like Claude Haiku 4.5 and hard/unusual questions to more capable models like Claude Sonnet 4.5 to optimize for best performance.
> 将简单/常见问题路由到更小、更具成本效益的模型（如 Claude Haiku 4.5），将困难/不常见问题路由到能力更强的模型（如 Claude Sonnet 4.5），以优化整体表现。

<!-- block:h038 type:heading -->
#### Workflow: Parallelization
> 工作流：并行化 (Parallelization)

<!-- block:p039 type:paragraph -->
LLMs can sometimes work simultaneously on a task and have their outputs aggregated programmatically. This workflow, parallelization, manifests in two key variations:
> 大语言模型有时可以同时处理同一任务，并以编程方式聚合其输出。这种并行化工作流主要体现为两种变体：

<!-- block:l040 type:list_item -->
- Sectioning: Breaking a task into independent subtasks run in parallel.
> 分段 (Sectioning)：将任务拆分为可并行运行的独立子任务。

<!-- block:l041 type:list_item -->
- Voting: Running the same task multiple times to get diverse outputs.
> 投票 (Voting)：多次运行同一任务以获得多样化的输出。

<!-- block:i004 type:image -->
![[20261223-ai-building-effective-ai-agents-7d24e5_fig_004.png]]
*The parallelization workflow*
> 并行化工作流 (Parallelization)

<!-- block:p042 type:paragraph -->
When to use this workflow: Parallelization is effective when the divided subtasks can be parallelized for speed, or when multiple perspectives or attempts are needed for higher confidence results. For complex tasks with multiple considerations, LLMs generally perform better when each consideration is handled by a separate LLM call, allowing focused attention on each specific aspect.
> 何时使用此工作流：当拆分后的子任务可以并行执行以提升速度，或需要多种视角或多次尝试以获得更高置信度的结果时，并行化十分有效。对于涉及多重考量的复杂任务，若由单独的 LLM 调用分别处理每一项考量，使注意力聚焦于每个具体方面，大语言模型通常表现更好。

<!-- block:p043 type:paragraph -->
Examples where parallelization is useful:
> 并行化适用的示例：

<!-- block:l044 type:list_item -->
- Sectioning:Implementing guardrails where one model instance processes user queries while another screens them for inappropriate content or requests. This tends to perform better than having the same LLM call handle both guardrails and the core response.Automating evals for evaluating LLM performance, where each LLM call evaluates a different aspect of the model’s performance on a given prompt.
> 分段 (Sectioning)：实施护栏 (Guardrails)，由一个模型实例处理用户查询，同时另一个实例筛查不当内容或请求。这通常比让同一次 LLM 调用同时承担护栏与核心回复效果更好。自动化评估 (Evals)，用于评估 LLM 表现：每次 LLM 调用针对给定提示 (Prompt) 评估模型表现的不同方面。

<!-- block:l045 type:list_item -->
- Implementing guardrails where one model instance processes user queries while another screens them for inappropriate content or requests. This tends to perform better than having the same LLM call handle both guardrails and the core response.
> 实施护栏 (Guardrails)：由一个模型实例处理用户查询，同时另一个实例筛查不当内容或请求。这通常比让同一次 LLM 调用同时承担护栏与核心回复效果更好。

<!-- block:l046 type:list_item -->
- Automating evals for evaluating LLM performance, where each LLM call evaluates a different aspect of the model’s performance on a given prompt.
> 自动化评估 (Evals)，用于评估 LLM 表现：每次 LLM 调用针对给定提示 (Prompt) 评估模型表现的不同方面。

<!-- block:l047 type:list_item -->
- Voting:Reviewing a piece of code for vulnerabilities, where several different prompts review and flag the code if they find a problem.Evaluating whether a given piece of content is inappropriate, with multiple prompts evaluating different aspects or requiring different vote thresholds to balance false positives and negatives.
> 投票 (Voting)：审查一段代码是否存在漏洞，由若干不同提示分别审查，并在发现问题时报出该代码。评估给定内容是否不当，由多个提示评估不同方面，或要求不同的投票阈值，以平衡假阳性与假阴性。

<!-- block:l048 type:list_item -->
- Reviewing a piece of code for vulnerabilities, where several different prompts review and flag the code if they find a problem.
> 审查一段代码是否存在漏洞：由若干不同提示分别审查，并在发现问题时报出该代码。

<!-- block:l049 type:list_item -->
- Evaluating whether a given piece of content is inappropriate, with multiple prompts evaluating different aspects or requiring different vote thresholds to balance false positives and negatives.
> 评估给定内容是否不当：由多个提示评估不同方面，或要求不同的投票阈值，以平衡假阳性 (False Positives) 与假阴性 (False Negatives)。

<!-- block:h050 type:heading -->
#### Workflow: Orchestrator-workers
> 工作流：编排者-工作者 (Orchestrator-Workers)

<!-- block:p051 type:paragraph -->
In the orchestrator-workers workflow, a central LLM dynamically breaks down tasks, delegates them to worker LLMs, and synthesizes their results.
> 在编排者-工作者工作流中，一个中心 LLM 会动态拆解任务，将其委派给工作者 LLM，并综合它们的结果。

<!-- block:i005 type:image -->
![[20261223-ai-building-effective-ai-agents-7d24e5_fig_005.png]]
*The orchestrator-workers workflow*
> 编排器–工作者工作流 (Orchestrator-Workers)

<!-- block:p052 type:paragraph -->
When to use this workflow: This workflow is well-suited for complex tasks where you can’t predict the subtasks needed (in coding, for example, the number of files that need to be changed and the nature of the change in each file likely depend on the task). Whereas it’s topographically similar, the key difference from parallelization is its flexibility—subtasks aren't pre-defined, but determined by the orchestrator based on the specific input.
> 何时使用此工作流：该工作流非常适合那些无法预先预测所需子任务的复杂任务（例如在编程中，需要修改的文件数量以及每个文件中变更的性质，很可能取决于具体任务）。尽管它在拓扑结构上与并行化相似，但关键区别在于灵活性——子任务并非预先定义，而是由编排者根据具体输入来确定。

<!-- block:p053 type:paragraph -->
Example where orchestrator-workers is useful:
> 编排者-工作者适用的示例：

<!-- block:l054 type:list_item -->
- Coding products that make complex changes to multiple files each time.
> 每次都要对多个文件做出复杂修改的编程产品。

<!-- block:l055 type:list_item -->
- Search tasks that involve gathering and analyzing information from multiple sources for possible relevant information.
> 需要从多个来源收集并分析信息、以寻找可能相关信息的搜索任务。

<!-- block:h056 type:heading -->
#### Workflow: Evaluator-optimizer
> 工作流：评估者-优化者 (Evaluator-Optimizer)

<!-- block:p057 type:paragraph -->
In the evaluator-optimizer workflow, one LLM call generates a response while another provides evaluation and feedback in a loop.
> 在评估器-优化器工作流 (evaluator-optimizer workflow) 中，一次大语言模型 (LLM) 调用生成回复，另一次则在循环中提供评估与反馈。

<!-- block:i006 type:image -->
![[20261223-ai-building-effective-ai-agents-7d24e5_fig_006.png]]
*The evaluator-optimizer workflow*
> 评估器–优化器工作流 (Evaluator-Optimizer)

<!-- block:p058 type:paragraph -->
When to use this workflow: This workflow is particularly effective when we have clear evaluation criteria, and when iterative refinement provides measurable value. The two signs of good fit are, first, that LLM responses can be demonstrably improved when a human articulates their feedback; and second, that the LLM can provide such feedback. This is analogous to the iterative writing process a human writer might go through when producing a polished document.
> 何时使用此工作流：当我们拥有清晰的评估标准，且迭代优化能带来可衡量的价值时，这一工作流尤为有效。判断其是否适用有两个标志：第一，当人类清晰表达反馈时，LLM 的回复能够被切实改进；第二，LLM 本身也能提供此类反馈。这类似于人类作者在打磨一篇精炼文稿时所经历的迭代写作过程。

<!-- block:p059 type:paragraph -->
Examples where evaluator-optimizer is useful:
> 评估器-优化器适用的示例：

<!-- block:l060 type:list_item -->
- Literary translation where there are nuances that the translator LLM might not capture initially, but where an evaluator LLM can provide useful critiques.
> 文学翻译：其中存在译者 LLM 最初可能无法捕捉的细微差别，但评估者 LLM 可以提供有用的批评意见。

<!-- block:l061 type:list_item -->
- Complex search tasks that require multiple rounds of searching and analysis to gather comprehensive information, where the evaluator decides whether further searches are warranted.
> 复杂搜索任务：需要多轮搜索与分析才能收集全面信息，由评估者决定是否有必要继续搜索。

<!-- block:h062 type:heading -->
#### Agents
> 智能体

<!-- block:i007 type:image -->
![[20261223-ai-building-effective-ai-agents-7d24e5_fig_007.png]]
*Autonomous agent*
> 自主智能体 (Autonomous Agent)

<!-- block:p063 type:paragraph -->
Agents are emerging in production as LLMs mature in key capabilities—understanding complex inputs, engaging in reasoning and planning, using tools reliably, and recovering from errors. Agents begin their work with either a command from, or interactive discussion with, the human user. Once the task is clear, agents plan and operate independently, potentially returning to the human for further information or judgement. During execution, it's crucial for the agents to gain “ground truth” from the environment at each step (such as tool call results or code execution) to assess its progress. Agents can then pause for human feedback at checkpoints or when encountering blockers. The task often terminates upon completion, but it’s also common to include stopping conditions (such as a maximum number of iterations) to maintain control.
> 随着 LLM 在关键能力上日趋成熟——理解复杂输入、进行推理与规划、可靠地使用工具，以及从错误中恢复——智能体 (Agents) 正进入生产环境。智能体的工作始于人类用户的指令，或与用户的交互式讨论。一旦任务明确，智能体便独立规划并执行，并可能在需要时回到人类处获取更多信息或判断。在执行过程中，智能体必须在每一步从环境中获取“地面真相 (ground truth)”（例如工具调用结果或代码执行结果），以评估自身进展。智能体随后可以在检查点或遇到阻碍时暂停，等待人类反馈。任务通常在完成后终止，但纳入停止条件（例如最大迭代次数）以保持控制也很常见。

<!-- block:p064 type:paragraph -->
Agents can handle sophisticated tasks, but their implementation is often straightforward. They are typically just LLMs using tools based on environmental feedback in a loop. It is therefore crucial to design toolsets and their documentation clearly and thoughtfully. We expand on best practices for tool development in Appendix 2 ("Prompt Engineering your Tools").
> 智能体可以处理复杂任务，但其实现往往并不复杂。它们通常只是在循环中基于环境反馈使用工具的 LLM。因此，清晰而审慎地设计工具集及其文档至关重要。我们在附录 2（“为你的工具做提示工程 (Prompt Engineering your Tools)”）中进一步阐述了工具开发的最佳实践。

<!-- block:p065 type:paragraph -->
When to use agents: Agents can be used for open-ended problems where it’s difficult or impossible to predict the required number of steps, and where you can’t hardcode a fixed path. The LLM will potentially operate for many turns, and you must have some level of trust in its decision-making. Agents' autonomy makes them ideal for scaling tasks in trusted environments.
> 何时使用智能体：智能体可用于开放式问题——难以或无法预测所需步骤数量，且无法硬编码固定路径的场景。LLM 可能会运行许多轮次，你必须对其决策具备一定程度的信任。智能体的自主性使其非常适合在可信环境中扩展任务规模。

<!-- block:p066 type:paragraph -->
The autonomous nature of agents means higher costs, and the potential for compounding errors. We recommend extensive testing in sandboxed environments, along with the appropriate guardrails.
> 智能体的自主性意味着更高的成本，以及错误可能层层叠加。我们建议在沙盒环境中进行充分测试，并配合适当的护栏 (guardrails)。

<!-- block:p067 type:paragraph -->
Examples where agents are useful:
> 智能体适用的示例：

<!-- block:p068 type:paragraph -->
The following examples are from our own implementations:
> 以下示例来自我们自己的实现：

<!-- block:l069 type:list_item -->
- A coding Agent to resolve SWE-bench tasks, which involve edits to many files based on a task description;
> 一个用于解决 SWE-bench 任务的编程智能体，这些任务需要根据任务描述对多个文件进行编辑；

<!-- block:l070 type:list_item -->
- Our “computer use” reference implementation, where Claude uses a computer to accomplish tasks.
> 我们的“计算机使用 (computer use)”参考实现，其中 Claude 使用计算机来完成任务。

<!-- block:i008 type:image -->
![[20261223-ai-building-effective-ai-agents-7d24e5_fig_008.png]]
*High-level flow of a coding agent*
> 编程智能体的高层流程

<!-- block:h071 type:heading -->
### Combining and customizing these patterns
> 组合与定制这些模式

<!-- block:p072 type:paragraph -->
These building blocks aren't prescriptive. They're common patterns that developers can shape and combine to fit different use cases. The key to success, as with any LLM features, is measuring performance and iterating on implementations. To repeat: you should consider adding complexity only when it demonstrably improves outcomes.
> 这些构建模块并非规定性的。它们是开发者可以塑造并组合、以适配不同用例的常见模式。与任何 LLM 功能一样，成功的关键在于衡量性能并迭代实现。重申一遍：只有当增加复杂度能被证明改善结果时，才应考虑这样做。

<!-- block:h073 type:heading -->
### Summary
> 总结

<!-- block:p074 type:paragraph -->
Success in the LLM space isn't about building the most sophisticated system. It's about building the right system for your needs. Start with simple prompts, optimize them with comprehensive evaluation, and add multi-step agentic systems only when simpler solutions fall short.
> 在 LLM 领域，成功并不在于构建最复杂精密的系统，而在于构建符合你需求的正确系统。从简单的提示词 (prompts) 开始，通过全面评估加以优化，只有当更简单的方案力有不逮时，才加入多步骤智能体系统 (agentic systems)。

<!-- block:p075 type:paragraph -->
When implementing agents, we try to follow three core principles:
> 在实现智能体 (agents) 时，我们尽量遵循三条核心原则：

<!-- block:l076 type:list_item -->
- Maintain simplicity in your agent's design.
> 在智能体设计中保持简洁。

<!-- block:l077 type:list_item -->
- Prioritize transparency by explicitly showing the agent’s planning steps.
> 通过明确展示智能体的规划步骤，优先保证透明度。

<!-- block:l078 type:list_item -->
- Carefully craft your agent-computer interface (ACI) through thorough tool documentation and testing.
> 通过详尽的工具文档与测试，精心打造智能体-计算机接口 (agent-computer interface, ACI)。

<!-- block:p079 type:paragraph -->
Frameworks can help you get started quickly, but don't hesitate to reduce abstraction layers and build with basic components as you move to production. By following these principles, you can create agents that are not only powerful but also reliable, maintainable, and trusted by their users.
> 框架能帮你快速起步，但在走向生产环境时，不要犹豫减少抽象层，改用基础组件来构建。遵循这些原则，你就能打造不仅强大，而且可靠、可维护、并赢得用户信任的智能体。

<!-- block:h080 type:heading -->
### Appendix 1: Agents in practice
> 附录 1：实践中的智能体

<!-- block:p081 type:paragraph -->
Our work with customers has revealed two particularly promising applications for AI agents that demonstrate the practical value of the patterns discussed above. Both applications illustrate how agents add the most value for tasks that require both conversation and action, have clear success criteria, enable feedback loops, and integrate meaningful human oversight.
> 我们与客户的合作揭示了 AI 智能体两个特别有前景的应用，它们展示了上文所讨论模式的实用价值。这两个应用都说明：对于既需要对话又需要行动、具备清晰成功标准、能够形成反馈循环 (feedback loops)、并融入有意义的人类监督的任务，智能体如何带来最大价值。

<!-- block:h082 type:heading -->
#### A. Customer support
> A. 客户支持

<!-- block:p083 type:paragraph -->
Customer support combines familiar chatbot interfaces with enhanced capabilities through tool integration. This is a natural fit for more open-ended agents because:
> 客户支持将人们熟悉的聊天机器人界面，与通过工具集成增强的能力结合起来。它天然适合更开放式的智能体，原因在于：

<!-- block:l084 type:list_item -->
- Support interactions naturally follow a conversation flow while requiring access to external information and actions;
> 支持交互天然遵循对话流程，同时又需要访问外部信息并执行操作；

<!-- block:l085 type:list_item -->
- Tools can be integrated to pull customer data, order history, and knowledge base articles;
> 工具可以集成进来，以拉取客户数据、订单历史和知识库文章；

<!-- block:l086 type:list_item -->
- Actions such as issuing refunds or updating tickets can be handled programmatically; and
> 退款发放或工单更新等操作可以通过程序化方式处理；并且

<!-- block:l087 type:list_item -->
- Success can be clearly measured through user-defined resolutions.
> 成功与否可以通过用户定义的解决结果清晰衡量。

<!-- block:p088 type:paragraph -->
Several companies have demonstrated the viability of this approach through usage-based pricing models that charge only for successful resolutions, showing confidence in their agents' effectiveness.
> 多家公司已通过按使用量计费的定价模式证明了这一方法的可行性：仅对成功解决的问题收费，从而显示出对其智能体有效性的信心。

<!-- block:h089 type:heading -->
#### B. Coding agents
> B. 编程智能体

<!-- block:p090 type:paragraph -->
The software development space has shown remarkable potential for LLM features, with capabilities evolving from code completion to autonomous problem-solving. Agents are particularly effective because:
> 软件开发领域已展现出大语言模型 (LLM) 功能的显著潜力，能力正从代码补全演进到自主解决问题。智能体尤其有效，原因在于：

<!-- block:l091 type:list_item -->
- Code solutions are verifiable through automated tests;
> 代码解决方案可通过自动化测试加以验证；

<!-- block:l092 type:list_item -->
- Agents can iterate on solutions using test results as feedback;
> 智能体可以测试结果作为反馈，对解决方案进行迭代；

<!-- block:l093 type:list_item -->
- The problem space is well-defined and structured; and
> 问题空间定义明确且结构清晰；并且

<!-- block:l094 type:list_item -->
- Output quality can be measured objectively.
> 输出质量可以客观衡量。

<!-- block:p095 type:paragraph -->
In our own implementation, agents can now solve real GitHub issues in the SWE-bench Verified benchmark based on the pull request description alone. However, whereas automated testing helps verify functionality, human review remains crucial for ensuring solutions align with broader system requirements.
> 在我们自己的实现中，智能体现在仅凭拉取请求 (pull request) 描述，就能解决 SWE-bench Verified 基准测试中的真实 GitHub 问题。然而，尽管自动化测试有助于验证功能，人工审查对于确保解决方案符合更广泛的系统要求仍然至关重要。

<!-- block:h096 type:heading -->
### Appendix 2: Prompt engineering your tools
> 附录 2：为工具进行提示工程

<!-- block:p097 type:paragraph -->
No matter which agentic system you're building, tools will likely be an important part of your agent. Tools enable Claude to interact with external services and APIs by specifying their exact structure and definition in our API. When Claude responds, it will include a tool use block in the API response if it plans to invoke a tool. Tool definitions and specifications should be given just as much prompt engineering attention as your overall prompts. In this brief appendix, we describe how to prompt engineer your tools.
> 无论你正在构建哪种智能体系统 (agentic system)，工具都很可能是智能体的重要组成部分。工具使 Claude 能够通过在我们的 API 中指定其确切结构与定义，与外部服务和 API 交互。当 Claude 做出响应时，如果它计划调用某个工具，就会在 API 响应中包含一个工具使用块 (tool use block)。工具的定义与规范应当获得与整体提示同等程度的提示工程 (Prompt Engineering) 关注。在这份简短附录中，我们将说明如何对工具进行提示工程。

<!-- block:p098 type:paragraph -->
There are often several ways to specify the same action. For instance, you can specify a file edit by writing a diff, or by rewriting the entire file. For structured output, you can return code inside markdown or inside JSON. In software engineering, differences like these are cosmetic and can be converted losslessly from one to the other. However, some formats are much more difficult for an LLM to write than others. Writing a diff requires knowing how many lines are changing in the chunk header before the new code is written. Writing code inside JSON (compared to markdown) requires extra escaping of newlines and quotes.
> 指定同一操作往往有多种方式。例如，你可以通过编写差异 (diff) 来指定文件编辑，也可以通过重写整个文件来指定。对于结构化输出，你可以在 Markdown 中返回代码，也可以在 JSON 中返回。在软件工程中，这类差异只是表面形式，可以无损地相互转换。然而，对大语言模型 (LLM) 而言，某些格式比其他格式难写得多。编写 diff 需要在写出新代码之前，就知道代码块头部 (chunk header) 中有多少行发生了变化。与 Markdown 相比，在 JSON 中编写代码需要对换行符和引号进行额外转义。

<!-- block:p099 type:paragraph -->
Our suggestions for deciding on tool formats are the following:
> 我们关于如何决定工具格式的建议如下：

<!-- block:l100 type:list_item -->
- Give the model enough tokens to "think" before it writes itself into a corner.
> 给模型足够的 token，让它在把自己写进死胡同之前先「思考」。

<!-- block:l101 type:list_item -->
- Keep the format close to what the model has seen naturally occurring in text on the internet.
> 让格式尽量贴近模型在互联网文本中自然见过的形式。

<!-- block:l102 type:list_item -->
- Make sure there's no formatting "overhead" such as having to keep an accurate count of thousands of lines of code, or string-escaping any code it writes.
> 确保没有格式上的「额外开销」，例如必须精确统计数千行代码的行数，或对它写出的任何代码进行字符串转义。

<!-- block:p103 type:paragraph -->
One rule of thumb is to think about how much effort goes into human-computer interfaces (HCI), and plan to invest just as much effort in creating good agent-computer interfaces (ACI). Here are some thoughts on how to do so:
> 一条经验法则是：想想人们在人机界面 (HCI) 上投入了多少精力，并计划在打造优秀的智能体-计算机界面 (ACI) 上投入同样多的精力。以下是一些具体思路：

<!-- block:l104 type:list_item -->
- Put yourself in the model's shoes. Is it obvious how to use this tool, based on the description and parameters, or would you need to think carefully about it? If so, then it’s probably also true for the model. A good tool definition often includes example usage, edge cases, input format requirements, and clear boundaries from other tools.
> 换位思考，站在模型的角度。仅凭描述和参数，这个工具的用法是否一目了然，还是需要仔细琢磨？如果是后者，那么对模型来说很可能也是如此。一个好的工具定义通常包含用法示例、边界情况、输入格式要求，以及与其他工具之间清晰的边界。

<!-- block:l105 type:list_item -->
- How can you change parameter names or descriptions to make things more obvious? Think of this as writing a great docstring for a junior developer on your team. This is especially important when using many similar tools.
> 如何修改参数名称或描述，才能让事情更加一目了然？可以把这看作是在为团队里的初级开发者撰写一份出色的文档字符串 (docstring)。当使用许多相似工具时，这一点尤为重要。

<!-- block:l106 type:list_item -->
- Test how the model uses your tools: Run many example inputs in our workbench to see what mistakes the model makes, and iterate.
> 测试模型如何使用你的工具：在我们的工作台 (workbench) 中运行大量示例输入，观察模型会犯哪些错误，然后迭代改进。

<!-- block:l107 type:list_item -->
- Poka-yoke your tools. Change the arguments so that it is harder to make mistakes.
> 为你的工具做防错设计 (Poka-yoke)。调整参数，使犯错变得更难。

<!-- block:p108 type:paragraph -->
While building our agent for SWE-bench, we actually spent more time optimizing our tools than the overall prompt. For example, we found that the model would make mistakes with tools using relative filepaths after the agent had moved out of the root directory. To fix this, we changed the tool to always require absolute filepaths—and we found that the model used this method flawlessly.
> 在为我们的 SWE-bench 智能体进行构建时，我们实际上花在优化工具上的时间比花在整体提示词上的还要多。例如，我们发现，当智能体离开根目录之后，模型在使用相对文件路径的工具时会出错。为了解决这个问题，我们把工具改成始终要求绝对文件路径——结果发现模型能够完美地使用这种方法。

## 核心术语与高价值英文表达

- **agentic systems**（智能体系统）：Anthropic用来统称各类由LLM驱动、可调用工具完成任务的系统，再在其内部区分workflow与agent。 — *"we categorize all these variations as agentic systems"*
- **workflows**（工作流）：由预定义代码路径编排LLM与工具的系统，适合任务边界清晰、需要可预测和一致性的场景。 — *"LLMs and tools are orchestrated through predefined code paths"*
- **augmented LLM**（增强型大模型）：智能体系统的基础构件：在LLM上接入检索、工具和记忆，使其能主动生成查询、选择工具并决定保留什么信息。 — *"an LLM enhanced with augmentations such as retrieval, tools, and memory"*
- **prompt chaining**（提示链）：把任务拆成固定步骤序列，每一步处理上一步输出，并可在中间加入程序化门控检查，用延迟换准确率。 — *"decomposes a task into a sequence of steps"*
- **orchestrator-workers**（编排者-工作者）：中心LLM按具体输入动态拆解子任务、分派给工作者并综合结果；与并行化的关键差别是子任务并非预先写死。 — *"a central LLM dynamically breaks down tasks"*
- **evaluator-optimizer**（评估者-优化者）：一个LLM生成回答，另一个在循环中给出评估与反馈；适用于评价标准清晰、迭代打磨能带来可度量收益的任务。 — *"one LLM call generates a response while another provides evaluation and feedback"*
- **ground truth**（环境真值）：Agent每一步从环境获得的客观反馈，如工具调用结果或代码执行结果，用来判断进展而非只依赖模型自述。 — *"gain “ground truth” from the environment at each step"*
- **agent-computer interface (ACI)**（智能体-计算机接口）：通过清晰、经过充分测试的工具文档与工具集设计，让模型可靠地理解并调用计算机能力的接口层。 — *"Carefully craft your agent-computer interface (ACI)"*
