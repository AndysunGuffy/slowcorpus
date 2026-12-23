---
type: zhihu_draft
article_id: 20261223-ai-building-effective-ai-agents-7d24e5
edition_date: '2026-12-23'
track: ai
status: draft
source_note: '[[2026-12-23_AI_building-effective-ai-agents]]'
tags:
- zhihu-draft
- track/ai
---

# Anthropic工程手记：有效Agent不是更复杂，而是更可组合

### 备选标题
1. Anthropic工程手记：有效Agent不是更复杂，而是更可组合
2. 别急着上自主Agent：多数任务其实只需要Workflow
3. 什么时候该用Agent，什么时候单次LLM调用就够了？

---

## 导语：为什么今天必读这篇

很多人把Agent理解成“让模型自己跑完一切”。Anthropic和几十个团队合作后的结论相反：成功系统往往从最简单的提示和工具开始，只在能可度量地提升结果时才加多步编排。这篇把workflow与agent的边界、五种生产模式和三条落地原则一次讲清。

## 三条核心洞察 (TL;DR)

- 最成功的实现往往不用复杂框架，而是用简单、可组合的模式；许多应用优化单次LLM调用，加上检索与上下文示例就已足够。
- Workflow沿预定义代码路径编排，强调可预测与一致；Agent由模型动态决定流程和工具使用，适合步骤数无法预知的开放问题，但会牺牲延迟、成本并放大误差。
- 生产中常见提示链、路由、并行化、编排者-工作者、评估者-优化者五种模式；落地应保持设计简单、显式展示规划，并精心打磨工具文档这一Agent-计算机接口。

---

## 全文深度精读

说明：自 2024 年 12 月以来，本文所描述的工具生态已发生很大变化。关于我们当前的做法，请参阅我们如何构建 Claude Managed Agents 以及 Managed Agents 文档。过去一年里，我们与数十个团队共事，他们在各行各业构建大语言模型 (LLM) 智能体 (agent)。始终如一的是，最成功的实现并未使用复杂框架或专用库。相反，他们采用简单、可组合的模式来构建。

在本文中，我们分享与客户合作以及亲自构建智能体过程中的所学，并为开发者提供关于构建高效智能体的实用建议。

## 什么是智能体？

“智能体 (Agent)”可以有多种定义。一些客户将智能体定义为完全自主的系统，能够在较长时间内独立运行，并使用各种工具完成复杂任务。另一些人则用该术语描述更为规定性的实现，即遵循预定义的工作流 (workflow)。在 Anthropic，我们将所有这些变体都归类为智能体系统 (agentic systems)，但在工作流与智能体之间划出一条重要的架构区分：

> **原文金句：** "Agent" can be defined in several ways. Some customers define agents as fully autonomous systems that operate independently over extended periods, using various tools to accomplish complex tasks. Others use the term to describe more prescriptive implementations that follow predefined workflows. At Anthropic, we categorize all these variations as agentic systems, but draw an important architectural distinction between workflows and agents:

- 工作流是通过预定义代码路径来编排 LLM 与工具的系统。
- 另一方面，智能体是由 LLM 动态主导自身流程与工具使用、并掌控如何完成任务的系统。
下文将详细探讨这两类智能体系统。在附录 1（“实践中的智能体 (Agents in Practice)”）中，我们描述了客户在使用这类系统时发现特别有价值的两个领域。

## 何时使用智能体（以及何时不用）

在使用 LLM 构建应用时，我们建议尽可能寻找最简单的解决方案，只在必要时才增加复杂度。这可能意味着根本不构建智能体系统。智能体系统常常以延迟和成本换取更好的任务表现，你应当考虑这种权衡在何时是合理的。

> **原文金句：** When building applications with LLMs, we recommend finding the simplest solution possible, and only increasing complexity when needed. This might mean not building agentic systems at all. Agentic systems often trade latency and cost for better task performance, and you should consider when this tradeoff makes sense.

当更高的复杂度确有必要时，工作流能为定义明确的任务提供可预测性与一致性，而在需要大规模灵活性以及由模型驱动的决策时，智能体是更好的选择。不过，对许多应用而言，通过检索 (retrieval) 与上下文示例 (in-context examples) 来优化单次 LLM 调用通常就已足够。

## 何时以及如何使用框架

有许多框架可以让智能体系统更容易实现，包括：

