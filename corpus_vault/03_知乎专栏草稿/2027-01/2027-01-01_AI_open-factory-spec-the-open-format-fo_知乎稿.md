---
type: zhihu_draft
article_id: 20270101-ai-open-factory-spec-the-open-forma-86c09c
edition_date: '2027-01-01'
track: ai
status: draft
source_note: '[[2027-01-01_AI_open-factory-spec-the-open-format-fo]]'
tags:
- zhihu-draft
- track/ai
---

# 【海外深度精读】开放工厂规范：用代码定义软件工厂的开放格式

### 备选标题
1. 【海外深度精读】开放工厂规范：用代码定义软件工厂的开放格式
2. 开放工厂规范：用代码定义软件工厂的开放格式：来自 Ben Holmes 的一手长文拆解
3. 为什么这篇关于「AI」的长文值得精读？——《开放工厂规范：用代码定义软件工厂的开放格式》全译与评注

---

## 导语：为什么今天必读这篇

今天精选一篇来自 X Article (via X)、作者 Ben Holmes 的深度长文《Open Factory Spec: The open format for defining software factories as code》。24 小时内书签最高的 AI 长文，约 2,000 词，1,204 书签对 622 赞。把软件工厂的阶段、工人、触发器、评分器与基准测试讲成可版本控制的配置，贴合智能体架构与评测实战。

## 三条核心洞察 (TL;DR)

- 把智能体流水线写成纳入版本控制的 Markdown 与 YAML，人和智能体都能通过 PR 修改、回滚和试验不同配置。
- 工厂由 factory.yaml、蓝图、工人、自动化、Webhook、运行器、技能、评分器和基准测试组成，各自承担编排、执行、治理与度量。
- 评分器用 LLM 评审对话质量，自我改进智能体据此提出配置修改；基准测试则回放历史任务，比较不同工厂配置的成本与正确性。

---

## 全文深度精读

Warp 的所有编码智能体（coding agents）都由这一个配置文件驱动：

![工厂文件浏览器中的 factory.yaml 截图，左侧列出 workers、automations、runners、skills、webhooks、scorers 和 benchmarks。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_001.png)
*图：工厂文件浏览器中的 factory.yaml 截图，左侧列出 workers、automations、runners、skills、webhooks、scorers 和 benchmarks。*

它有点像……面向智能体的 Terraform。

起初，它只是用来保存云端运行器（cloud runners）的一些配置，比如 Docker 容器信息和要克隆的代码仓库。从那以后，我们的智能体所做的几乎所有事情都以代码形式配置：

- 在云端启动编码智能体的自动化与触发器
- 智能体应遵循的全部工作阶段，从调研、撰写规格说明到代码审查和 QA
- 衡量智能体表现的评测套件（eval suites），以及把发现的问题转化为修复的自我改进智能体
无论是为了让智能体能够读取和操作这些配置，还是为了版本控制，这都是一种非常强大的模式。现在，我们通过 Warp Factories 和开放工厂规范（Open Factory Spec），让任何团队都能自行部署和运行这套配置。

## 为什么要把软件工厂写进代码？

人和智能体都应该能够修改智能体流水线（agent pipeline）的任何部分：工作阶段、自动化、多智能体的模型选择、安全访问权限等等。

理想情况下，这条流水线以配置文件的形式纳入版本控制，并通过拉取请求（pull requests）来提出和审查变更。这样你就有了可用于回滚的版本历史，也为智能体随着项目需求的演进而调整自身配置提供了着力点。

此外，把智能体配置为代码，还能让你试验新的配置并比较它们的效果。我们曾试验过工厂工作流（我们称之为工厂蓝图，Factory Blueprints）的新版本：比较不同的代码审查方法，加入一个调研子智能体（research subagent），以及实现一个能在合并自己的工作之前评估风险的自动合并智能体。

你还应该能够在部署之前用评测（evals）检验这些想法。借助工厂基准测试（Factory Benchmarks），你可以构建评测套件，回放由工厂智能体编写的拉取请求和对话，并比较不同的工厂配置，看它们如何影响表现。例如，我们团队正是这样找到了智能体代码审查的合适配置；根据我们观察到的成本与质量权衡，我们把这项审查设为了可选。

