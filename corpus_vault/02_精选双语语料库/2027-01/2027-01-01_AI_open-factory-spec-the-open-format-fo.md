---
type: bilingual_article
article_id: 20270101-ai-open-factory-spec-the-open-forma-86c09c
edition_date: '2027-01-01'
track: ai
title: 开放工厂规范：用代码定义软件工厂的开放格式
title_orig: 'Open Factory Spec: The open format for defining software factories as
  code'
source_platform: X Article (via X)
author: Ben Holmes
author_handle: '@BHolmesDev'
original_url: https://x.com/BHolmesDev/status/2138680056377401591
canonical_url: https://x.com/BHolmesDev/status/2138680056377401591
published_at: '2026-12-31'
source_lang: en
word_count: 2048
reading_minutes: 9
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 开放工厂规范：用代码定义软件工厂的开放格式
#### Open Factory Spec: The open format for defining software factories as code

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：X Article (via X) ｜ **作者**：Ben Holmes (@BHolmesDev)
> - **发布时间**：2026-12-31 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~2048 词（约 9 分钟）
> - **原文链接**：[阅读原文](https://x.com/BHolmesDev/status/2138680056377401591)
> - **联动产物**：📝 知乎专栏稿：[[2027-01-01_AI_open-factory-spec-the-open-format-fo_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20270101-ai-open-factory-spec-the-open-forma-86c09c-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20270101-ai-open-factory-spec-the-open-forma-86c09c-a4.pdf]]

## 今日入选理由

24 小时内书签最高的 AI 长文，约 2,000 词，1,204 书签对 622 赞。把软件工厂的阶段、工人、触发器、评分器与基准测试讲成可版本控制的配置，贴合智能体架构与评测实战。

## 核心洞察 (TL;DR)

- 把智能体流水线写成纳入版本控制的 Markdown 与 YAML，人和智能体都能通过 PR 修改、回滚和试验不同配置。
- 工厂由 factory.yaml、蓝图、工人、自动化、Webhook、运行器、技能、评分器和基准测试组成，各自承担编排、执行、治理与度量。
- 评分器用 LLM 评审对话质量，自我改进智能体据此提出配置修改；基准测试则回放历史任务，比较不同工厂配置的成本与正确性。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20270101-ai-open-factory-spec-the-open-forma-86c09c` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
All the coding agents at Warp run out of this one configuration file:
> Warp 的所有编码智能体（coding agents）都由这一个配置文件驱动：

<!-- block:i002 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_001.png]]
*Screenshot of factory.yaml in the factory file browser, listing workers, automations, runners, skills, webhooks, scorers, and benchmarks.*
> 工厂文件浏览器中的 factory.yaml 截图，左侧列出 workers、automations、runners、skills、webhooks、scorers 和 benchmarks。

<!-- block:p003 type:paragraph -->
It’s kind of like… Terraform for agents.
> 它有点像……面向智能体的 Terraform。

<!-- block:p004 type:paragraph -->
It started as a place to save some configuration for cloud runners, like Docker container information and repositories to clone. Since then, just about everything our agents do is configured as code:
> 起初，它只是用来保存云端运行器（cloud runners）的一些配置，比如 Docker 容器信息和要克隆的代码仓库。从那以后，我们的智能体所做的几乎所有事情都以代码形式配置：

<!-- block:l005 type:list_item -->
- Automations and triggers that kick off coding agents in the cloud
> 在云端启动编码智能体的自动化与触发器

<!-- block:l006 type:list_item -->
- All stages of work our agents should follow, from research and spec writing to code review and QA
> 智能体应遵循的全部工作阶段，从调研、撰写规格说明到代码审查和 QA

<!-- block:l007 type:list_item -->
- Eval suites that measure agent performance, and self-improvement agents that turn findings into fixes
> 衡量智能体表现的评测套件（eval suites），以及把发现的问题转化为修复的自我改进智能体

<!-- block:p008 type:paragraph -->
For agent accessibility and version control, it’s a really powerful pattern. And now we’re making this setup available for any team to deploy and run themselves with Warp Factories and the Open Factory Spec.
> 无论是为了让智能体能够读取和操作这些配置，还是为了版本控制，这都是一种非常强大的模式。现在，我们通过 Warp Factories 和开放工厂规范（Open Factory Spec），让任何团队都能自行部署和运行这套配置。

<!-- block:h009 type:heading -->
### Why put your software factory in code?
> 为什么要把软件工厂写进代码？

<!-- block:p010 type:paragraph -->
Both humans and agents should be able to modify any part of the agent pipeline: stages of work, automations, multi-agent model selections, security access, etc.
> 人和智能体都应该能够修改智能体流水线（agent pipeline）的任何部分：工作阶段、自动化、多智能体的模型选择、安全访问权限等等。

<!-- block:p011 type:paragraph -->
Ideally, that pipeline is checked into version control as configuration files, using pull requests to propose and review changes. This gives you a version history for rollbacks, and footholds for agents to tweak their own setup as your project’s needs evolve.
> 理想情况下，这条流水线以配置文件的形式纳入版本控制，并通过拉取请求（pull requests）来提出和审查变更。这样你就有了可用于回滚的版本历史，也为智能体随着项目需求的演进而调整自身配置提供了着力点。

<!-- block:p012 type:paragraph -->
What’s more, configuring agents as code lets you experiment with new setups to see how they compare. We’ve trialed new versions of our factory workflow (which we call Factory Blueprints) by comparing different code review methods, adding a research subagent, and implementing an auto-merge agent that can assess risk before merging its own work.
> 此外，把智能体配置为代码，还能让你试验新的配置并比较它们的效果。我们曾试验过工厂工作流（我们称之为工厂蓝图，Factory Blueprints）的新版本：比较不同的代码审查方法，加入一个调研子智能体（research subagent），以及实现一个能在合并自己的工作之前评估风险的自动合并智能体。

<!-- block:p013 type:paragraph -->
You should also be able to test these ideas before deploying them using evals. Using Factory Benchmarks, you can build eval suites that replay pull requests and conversations written by factory agents, and compare different factory configurations to see how they affect performance. This is how our team found the right setup for agentic code review, for instance, which we’ve made optional based on the cost and quality tradeoffs we saw.
> 你还应该能够在部署之前用评测（evals）检验这些想法。借助工厂基准测试（Factory Benchmarks），你可以构建评测套件，回放由工厂智能体编写的拉取请求和对话，并比较不同的工厂配置，看它们如何影响表现。例如，我们团队正是这样找到了智能体代码审查的合适配置；根据我们观察到的成本与质量权衡，我们把这项审查设为了可选。

<!-- block:h014 type:heading -->
### What is the Open Factory Spec?
> 什么是开放工厂规范？

<!-- block:p015 type:paragraph -->
The Open Factory Spec is a format for defining a software factory as structured Markdown and YAML files. It’s the core format used by Warp Factories, and it’s open source under the MIT License for other tools to adopt.
> 开放工厂规范是一种用结构化的 Markdown 和 YAML 文件来定义软件工厂的格式。它是 Warp Factories 使用的核心格式，并以 MIT 许可证开源，供其他工具采用。

<!-- block:p016 type:paragraph -->
At a technical level, the format defines a coordinated system of agents, workflows, triggers, execution environments, governance controls, and evaluation loops. Here is the file structure at a high level:
> 从技术层面看，这一格式定义了一个由智能体、工作流、触发器、执行环境、治理控制（governance controls）和评估循环协同组成的系统。下面是其文件结构的概览：

<!-- block:i017 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_002.png]]
*Overview table: factory.yaml — root settings and workflow; workers/ — roles and instructions; stages/ — workflow prompts; automations/ + webhooks/ — triggers and event sources; runners/ + skills/ — environments and playbooks; scorers/ + benchmarks/ — live scoring and comparisons.*
> 概览表：factory.yaml——根设置与工作流；workers/——角色与指令；stages/——工作流提示词；automations/ + webhooks/——触发器与事件源；runners/ + skills/——环境与操作手册；scorers/ + benchmarks/——实时评分与比较。

<!-- block:p018 type:paragraph -->
Let’s walk through the components of the factory configuration. You can follow along with our interactive factory demo.
> 下面我们逐一介绍工厂配置的各个组成部分。你可以对照我们的交互式工厂演示一起看。

<!-- block:h019 type:heading -->
### The factory definition (factory.yaml)
> 工厂定义（factory.yaml）

<!-- block:p020 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:i021 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_003.png]]
*Example factory.yaml defining schemaVersion, name, codeForges, repositories, workerDefaults, and a blueprint with triage and implement stages.*
> factory.yaml 示例：定义了 schemaVersion、name、codeForges、repositories、workerDefaults，以及包含 triage 和 implement 阶段的蓝图。

<!-- block:p022 type:paragraph -->
The factory.yaml defines the root of a software factory. This includes:
> factory.yaml 定义了一个软件工厂的根配置。其中包括：

<!-- block:l023 type:list_item -->
- Factory details: its name, description, and an alias you use to @-mention a factory using integrations like Slack or Linear.
> 工厂详情：名称、描述，以及通过 Slack 或 Linear 等集成 @ 提及某个工厂时使用的别名。

<!-- block:l024 type:list_item -->
- Repositories: the GitHub repos every agent in the factory can access.
> 代码仓库：工厂中每个智能体都能访问的 GitHub 仓库。

<!-- block:l025 type:list_item -->
- Secrets, MCP servers, and cloud providers: credentials and tools that can be bound to agents.
> 密钥、MCP 服务器和云服务商：可以绑定到智能体的凭据和工具。

<!-- block:l026 type:list_item -->
- Integrations: turnkey connections to messaging tools and task boards such as Slack, Microsoft Teams, Linear, or Jira.
> 集成：与 Slack、Microsoft Teams、Linear 或 Jira 等消息工具和任务看板的开箱即用连接。

<!-- block:p027 type:paragraph -->
We’ve defined all of our company’s agents using these files, creating separate factories across teams based on product surface:
> 我们用这些文件定义了公司所有的智能体，并按产品领域为不同团队建立了各自独立的工厂：

<!-- block:l028 type:list_item -->
- Engineering Factory to manage the full stack codebase behind Warp Factories itself
> 工程工厂，负责管理 Warp Factories 自身背后的全栈代码库

<!-- block:l029 type:list_item -->
- Marketing Factory to manage our marketing sites and educational resources
> 营销工厂，负责管理我们的营销网站和教育资源

<!-- block:l030 type:list_item -->
- Data Science Factory to manage our analytics pipelines
> 数据科学工厂，负责管理我们的分析流水线

<!-- block:l031 type:list_item -->
- DevEx Factory to manage the task board and community engagement automations for the DevEx team
> 开发者体验（DevEx）工厂，负责管理 DevEx 团队的任务看板和社区互动自动化

<!-- block:h032 type:heading -->
### The factory blueprint
> 工厂蓝图

<!-- block:p033 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:p034 type:paragraph -->
Within each factory.yaml, you’ll also find the Factory Blueprint. This defines the stages of work your agents should follow when taking on new tasks.
> 在每个 factory.yaml 中，你还会找到工厂蓝图。它定义了智能体接手新任务时应遵循的工作阶段。

<!-- block:p035 type:paragraph -->
A blueprint is built from three core concepts:
> 蓝图由三个核心概念构成：

<!-- block:l036 type:list_item -->
- Stages: The work an agent performs at a station in the factory, such as triage, spec writing, implementation, or code review.
> 阶段（Stages）：智能体在工厂某个工位上执行的工作，例如分诊、撰写规格说明、实现或代码审查。

<!-- block:l037 type:list_item -->
- Transitions: The natural-language rules for moving from one stage to the next based on what the agent found or produced.
> 流转（Transitions）：根据智能体发现或产出的内容，决定从一个阶段进入下一阶段的自然语言规则。

<!-- block:l038 type:list_item -->
- Gates: Checkpoints where work pauses for input or approval from a human before continuing.
> 关卡（Gates）：工作暂停、等待人工提供输入或批准后才能继续的检查点。

<!-- block:p039 type:paragraph -->
Agents are free to navigate from one stage to the next using their own judgment, like a construction worker following the instructions laid out in an architectural blueprint.
> 智能体可以运用自己的判断从一个阶段推进到下一个阶段，就像建筑工人按照建筑蓝图上列出的说明施工一样。

<!-- block:p040 type:paragraph -->
Compared to a loose set of skills and prompts, blueprints let you (and your agents) understand how work gets done in a clear and visual way. We’ve built a UI into Warp Factories to turn blueprints into state diagrams to watch work flow through the factory and inspect the prompts and gates at each stage.
> 与一组松散的技能和提示词相比，蓝图让你（以及你的智能体）能够以清晰、可视化的方式理解工作是如何完成的。我们在 Warp Factories 中内置了一个界面，把蓝图转化为状态图，以便观察工作在工厂中的流转，并查看每个阶段的提示词和关卡。

<!-- block:i041 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_004.png]]
*Warp Factories blueprint view for Acme Engineering, showing stages such as New task, Delivery, Triage, Plan, Implement, Review, Recap, and End as a flow diagram.*
> Warp Factories 中 Acme Engineering 的蓝图视图，以流程图展示 New task、Delivery、Triage、Plan、Implement、Review、Recap 和 End 等阶段。

<!-- block:p042 type:paragraph -->
You can click around an example blueprint on our factory demo explorer, and learn more about the Factory Blueprints format in our docs.
> 你可以在我们的工厂演示浏览器中点开一个示例蓝图四处看看，并在我们的文档中进一步了解工厂蓝图的格式。

<!-- block:h043 type:heading -->
### Workers (workers/)
> 工人（workers/）

<!-- block:p044 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:i045 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_005.png]]
*workers/implement/worker.md: description “Implements scoped changes.”, workerRole implement, runner linux-standard, followed by instructions to follow the contribution guide and run focused tests before opening a pull request.*
> workers/implement/worker.md：description 为“Implements scoped changes.”，workerRole 为 implement，runner 为 linux-standard；随后是遵循贡献指南、在发起拉取请求前运行针对性测试的指令。

<!-- block:p046 type:paragraph -->
Workers define the agents that perform work in a software factory. Every factory starts with a Foreman worker that routes and coordinates tasks, alongside optional specialist workers for tasks like research, merge-readiness, or QA testing.
> 工人定义了在软件工厂中执行工作的智能体。每个工厂都以一个负责分派和协调任务的工头（Foreman）工人开始，此外还可以配备负责调研、合并就绪检查或 QA 测试等任务的可选专职工人。

<!-- block:p047 type:paragraph -->
Each worker runs in its own sandbox with its own context window and AI model selection, using a message-passing system to coordinate with the foreman as they work.
> 每个工人都在自己的沙箱中运行，拥有自己的上下文窗口（context window）和 AI 模型选择，并在工作过程中通过消息传递系统与工头协调。

<!-- block:p048 type:paragraph -->
Blueprints can assign stages to different workers depending on the delegation strategy you prefer. In our default configuration, we use:
> 蓝图可以根据你偏好的委派策略，把不同阶段分配给不同的工人。在我们的默认配置中，我们使用：

<!-- block:l049 type:list_item -->
- A foreman to accept tasks and chat with the developer
> 一个工头，负责接收任务并与开发者交流

<!-- block:l050 type:list_item -->
- A (creatively named) task-worker to accomplish the bulk of implementation, from triage to spec writing to implementation.
> 一个（名字起得很有创意的）任务工人（task-worker），负责完成大部分实现工作，从分诊、撰写规格说明到具体实现。

<!-- block:l051 type:list_item -->
- A specialized researcher to investigate the scope of a task using a lightweight model as a cost-saving measure.
> 一个专职调研员，使用轻量级模型调查任务范围，以节省成本。

<!-- block:l052 type:list_item -->
- An auto-merge worker to assess the risk of a PR in a separate context window, and to decide whether the change needs human approval before merging.
> 一个自动合并工人，在独立的上下文窗口中评估 PR 的风险，并决定该变更在合并前是否需要人工批准。

<!-- block:p053 type:paragraph -->
We’ve landed on these workers by evaling different configurations to see where it pays to delegate vs. allowing a single agent to accomplish a task. More on evals using Factory Benchmarks later on.
> 我们是通过评测不同配置，看清在哪些情况下委派更划算、哪些情况下让单个智能体完成任务更好，才确定了这些工人。关于使用工厂基准测试进行评测，后文会详细介绍。

<!-- block:h054 type:heading -->
### Automations (automations/)
> 自动化（automations/）

<!-- block:p055 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:i056 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_006.png]]
*automations/sentry-fatal-errors/automation.md: a webhook trigger filtered to fatal Sentry issues, with instructions to read the event payload, find the failing code path, and open a pull request if a fix is found.*
> automations/sentry-fatal-errors/automation.md：一个筛选致命 Sentry 问题的 Webhook 触发器，并附有读取事件载荷、找出出错代码路径、若找到修复则发起拉取请求的指令。

<!-- block:p057 type:paragraph -->
Automations define the triggers that connect agents to the outside world. Each automation gets its own directory with the trigger defined in an automation.md with metadata according to the trigger type:
> 自动化定义了把智能体与外部世界连接起来的触发器。每个自动化都有自己的目录，触发器定义在 automation.md 中，并根据触发器类型附带相应的元数据：

<!-- block:l058 type:list_item -->
- GitHub: sets metadata for which repositories the automation applies to.
> GitHub：设置该自动化适用于哪些代码仓库的元数据。

<!-- block:l059 type:list_item -->
- Scheduled: defines a cron schedule string for when the agent should run.
> 定时：定义一个 cron 调度字符串，指定智能体应在何时运行。

<!-- block:l060 type:list_item -->
- Webhook: sets verified webhook source, plus payload filters so only the events you care about can start a run.
> Webhook：设置经过验证的 Webhook 来源，以及载荷过滤器，确保只有你关心的事件才能启动一次运行。

<!-- block:p061 type:paragraph -->
When the trigger fires, the automation passes the payload and an optional instruction prompt to the Foreman. In this example, a Sentry fatal-crash alert starts an automation to investigate that issue. This starts a new sandbox for the foreman agent to start investigating the issue, delegating work according to the Factory Blueprint and opening a pull request if it finds a fix.
> 触发器触发时，自动化会把载荷和一段可选的指令提示词交给工头。在这个例子中，一条 Sentry 致命崩溃警报启动了一个用于调查该问题的自动化。这会为工头智能体启动一个新的沙箱，让它开始调查问题，按照工厂蓝图委派工作，并在找到修复方案时发起拉取请求。

<!-- block:h062 type:heading -->
### Webhooks (webhooks/)
> Webhook（webhooks/）

<!-- block:p063 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:i064 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_007.png]]
*webhooks/sentry-fatal.yaml: authMode signature, signatureScheme sentry, secretName SENTRY_WEBHOOK_SECRET, deliveryIdHeader Sentry-Hook-Resource, enabled true.*
> webhooks/sentry-fatal.yaml：authMode 为 signature，signatureScheme 为 sentry，secretName 为 SENTRY_WEBHOOK_SECRET，deliveryIdHeader 为 Sentry-Hook-Resource，enabled 为 true。

<!-- block:p065 type:paragraph -->
Webhooks register third-party event sources you can connect to automation triggers. This example registers a Sentry webhook to check each incoming request against a managed secret, which can be bound to an automation for investigating those issues using factory agents.
> Webhook 用于注册第三方事件源，你可以把它连接到自动化触发器。这个示例注册了一个 Sentry Webhook，用托管密钥校验每一个传入请求；它可以绑定到某个自动化，让工厂智能体调查这些问题。

<!-- block:h066 type:heading -->
### Runners (runners/)
> 运行器（runners/）

<!-- block:p067 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:i068 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_008.png]]
*runners/linux-standard.yaml: instanceShape with vcpus 4 and memoryGb 8; platform os linux, arch x86_64; linux dockerImage node:22-bookworm.*
> runners/linux-standard.yaml：instanceShape 为 vcpus 4、memoryGb 8；platform 为 os linux、arch x86_64；linux 下 dockerImage 为 node:22-bookworm。

<!-- block:p069 type:paragraph -->
Runner configuration for the operating system, VM size, and Docker image
> 运行器配置：操作系统、虚拟机规格和 Docker 镜像

<!-- block:p070 type:paragraph -->
Runners define where that sandbox lives: the operating system, the VM size, and the Docker image to set what is installed in the environment.
> 运行器定义了沙箱所在的位置：操作系统、虚拟机规格，以及决定环境中安装哪些内容的 Docker 镜像。

<!-- block:p071 type:paragraph -->
In Warp Factories, every worker agent runs inside its own cloud environment (Docker, k8s, or direct), so agents are isolated from each other to separate secret and MCP server access.
> 在 Warp Factories 中，每个工人智能体都在自己的云环境（Docker、k8s 或直接运行）中运行，因此智能体之间相互隔离，密钥和 MCP 服务器的访问权限也彼此分开。

<!-- block:p072 type:paragraph -->
You can run all agents on the default Linux environment, or give each agent their own runner configuration for specialized tasks. For example, our mobile app development team splits work between a foreman agent running on Linux for general chat and investigation, and a task-worker running on a macOS box for implementation and testing.
> 你可以让所有智能体都运行在默认的 Linux 环境中，也可以为每个智能体配置各自的运行器以处理专门任务。例如，我们的移动应用开发团队把工作分开：工头智能体运行在 Linux 上，负责一般性交流和调查；任务工人则运行在一台 macOS 机器上，负责实现和测试。

<!-- block:h073 type:heading -->
### Skills (skills/)
> 技能（skills/）

<!-- block:p074 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:i075 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_009.png]]
*skills/crash-investigation/SKILL.md: name crash-investigation, description “Investigate crash alerts.”, followed by three steps: identify the service and failing frame, check the commits touching that frame, and report the likely cause and next step.*
> skills/crash-investigation/SKILL.md：name 为 crash-investigation，description 为“Investigate crash alerts.”；随后是三个步骤：确定服务和出错的栈帧，检查涉及该栈帧的提交，报告可能的原因和下一步。

<!-- block:p076 type:paragraph -->
Skills work as you might expect, following the skills convention that’s standard across other agent harnesses. These skills can live in the factory configuration itself or in repositories you’ve specified in the factory.yaml for agents to discover. You can also scope skills to specific workers by nesting the skills/ directory within a workers/ configuration.
> 技能的用法和你预想的一样，遵循其他智能体运行框架（agent harnesses）通用的技能约定。这些技能可以放在工厂配置本身之中，也可以放在你于 factory.yaml 中指定的代码仓库里，供智能体发现。你还可以把 skills/ 目录嵌套在 workers/ 配置中，从而把技能限定给特定的工人。

<!-- block:h077 type:heading -->
### Scorers (scorers/)
> 评分器（scorers/）

<!-- block:p078 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:i079 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_010.png]]
*scorers/code-quality/scorer.md: name “Implementation code quality”, stages [implement], labels pass (score 1) and revise (score 0), passingScore 1, samplingRate 50, with the instruction “Check that the diff is focused and tested.”*
> scorers/code-quality/scorer.md：name 为“Implementation code quality”，stages 为 [implement]，labels 为 pass（score 1）和 revise（score 0），passingScore 为 1，samplingRate 为 50，并附有指令“Check that the diff is focused and tested.”

<!-- block:p080 type:paragraph -->
Once your factory is configured, it’s time for the second piece: measurement and improvement.
> 工厂配置完成后，就该进入第二部分：度量与改进。

<!-- block:p081 type:paragraph -->
These are some questions we hear from teams after setting up a software factory:
> 以下是团队在搭建软件工厂后常向我们提出的一些问题：

<!-- block:l082 type:list_item -->
- Is the factory outputting high quality code?
> 工厂产出的代码质量高吗？

<!-- block:l083 type:list_item -->
- How efficient is the agent as it works, and how does that affect cost?
> 智能体工作的效率如何？这对成本有什么影响？

<!-- block:l084 type:list_item -->
- And why is the agent writing so many unnecessary tests?
> 还有，为什么智能体会写这么多不必要的测试？

<!-- block:p085 type:paragraph -->
You could have an engineer review every conversation to assess this, but as agents start to accomplish hundreds or even thousands of tasks a week, this isn’t always feasible.
> 你可以让工程师审查每一段对话来评估这些问题，但当智能体每周开始完成数百甚至数千个任务时，这并不总是可行的。

<!-- block:p086 type:paragraph -->
Ideally, agents should be reviewing their own conversations to diagnose problems and suggest improvements to the factory configuration. That's what scorers are for.
> 理想情况下，智能体应该审查自己的对话，诊断问题，并对工厂配置提出改进建议。这正是评分器（scorers）的用途。

<!-- block:p087 type:paragraph -->
A scorer is an eval agent that uses judging criteria you define to grade the quality of agent conversations. When a conversation finishes, a scorer will review both the transcript and the code output to assign a score. More on this approach in Using LLM-as-a-judge scoring to measure your software factory.
> 评分器是一种评测智能体，它使用你定义的评判标准来给智能体对话的质量打分。一段对话结束后，评分器会同时审查对话记录和代码产出，并给出分数。关于这种方法的更多内容，见《Using LLM-as-a-judge scoring to measure your software factory》。

<!-- block:p088 type:paragraph -->
In the scorer definition file:
> 在评分器定义文件中：

<!-- block:l089 type:list_item -->
- Labels set the possible verdicts, each with a score between 0 and 1.
> Labels 设定可能的判定结果，每个结果对应一个 0 到 1 之间的分数。

<!-- block:l090 type:list_item -->
- passingScore sets the cutoff between pass and fail.
> passingScore 设定通过与不通过之间的分数线。

<!-- block:l091 type:list_item -->
- samplingRate sets the share of conversations that get scored. “100” means that all conversations are scored, and lower amounts use a random sample.
> samplingRate 设定接受评分的对话比例。“100”表示所有对话都会被评分，数值更低时则采用随机抽样。

<!-- block:p092 type:paragraph -->
Each scorer evaluates a different aspect of agent quality. Here are some example scorers you might define:
> 每个评分器评估智能体质量的不同方面。以下是你可能会定义的一些评分器示例：

<!-- block:l093 type:list_item -->
- A code quality scorer that reviews code output against your team's skills and preferences to see whether agents follow best practices. This could include test quality, use of abstractions, or adhering to a design system.
> 代码质量评分器：对照团队的技能和偏好审查代码产出，看智能体是否遵循最佳实践。这可以包括测试质量、抽象的使用，或是否遵循设计系统。

<!-- block:l094 type:list_item -->
- An efficiency scorer that scans the tool calls within a conversation to gauge the agent’s efficiency at reaching a goal. For instance, whether the agent spun its wheels or second-guessed its output instead of solving the problem directly. This may catch whether the agent burned tool calls learning about its environment (where a skill would’ve been helpful) or installing missed dependencies to start work (where an update to the runner configuration would save the agent some time).
> 效率评分器：扫描一段对话中的工具调用，衡量智能体达成目标的效率。例如，智能体是在原地打转或反复怀疑自己的产出，还是直接解决问题。它可能发现智能体把工具调用浪费在了解环境上（这时一个技能会有帮助），或者浪费在安装开始工作前缺失的依赖上（这时更新运行器配置能为智能体节省一些时间）。

<!-- block:h095 type:heading -->
#### Self-improvement
> 自我改进

<!-- block:p096 type:paragraph -->
There's one more flag on scorers worth noting: self improvement. When it's enabled, a separate agent runs on a schedule you choose, say every 24 hours, to review those scored runs for improvement opportunities. It collects the scored runs from that window that failed, finds what went wrong, and suggests changes to your skills and agent configuration to try and prevent those failures in the future.
> 评分器还有一个值得注意的标志：自我改进（self improvement）。启用后，一个独立的智能体会按照你选择的周期运行，比如每 24 小时一次，审查这些已评分的运行，寻找改进机会。它会收集该时间窗口内评分未通过的运行，找出问题所在，并对你的技能和智能体配置提出修改建议，尝试防止这些失败再次发生。

<!-- block:p097 type:paragraph -->
This agent can review the full factory configuration to propose changes that save tokens, raise code quality, or cut latency, sent as pull requests for the team to review.
> 这个智能体可以审查完整的工厂配置，提出节省 token、提高代码质量或降低延迟的修改，并以拉取请求的形式提交给团队审查。

<!-- block:h098 type:heading -->
### Benchmarks (benchmarks/)
> 基准测试（benchmarks/）

<!-- block:p099 type:paragraph -->
Configuration reference
> 配置参考

<!-- block:i100 type:image -->
![[20270101-ai-open-factory-spec-the-open-forma-86c09c_fig_011.png]]
*benchmarks/markdown-app-bench/tasks/add-toml-code-fence-support.yaml: title, prompt, successCriteria, and a pinned startingRepoRef for a task that adds TOML support to a Markdown editor’s code block language picker.*
> benchmarks/markdown-app-bench/tasks/add-toml-code-fence-support.yaml：包含 title、prompt、successCriteria，以及固定的 startingRepoRef；该任务是为 Markdown 编辑器的代码块语言选择器添加 TOML 支持。

<!-- block:p101 type:paragraph -->
Benchmarks help you build eval suites for your software factory by replaying past factory tasks against different factory configurations.
> 基准测试通过针对不同的工厂配置回放过去的工厂任务，帮助你为软件工厂构建评测套件。

<!-- block:p102 type:paragraph -->
Think of benchmarks as a science experiment against your factory configuration, changing one variable while holding everything else constant. You may use this to compare different model selections to see how they compare on cost and correctness, or to compare different Factory Blueprints to see how new stages affect output quality. We consider each of these in our interactive course on building software factories.
> 可以把基准测试看作针对工厂配置的科学实验：只改变一个变量，其他一切保持不变。你可以用它比较不同的模型选择在成本和正确性上的表现，或者比较不同的工厂蓝图，看新增的阶段如何影响产出质量。在我们关于构建软件工厂的交互式课程中，这两种情况都有涉及。

<!-- block:p103 type:paragraph -->
Benchmarks are defined by a suite.yaml and a set of tasks/ generated from previous agent runs. Each task includes:
> 基准测试由一个 suite.yaml 和一组根据以往智能体运行生成的 tasks/ 定义。每个任务包括：

<!-- block:l104 type:list_item -->
- A pinned repository commit to check out in the agent’s environment before it starts the task.
> 一个固定的代码仓库提交，智能体开始任务前会在其环境中检出该提交。

<!-- block:l105 type:list_item -->
- An adapted prompt that captures the details of the task so the worker can complete it in one shot. In the future, we'll be adding support for mock responses in Warp Factories to simulate multi-turn conversations.
> 一段经过改写的提示词，包含任务的细节，使工人能够一次性完成任务。未来，我们会在 Warp Factories 中加入对模拟回复（mock responses）的支持，以模拟多轮对话。

<!-- block:l106 type:list_item -->
- The success criteria for an LLM-as-a-judge to grade the result of each run. This includes the code change and the set of checks an agent is expected to run.
> 供 LLM 评审（LLM-as-a-judge）为每次运行的结果打分的成功标准。其中包括代码变更，以及期望智能体运行的一组检查。

<!-- block:p107 type:paragraph -->
You can author these tasks yourself, or if you’re using Warp Factories, we’ll generate this for you based on previous factory conversations.
> 你可以自己编写这些任务；如果你使用的是 Warp Factories，我们会根据以往的工厂对话为你生成这些任务。

<!-- block:h108 type:heading -->
### Want to set up a software factory as code?
> 想把软件工厂配置为代码吗？

<!-- block:p109 type:paragraph -->
If you want to configure your own agents as code, Warp Factories is the simplest place to start. We’ll start you off with our own recommended defaults for coding tasks, along with interactive dashboards to inspect blueprints, review eval results, and chat with your agents. And if you want to adapt this format to your own tooling, point your agents at the Open Factory Spec and start building.
> 如果你想把自己的智能体配置为代码，Warp Factories 是最简单的起点。我们会为你准备我们针对编码任务推荐的默认配置，以及用于查看蓝图、审查评测结果和与智能体对话的交互式仪表盘。如果你想把这一格式适配到自己的工具链中，可以让你的智能体去阅读开放工厂规范，然后开始构建。

<!-- block:p110 type:paragraph -->
Get started with Warp Factories here
> 在这里开始使用 Warp Factories

## 核心术语与高价值英文表达

- **software factory**（软件工厂）：由多个智能体、工作流、触发器和评测环节组成、持续完成软件研发任务的系统。 — *"Why put your software factory in code?"*
- **Open Factory Spec**（开放工厂规范）：用结构化 Markdown 和 YAML 定义软件工厂的开放文件格式，以 MIT 许可证开源。 — *"The Open Factory Spec is a format for defining a software factory as structured Markdown and YAML files."*
- **Factory Blueprint**（工厂蓝图）：定义智能体处理新任务时应遵循的工作阶段、阶段间流转规则和人工审批关卡。 — *"Within each factory.yaml, you’ll also find the Factory Blueprint."*
- **worker**（工人）：在软件工厂中执行工作的智能体，例如负责分派的工头和负责实现的任务工人。 — *"Workers define the agents that perform work in a software factory."*
- **scorer**（评分器）：按预设评判标准给智能体对话和代码产出打分的评测智能体。 — *"A scorer is an eval agent that uses judging criteria you define to grade the quality of agent conversations."*
- **benchmark**（基准测试）：回放过去的工厂任务，在其他条件不变时比较不同工厂配置的评测套件。 — *"Benchmarks help you build eval suites for your software factory by replaying past factory tasks against different factory configurations."*