- Claude Agent SDK；
- AWS 的 Strands Agents SDK；
- Rivet，一款拖拽式图形用户界面 (GUI) 的大语言模型 (LLM) 工作流构建器；以及
- Vellum，另一款用于构建和测试复杂工作流的图形用户界面工具。
这些框架通过简化调用大语言模型、定义与解析工具、以及将多次调用串联起来等标准底层任务，让上手变得容易。然而，它们往往会增加额外的抽象层，从而掩盖底层的提示词 (prompt) 与响应，使调试更加困难。它们也可能诱使你在更简单的方案就已足够时，反而增加复杂度。

我们建议开发者从直接使用大语言模型 API 入手：许多模式只需几行代码即可实现。如果你确实使用框架，请确保理解其底层代码。对“引擎盖下”实际发生了什么做出错误假设，是客户出错的常见来源。

请参阅我们的实战手册 (cookbook)，其中提供了一些示例实现。

## 构建模块、工作流与智能体

在本节中，我们将探讨我们在生产环境中见到的智能体系统 (agentic systems) 的常见模式。我们将从基础构建模块——增强型大语言模型 (augmented LLM)——开始，并逐步提升复杂度，从简单的组合式工作流一直到自主智能体。

### 构建模块：增强型大语言模型

智能体系统的基本构建模块，是经过检索 (retrieval)、工具 (tools) 与记忆 (memory) 等增强能力强化的大语言模型。我们当前的模型能够主动运用这些能力——自行生成搜索查询、选择合适的工具，并决定保留哪些信息。