## 什么是开放工厂规范？

开放工厂规范是一种用结构化的 Markdown 和 YAML 文件来定义软件工厂的格式。它是 Warp Factories 使用的核心格式，并以 MIT 许可证开源，供其他工具采用。

从技术层面看，这一格式定义了一个由智能体、工作流、触发器、执行环境、治理控制（governance controls）和评估循环协同组成的系统。下面是其文件结构的概览：

![概览表：factory.yaml——根设置与工作流；workers/——角色与指令；stages/——工作流提示词；automations/ + webhooks/——触发器与事件源；runners/ + skills/——环境与操作手册；scorers/ + benchmarks/——实时评分与比较。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_002.png)
*图：概览表：factory.yaml——根设置与工作流；workers/——角色与指令；stages/——工作流提示词；automations/ + webhooks/——触发器与事件源；runners/ + skills/——环境与操作手册；scorers/ + benchmarks/——实时评分与比较。*

下面我们逐一介绍工厂配置的各个组成部分。你可以对照我们的交互式工厂演示一起看。

## 工厂定义（factory.yaml）

配置参考

![factory.yaml 示例：定义了 schemaVersion、name、codeForges、repositories、workerDefaults，以及包含 triage 和 implement 阶段的蓝图。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_003.png)
*图：factory.yaml 示例：定义了 schemaVersion、name、codeForges、repositories、workerDefaults，以及包含 triage 和 implement 阶段的蓝图。*

factory.yaml 定义了一个软件工厂的根配置。其中包括：

- 工厂详情：名称、描述，以及通过 Slack 或 Linear 等集成 @ 提及某个工厂时使用的别名。
- 代码仓库：工厂中每个智能体都能访问的 GitHub 仓库。
- 密钥、MCP 服务器和云服务商：可以绑定到智能体的凭据和工具。
- 集成：与 Slack、Microsoft Teams、Linear 或 Jira 等消息工具和任务看板的开箱即用连接。
我们用这些文件定义了公司所有的智能体，并按产品领域为不同团队建立了各自独立的工厂：

- 工程工厂，负责管理 Warp Factories 自身背后的全栈代码库
- 营销工厂，负责管理我们的营销网站和教育资源
- 数据科学工厂，负责管理我们的分析流水线
- 开发者体验（DevEx）工厂，负责管理 DevEx 团队的任务看板和社区互动自动化
## 工厂蓝图

配置参考

在每个 factory.yaml 中，你还会找到工厂蓝图。它定义了智能体接手新任务时应遵循的工作阶段。

蓝图由三个核心概念构成：

- 阶段（Stages）：智能体在工厂某个工位上执行的工作，例如分诊、撰写规格说明、实现或代码审查。
- 流转（Transitions）：根据智能体发现或产出的内容，决定从一个阶段进入下一阶段的自然语言规则。
- 关卡（Gates）：工作暂停、等待人工提供输入或批准后才能继续的检查点。
智能体可以运用自己的判断从一个阶段推进到下一个阶段，就像建筑工人按照建筑蓝图上列出的说明施工一样。

与一组松散的技能和提示词相比，蓝图让你（以及你的智能体）能够以清晰、可视化的方式理解工作是如何完成的。我们在 Warp Factories 中内置了一个界面，把蓝图转化为状态图，以便观察工作在工厂中的流转，并查看每个阶段的提示词和关卡。

![Warp Factories 中 Acme Engineering 的蓝图视图，以流程图展示 New task、Delivery、Triage、Plan、Implement、Review、Recap 和 End 等阶段。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_004.png)
*图：Warp Factories 中 Acme Engineering 的蓝图视图，以流程图展示 New task、Delivery、Triage、Plan、Implement、Review、Recap 和 End 等阶段。*

你可以在我们的工厂演示浏览器中点开一个示例蓝图四处看看，并在我们的文档中进一步了解工厂蓝图的格式。

## 工人（workers/）

配置参考