![增强型大语言模型 (Augmented LLM)](https://slowcorpus.com/images/20261223-ai-building-effective-ai-agents-7d24e5/fig_001.png)
*图：增强型大语言模型 (Augmented LLM)*

我们建议在实现上聚焦两个方面：将这些能力针对你的具体用例进行定制，并确保它们为大语言模型提供易于使用、文档完善的接口。实现这些增强能力的方式有很多，其中一种是通过我们最近发布的模型上下文协议 (Model Context Protocol)，它允许开发者借助简单的客户端实现，接入不断壮大的第三方工具生态。

在本文余下部分，我们将假定每一次大语言模型调用都能使用这些增强能力。

### 工作流：提示链

提示链 (Prompt chaining) 将任务分解为一系列步骤，其中每一次大语言模型调用都处理上一次调用的输出。你可以在任意中间步骤加入程序化检查（见下图中的“门控 (gate)”），以确保流程仍在正轨上。

![提示链工作流 (Prompt Chaining)](https://slowcorpus.com/images/20261223-ai-building-effective-ai-agents-7d24e5/fig_002.png)
*图：提示链工作流 (Prompt Chaining)*

何时使用此工作流：当任务可以轻松、清晰地分解为固定子任务时，此工作流最为理想。其主要目标是以延迟换取更高的准确率，让每一次大语言模型调用都成为一项更简单的任务。

提示词链式调用 (Prompt Chaining) 适用的示例：

- 先生成营销文案，再将其翻译成另一种语言。
- 先撰写文档大纲，检查大纲是否满足特定标准，再依据大纲撰写文档。
### 工作流：路由 (Routing)

路由会对输入进行分类，并将其导向专门的后续任务。这种工作流有助于实现关注点分离，并构建更专门化的提示词。若没有这种工作流，针对某一类输入进行优化，可能会损害对其他输入的表现。

![路由工作流 (Routing)](https://slowcorpus.com/images/20261223-ai-building-effective-ai-agents-7d24e5/fig_003.png)
*图：路由工作流 (Routing)*

何时使用此工作流：当复杂任务中存在更适合分别处理的明确类别，且分类可由大语言模型 (LLM) 或更传统的分类模型/算法准确完成时，路由效果良好。

路由适用的示例：

- 将不同类型的客服查询（一般问题、退款请求、技术支持）导向不同的下游流程、提示词和工具。
- 将简单/常见问题路由到更小、更具成本效益的模型（如 Claude Haiku 4.5），将困难/不常见问题路由到能力更强的模型（如 Claude Sonnet 4.5），以优化整体表现。
### 工作流：并行化 (Parallelization)

大语言模型有时可以同时处理同一任务，并以编程方式聚合其输出。这种并行化工作流主要体现为两种变体：

- 分段 (Sectioning)：将任务拆分为可并行运行的独立子任务。
- 投票 (Voting)：多次运行同一任务以获得多样化的输出。
![并行化工作流 (Parallelization)](https://slowcorpus.com/images/20261223-ai-building-effective-ai-agents-7d24e5/fig_004.png)
*图：并行化工作流 (Parallelization)*

何时使用此工作流：当拆分后的子任务可以并行执行以提升速度，或需要多种视角或多次尝试以获得更高置信度的结果时，并行化十分有效。对于涉及多重考量的复杂任务，若由单独的 LLM 调用分别处理每一项考量，使注意力聚焦于每个具体方面，大语言模型通常表现更好。

并行化适用的示例：

- 分段 (Sectioning)：实施护栏 (Guardrails)，由一个模型实例处理用户查询，同时另一个实例筛查不当内容或请求。这通常比让同一次 LLM 调用同时承担护栏与核心回复效果更好。自动化评估 (Evals)，用于评估 LLM 表现：每次 LLM 调用针对给定提示 (Prompt) 评估模型表现的不同方面。
- 实施护栏 (Guardrails)：由一个模型实例处理用户查询，同时另一个实例筛查不当内容或请求。这通常比让同一次 LLM 调用同时承担护栏与核心回复效果更好。
- 自动化评估 (Evals)，用于评估 LLM 表现：每次 LLM 调用针对给定提示 (Prompt) 评估模型表现的不同方面。
- 投票 (Voting)：审查一段代码是否存在漏洞，由若干不同提示分别审查，并在发现问题时报出该代码。评估给定内容是否不当，由多个提示评估不同方面，或要求不同的投票阈值，以平衡假阳性与假阴性。
- 审查一段代码是否存在漏洞：由若干不同提示分别审查，并在发现问题时报出该代码。
- 评估给定内容是否不当：由多个提示评估不同方面，或要求不同的投票阈值，以平衡假阳性 (False Positives) 与假阴性 (False Negatives)。
### 工作流：编排者-工作者 (Orchestrator-Workers)

在编排者-工作者工作流中，一个中心 LLM 会动态拆解任务，将其委派给工作者 LLM，并综合它们的结果。

![编排器–工作者工作流 (Orchestrator-Workers)](https://slowcorpus.com/images/20261223-ai-building-effective-ai-agents-7d24e5/fig_005.png)
*图：编排器–工作者工作流 (Orchestrator-Workers)*

何时使用此工作流：该工作流非常适合那些无法预先预测所需子任务的复杂任务（例如在编程中，需要修改的文件数量以及每个文件中变更的性质，很可能取决于具体任务）。尽管它在拓扑结构上与并行化相似，但关键区别在于灵活性——子任务并非预先定义，而是由编排者根据具体输入来确定。

编排者-工作者适用的示例：

- 每次都要对多个文件做出复杂修改的编程产品。
- 需要从多个来源收集并分析信息、以寻找可能相关信息的搜索任务。
### 工作流：评估者-优化者 (Evaluator-Optimizer)

在评估器-优化器工作流 (evaluator-optimizer workflow) 中，一次大语言模型 (LLM) 调用生成回复，另一次则在循环中提供评估与反馈。

![评估器–优化器工作流 (Evaluator-Optimizer)](https://slowcorpus.com/images/20261223-ai-building-effective-ai-agents-7d24e5/fig_006.png)
*图：评估器–优化器工作流 (Evaluator-Optimizer)*

何时使用此工作流：当我们拥有清晰的评估标准，且迭代优化能带来可衡量的价值时，这一工作流尤为有效。判断其是否适用有两个标志：第一，当人类清晰表达反馈时，LLM 的回复能够被切实改进；第二，LLM 本身也能提供此类反馈。这类似于人类作者在打磨一篇精炼文稿时所经历的迭代写作过程。

评估器-优化器适用的示例：

- 文学翻译：其中存在译者 LLM 最初可能无法捕捉的细微差别，但评估者 LLM 可以提供有用的批评意见。
- 复杂搜索任务：需要多轮搜索与分析才能收集全面信息，由评估者决定是否有必要继续搜索。
### 智能体

![自主智能体 (Autonomous Agent)](https://slowcorpus.com/images/20261223-ai-building-effective-ai-agents-7d24e5/fig_007.png)
*图：自主智能体 (Autonomous Agent)*

随着 LLM 在关键能力上日趋成熟——理解复杂输入、进行推理与规划、可靠地使用工具，以及从错误中恢复——智能体 (Agents) 正进入生产环境。智能体的工作始于人类用户的指令，或与用户的交互式讨论。一旦任务明确，智能体便独立规划并执行，并可能在需要时回到人类处获取更多信息或判断。在执行过程中，智能体必须在每一步从环境中获取“地面真相 (ground truth)”（例如工具调用结果或代码执行结果），以评估自身进展。智能体随后可以在检查点或遇到阻碍时暂停，等待人类反馈。任务通常在完成后终止，但纳入停止条件（例如最大迭代次数）以保持控制也很常见。

> **原文金句：** Agents are emerging in production as LLMs mature in key capabilities—understanding complex inputs, engaging in reasoning and planning, using tools reliably, and recovering from errors. Agents begin their work with either a command from, or interactive discussion with, the human user. Once the task is clear, agents plan and operate independently, potentially returning to the human for further information or judgement. During execution, it's crucial for the agents to gain “ground truth” from the environment at each step (such as tool call results or code execution) to assess its progress. Agents can then pause for human feedback at checkpoints or when encountering blockers. The task often terminates upon completion, but it’s also common to include stopping conditions (such as a maximum number of iterations) to maintain control.

智能体可以处理复杂任务，但其实现往往并不复杂。它们通常只是在循环中基于环境反馈使用工具的 LLM。因此，清晰而审慎地设计工具集及其文档至关重要。我们在附录 2（“为你的工具做提示工程 (Prompt Engineering your Tools)”）中进一步阐述了工具开发的最佳实践。

何时使用智能体：智能体可用于开放式问题——难以或无法预测所需步骤数量，且无法硬编码固定路径的场景。LLM 可能会运行许多轮次，你必须对其决策具备一定程度的信任。智能体的自主性使其非常适合在可信环境中扩展任务规模。

智能体的自主性意味着更高的成本，以及错误可能层层叠加。我们建议在沙盒环境中进行充分测试，并配合适当的护栏 (guardrails)。

智能体适用的示例：

以下示例来自我们自己的实现：

- 一个用于解决 SWE-bench 任务的编程智能体，这些任务需要根据任务描述对多个文件进行编辑；
- 我们的“计算机使用 (computer use)”参考实现，其中 Claude 使用计算机来完成任务。
![编程智能体的高层流程](https://slowcorpus.com/images/20261223-ai-building-effective-ai-agents-7d24e5/fig_008.png)
*图：编程智能体的高层流程*

## 组合与定制这些模式

这些构建模块并非规定性的。它们是开发者可以塑造并组合、以适配不同用例的常见模式。与任何 LLM 功能一样，成功的关键在于衡量性能并迭代实现。重申一遍：只有当增加复杂度能被证明改善结果时，才应考虑这样做。

## 总结

在 LLM 领域，成功并不在于构建最复杂精密的系统，而在于构建符合你需求的正确系统。从简单的提示词 (prompts) 开始，通过全面评估加以优化，只有当更简单的方案力有不逮时，才加入多步骤智能体系统 (agentic systems)。

在实现智能体 (agents) 时，我们尽量遵循三条核心原则：

- 在智能体设计中保持简洁。
- 通过明确展示智能体的规划步骤，优先保证透明度。
- 通过详尽的工具文档与测试，精心打造智能体-计算机接口 (agent-computer interface, ACI)。
框架能帮你快速起步，但在走向生产环境时，不要犹豫减少抽象层，改用基础组件来构建。遵循这些原则，你就能打造不仅强大，而且可靠、可维护、并赢得用户信任的智能体。

## 附录 1：实践中的智能体

我们与客户的合作揭示了 AI 智能体两个特别有前景的应用，它们展示了上文所讨论模式的实用价值。这两个应用都说明：对于既需要对话又需要行动、具备清晰成功标准、能够形成反馈循环 (feedback loops)、并融入有意义的人类监督的任务，智能体如何带来最大价值。

### A. 客户支持

客户支持将人们熟悉的聊天机器人界面，与通过工具集成增强的能力结合起来。它天然适合更开放式的智能体，原因在于：

- 支持交互天然遵循对话流程，同时又需要访问外部信息并执行操作；
- 工具可以集成进来，以拉取客户数据、订单历史和知识库文章；
- 退款发放或工单更新等操作可以通过程序化方式处理；并且
- 成功与否可以通过用户定义的解决结果清晰衡量。
多家公司已通过按使用量计费的定价模式证明了这一方法的可行性：仅对成功解决的问题收费，从而显示出对其智能体有效性的信心。

### B. 编程智能体

软件开发领域已展现出大语言模型 (LLM) 功能的显著潜力，能力正从代码补全演进到自主解决问题。智能体尤其有效，原因在于：

- 代码解决方案可通过自动化测试加以验证；
- 智能体可以测试结果作为反馈，对解决方案进行迭代；
- 问题空间定义明确且结构清晰；并且
- 输出质量可以客观衡量。
在我们自己的实现中，智能体现在仅凭拉取请求 (pull request) 描述，就能解决 SWE-bench Verified 基准测试中的真实 GitHub 问题。然而，尽管自动化测试有助于验证功能，人工审查对于确保解决方案符合更广泛的系统要求仍然至关重要。

## 附录 2：为工具进行提示工程

无论你正在构建哪种智能体系统 (agentic system)，工具都很可能是智能体的重要组成部分。工具使 Claude 能够通过在我们的 API 中指定其确切结构与定义，与外部服务和 API 交互。当 Claude 做出响应时，如果它计划调用某个工具，就会在 API 响应中包含一个工具使用块 (tool use block)。工具的定义与规范应当获得与整体提示同等程度的提示工程 (Prompt Engineering) 关注。在这份简短附录中，我们将说明如何对工具进行提示工程。

指定同一操作往往有多种方式。例如，你可以通过编写差异 (diff) 来指定文件编辑，也可以通过重写整个文件来指定。对于结构化输出，你可以在 Markdown 中返回代码，也可以在 JSON 中返回。在软件工程中，这类差异只是表面形式，可以无损地相互转换。然而，对大语言模型 (LLM) 而言，某些格式比其他格式难写得多。编写 diff 需要在写出新代码之前，就知道代码块头部 (chunk header) 中有多少行发生了变化。与 Markdown 相比，在 JSON 中编写代码需要对换行符和引号进行额外转义。

我们关于如何决定工具格式的建议如下：

- 给模型足够的 token，让它在把自己写进死胡同之前先「思考」。
- 让格式尽量贴近模型在互联网文本中自然见过的形式。
- 确保没有格式上的「额外开销」，例如必须精确统计数千行代码的行数，或对它写出的任何代码进行字符串转义。
一条经验法则是：想想人们在人机界面 (HCI) 上投入了多少精力，并计划在打造优秀的智能体-计算机界面 (ACI) 上投入同样多的精力。以下是一些具体思路：

- 换位思考，站在模型的角度。仅凭描述和参数，这个工具的用法是否一目了然，还是需要仔细琢磨？如果是后者，那么对模型来说很可能也是如此。一个好的工具定义通常包含用法示例、边界情况、输入格式要求，以及与其他工具之间清晰的边界。
- 如何修改参数名称或描述，才能让事情更加一目了然？可以把这看作是在为团队里的初级开发者撰写一份出色的文档字符串 (docstring)。当使用许多相似工具时，这一点尤为重要。
- 测试模型如何使用你的工具：在我们的工作台 (workbench) 中运行大量示例输入，观察模型会犯哪些错误，然后迭代改进。
- 为你的工具做防错设计 (Poka-yoke)。调整参数，使犯错变得更难。
在为我们的 SWE-bench 智能体进行构建时，我们实际上花在优化工具上的时间比花在整体提示词上的还要多。例如，我们发现，当智能体离开根目录之后，模型在使用相对文件路径的工具时会出错。为了解决这个问题，我们把工具改成始终要求绝对文件路径——结果发现模型能够完美地使用这种方法。

---

## 核心术语与高价值英文表达速查

- **agentic systems（智能体系统）**：Anthropic用来统称各类由LLM驱动、可调用工具完成任务的系统，再在其内部区分workflow与agent。
- **workflows（工作流）**：由预定义代码路径编排LLM与工具的系统，适合任务边界清晰、需要可预测和一致性的场景。
- **augmented LLM（增强型大模型）**：智能体系统的基础构件：在LLM上接入检索、工具和记忆，使其能主动生成查询、选择工具并决定保留什么信息。
- **prompt chaining（提示链）**：把任务拆成固定步骤序列，每一步处理上一步输出，并可在中间加入程序化门控检查，用延迟换准确率。
- **orchestrator-workers（编排者-工作者）**：中心LLM按具体输入动态拆解子任务、分派给工作者并综合结果；与并行化的关键差别是子任务并非预先写死。
- **evaluator-optimizer（评估者-优化者）**：一个LLM生成回答，另一个在循环中给出评估与反馈；适用于评价标准清晰、迭代打磨能带来可度量收益的任务。
- **ground truth（环境真值）**：Agent每一步从环境获得的客观反馈，如工具调用结果或代码执行结果，用来判断进展而非只依赖模型自述。
- **agent-computer interface (ACI)（智能体-计算机接口）**：通过清晰、经过充分测试的工具文档与工具集设计，让模型可靠地理解并调用计算机能力的接口层。

---

## 原文出处与版权声明

- **原文标题**：Building effective AI agents
- **原作者**：Erik Schluntz & Barry Zhang (@AnthropicAI)
- **来源平台**：Anthropic Engineering (via X) ｜ **发布时间**：2024-12-19
- **原文直达链接**：https://www.anthropic.com/engineering/building-effective-agents
- **声明**：本文为个人学习与双语精读笔记编译整理，观点与版权归原作者所有，强烈推荐点击原文链接支持作者。