![workers/implement/worker.md：description 为“Implements scoped changes.”，workerRole 为 implement，runner 为 linux-standard；随后是遵循贡献指南、在发起拉取请求前运行针对性测试的指令。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_005.png)
*图：workers/implement/worker.md：description 为“Implements scoped changes.”，workerRole 为 implement，runner 为 linux-standard；随后是遵循贡献指南、在发起拉取请求前运行针对性测试的指令。*

工人定义了在软件工厂中执行工作的智能体。每个工厂都以一个负责分派和协调任务的工头（Foreman）工人开始，此外还可以配备负责调研、合并就绪检查或 QA 测试等任务的可选专职工人。

每个工人都在自己的沙箱中运行，拥有自己的上下文窗口（context window）和 AI 模型选择，并在工作过程中通过消息传递系统与工头协调。

蓝图可以根据你偏好的委派策略，把不同阶段分配给不同的工人。在我们的默认配置中，我们使用：

- 一个工头，负责接收任务并与开发者交流
- 一个（名字起得很有创意的）任务工人（task-worker），负责完成大部分实现工作，从分诊、撰写规格说明到具体实现。
- 一个专职调研员，使用轻量级模型调查任务范围，以节省成本。
- 一个自动合并工人，在独立的上下文窗口中评估 PR 的风险，并决定该变更在合并前是否需要人工批准。
我们是通过评测不同配置，看清在哪些情况下委派更划算、哪些情况下让单个智能体完成任务更好，才确定了这些工人。关于使用工厂基准测试进行评测，后文会详细介绍。

## 自动化（automations/）

配置参考

![automations/sentry-fatal-errors/automation.md：一个筛选致命 Sentry 问题的 Webhook 触发器，并附有读取事件载荷、找出出错代码路径、若找到修复则发起拉取请求的指令。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_006.png)
*图：automations/sentry-fatal-errors/automation.md：一个筛选致命 Sentry 问题的 Webhook 触发器，并附有读取事件载荷、找出出错代码路径、若找到修复则发起拉取请求的指令。*

自动化定义了把智能体与外部世界连接起来的触发器。每个自动化都有自己的目录，触发器定义在 automation.md 中，并根据触发器类型附带相应的元数据：

- GitHub：设置该自动化适用于哪些代码仓库的元数据。
- 定时：定义一个 cron 调度字符串，指定智能体应在何时运行。
- Webhook：设置经过验证的 Webhook 来源，以及载荷过滤器，确保只有你关心的事件才能启动一次运行。
触发器触发时，自动化会把载荷和一段可选的指令提示词交给工头。在这个例子中，一条 Sentry 致命崩溃警报启动了一个用于调查该问题的自动化。这会为工头智能体启动一个新的沙箱，让它开始调查问题，按照工厂蓝图委派工作，并在找到修复方案时发起拉取请求。

## Webhook（webhooks/）

配置参考

![webhooks/sentry-fatal.yaml：authMode 为 signature，signatureScheme 为 sentry，secretName 为 SENTRY_WEBHOOK_SECRET，deliveryIdHeader 为 Sentry-Hook-Resource，enabled 为 true。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_007.png)
*图：webhooks/sentry-fatal.yaml：authMode 为 signature，signatureScheme 为 sentry，secretName 为 SENTRY_WEBHOOK_SECRET，deliveryIdHeader 为 Sentry-Hook-Resource，enabled 为 true。*

Webhook 用于注册第三方事件源，你可以把它连接到自动化触发器。这个示例注册了一个 Sentry Webhook，用托管密钥校验每一个传入请求；它可以绑定到某个自动化，让工厂智能体调查这些问题。

## 运行器（runners/）

配置参考

![runners/linux-standard.yaml：instanceShape 为 vcpus 4、memoryGb 8；platform 为 os linux、arch x86_64；linux 下 dockerImage 为 node:22-bookworm。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_008.png)
*图：runners/linux-standard.yaml：instanceShape 为 vcpus 4、memoryGb 8；platform 为 os linux、arch x86_64；linux 下 dockerImage 为 node:22-bookworm。*

运行器配置：操作系统、虚拟机规格和 Docker 镜像

运行器定义了沙箱所在的位置：操作系统、虚拟机规格，以及决定环境中安装哪些内容的 Docker 镜像。

在 Warp Factories 中，每个工人智能体都在自己的云环境（Docker、k8s 或直接运行）中运行，因此智能体之间相互隔离，密钥和 MCP 服务器的访问权限也彼此分开。

你可以让所有智能体都运行在默认的 Linux 环境中，也可以为每个智能体配置各自的运行器以处理专门任务。例如，我们的移动应用开发团队把工作分开：工头智能体运行在 Linux 上，负责一般性交流和调查；任务工人则运行在一台 macOS 机器上，负责实现和测试。

## 技能（skills/）

配置参考

![skills/crash-investigation/SKILL.md：name 为 crash-investigation，description 为“Investigate crash alerts.”；随后是三个步骤：确定服务和出错的栈帧，检查涉及该栈帧的提交，报告可能的原因和下一步。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_009.png)
*图：skills/crash-investigation/SKILL.md：name 为 crash-investigation，description 为“Investigate crash alerts.”；随后是三个步骤：确定服务和出错的栈帧，检查涉及该栈帧的提交，报告可能的原因和下一步。*

技能的用法和你预想的一样，遵循其他智能体运行框架（agent harnesses）通用的技能约定。这些技能可以放在工厂配置本身之中，也可以放在你于 factory.yaml 中指定的代码仓库里，供智能体发现。你还可以把 skills/ 目录嵌套在 workers/ 配置中，从而把技能限定给特定的工人。

## 评分器（scorers/）

配置参考

![scorers/code-quality/scorer.md：name 为“Implementation code quality”，stages 为 [implement]，labels 为 pass（score 1）和 revise（score 0），passingScore 为 1，samplingRate 为 50，并附有指令“Check that the diff is focused and tested.”](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_010.png)
*图：scorers/code-quality/scorer.md：name 为“Implementation code quality”，stages 为 [implement]，labels 为 pass（score 1）和 revise（score 0），passingScore 为 1，samplingRate 为 50，并附有指令“Check that the diff is focused and tested.”*

工厂配置完成后，就该进入第二部分：度量与改进。

以下是团队在搭建软件工厂后常向我们提出的一些问题：

- 工厂产出的代码质量高吗？
- 智能体工作的效率如何？这对成本有什么影响？
- 还有，为什么智能体会写这么多不必要的测试？
你可以让工程师审查每一段对话来评估这些问题，但当智能体每周开始完成数百甚至数千个任务时，这并不总是可行的。

理想情况下，智能体应该审查自己的对话，诊断问题，并对工厂配置提出改进建议。这正是评分器（scorers）的用途。

评分器是一种评测智能体，它使用你定义的评判标准来给智能体对话的质量打分。一段对话结束后，评分器会同时审查对话记录和代码产出，并给出分数。关于这种方法的更多内容，见《Using LLM-as-a-judge scoring to measure your software factory》。

> **原文金句：** A scorer is an eval agent that uses judging criteria you define to grade the quality of agent conversations. When a conversation finishes, a scorer will review both the transcript and the code output to assign a score. More on this approach in Using LLM-as-a-judge scoring to measure your software factory.

在评分器定义文件中：

- Labels 设定可能的判定结果，每个结果对应一个 0 到 1 之间的分数。
- passingScore 设定通过与不通过之间的分数线。
- samplingRate 设定接受评分的对话比例。“100”表示所有对话都会被评分，数值更低时则采用随机抽样。
每个评分器评估智能体质量的不同方面。以下是你可能会定义的一些评分器示例：

- 代码质量评分器：对照团队的技能和偏好审查代码产出，看智能体是否遵循最佳实践。这可以包括测试质量、抽象的使用，或是否遵循设计系统。
- 效率评分器：扫描一段对话中的工具调用，衡量智能体达成目标的效率。例如，智能体是在原地打转或反复怀疑自己的产出，还是直接解决问题。它可能发现智能体把工具调用浪费在了解环境上（这时一个技能会有帮助），或者浪费在安装开始工作前缺失的依赖上（这时更新运行器配置能为智能体节省一些时间）。
### 自我改进

评分器还有一个值得注意的标志：自我改进（self improvement）。启用后，一个独立的智能体会按照你选择的周期运行，比如每 24 小时一次，审查这些已评分的运行，寻找改进机会。它会收集该时间窗口内评分未通过的运行，找出问题所在，并对你的技能和智能体配置提出修改建议，尝试防止这些失败再次发生。

这个智能体可以审查完整的工厂配置，提出节省 token、提高代码质量或降低延迟的修改，并以拉取请求的形式提交给团队审查。

## 基准测试（benchmarks/）

配置参考

![benchmarks/markdown-app-bench/tasks/add-toml-code-fence-support.yaml：包含 title、prompt、successCriteria，以及固定的 startingRepoRef；该任务是为 Markdown 编辑器的代码块语言选择器添加 TOML 支持。](https://slowcorpus.com/images/20270101-ai-open-factory-spec-the-open-forma-86c09c/fig_011.png)
*图：benchmarks/markdown-app-bench/tasks/add-toml-code-fence-support.yaml：包含 title、prompt、successCriteria，以及固定的 startingRepoRef；该任务是为 Markdown 编辑器的代码块语言选择器添加 TOML 支持。*

基准测试通过针对不同的工厂配置回放过去的工厂任务，帮助你为软件工厂构建评测套件。

可以把基准测试看作针对工厂配置的科学实验：只改变一个变量，其他一切保持不变。你可以用它比较不同的模型选择在成本和正确性上的表现，或者比较不同的工厂蓝图，看新增的阶段如何影响产出质量。在我们关于构建软件工厂的交互式课程中，这两种情况都有涉及。

基准测试由一个 suite.yaml 和一组根据以往智能体运行生成的 tasks/ 定义。每个任务包括：

- 一个固定的代码仓库提交，智能体开始任务前会在其环境中检出该提交。
- 一段经过改写的提示词，包含任务的细节，使工人能够一次性完成任务。未来，我们会在 Warp Factories 中加入对模拟回复（mock responses）的支持，以模拟多轮对话。
- 供 LLM 评审（LLM-as-a-judge）为每次运行的结果打分的成功标准。其中包括代码变更，以及期望智能体运行的一组检查。
你可以自己编写这些任务；如果你使用的是 Warp Factories，我们会根据以往的工厂对话为你生成这些任务。

## 想把软件工厂配置为代码吗？

如果你想把自己的智能体配置为代码，Warp Factories 是最简单的起点。我们会为你准备我们针对编码任务推荐的默认配置，以及用于查看蓝图、审查评测结果和与智能体对话的交互式仪表盘。如果你想把这一格式适配到自己的工具链中，可以让你的智能体去阅读开放工厂规范，然后开始构建。

在这里开始使用 Warp Factories

---

## 核心术语与高价值英文表达速查

- **software factory（软件工厂）**：由多个智能体、工作流、触发器和评测环节组成、持续完成软件研发任务的系统。
- **Open Factory Spec（开放工厂规范）**：用结构化 Markdown 和 YAML 定义软件工厂的开放文件格式，以 MIT 许可证开源。
- **Factory Blueprint（工厂蓝图）**：定义智能体处理新任务时应遵循的工作阶段、阶段间流转规则和人工审批关卡。
- **worker（工人）**：在软件工厂中执行工作的智能体，例如负责分派的工头和负责实现的任务工人。
- **scorer（评分器）**：按预设评判标准给智能体对话和代码产出打分的评测智能体。
- **benchmark（基准测试）**：回放过去的工厂任务，在其他条件不变时比较不同工厂配置的评测套件。

---

## 原文出处与版权声明

- **原文标题**：Open Factory Spec: The open format for defining software factories as code
- **原作者**：Ben Holmes (@BHolmesDev)
- **来源平台**：X Article (via X) ｜ **发布时间**：2026-12-31
- **原文直达链接**：https://x.com/BHolmesDev/status/2138680056377401591
- **声明**：本文为个人学习与双语精读笔记编译整理，观点与版权归原作者所有，强烈推荐点击原文链接支持作者。
