---
type: bilingual_article
article_id: 20270102-ai-how-to-build-your-own-software-f-347cf7
edition_date: '2027-01-02'
track: ai
title: 如何搭建你自己的软件工厂
title_orig: How to Build Your Own Software Factory
source_platform: X Article (via X)
author: Sergio G. Blanes
author_handle: '@SergioGBlanes'
original_url: https://x.com/SergioGBlanes/status/2139053200468504756
canonical_url: https://medium.com/@untxen/how-to-build-your-own-software-factory-0c8b2bac3f01
published_at: '2027-01-01'
source_lang: en
word_count: 2955
reading_minutes: 13
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 如何搭建你自己的软件工厂
#### How to Build Your Own Software Factory

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：X Article (via X) ｜ **作者**：Sergio G. Blanes (@SergioGBlanes)
> - **发布时间**：2027-01-01 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~2955 词（约 13 分钟）
> - **原文链接**：[阅读原文](https://medium.com/@untxen/how-to-build-your-own-software-factory-0c8b2bac3f01) ｜ [X 原帖](https://x.com/SergioGBlanes/status/2139053200468504756)
> - **联动产物**：📝 知乎专栏稿：[[2027-01-02_AI_how-to-build-your-own-software-facto_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20270102-ai-how-to-build-your-own-software-f-347cf7-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20270102-ai-how-to-build-your-own-software-f-347cf7-a4.pdf]]

## 今日入选理由

过去 24 小时内 AI 赛道书签最高的达标长文，约 3,000 词，412 个书签。从日立软件工厂讲到编排、角色分工、质量门禁与发布验证，是智能体软件工程的实操长文，而非发布通稿。

## 核心洞察 (TL;DR)

- 软件工厂把反复出现的开发、验证和发布工作固定下来，使一次投入的检查可以在后续改动中反复复用。
- 氛围式编程容易丢掉“原本要做什么”的决定；规格、验收标准和架构决策记录需要独立保存，供人和智能体核对。
- 现代工厂由编排器、隔离工作区、验证与发布服务组成，并用质量门禁、制品摘要和人工审批，防止未完成或未批准的改动进入生产。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20270102-ai-how-to-build-your-own-software-f-347cf7` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
From AI-assisted coding to an automated software engineering lifecycle.
> 从 AI 辅助编码，到自动化的软件工程生命周期。

<!-- block:h001 type:heading -->
### 1. The origins of the Software Factory
> 1. 软件工厂的起源

<!-- block:h002 type:heading -->
#### Hitachi, 1969, and the industrialization of software.
> 日立，1969 年，以及软件的工业化。

<!-- block:p002 type:paragraph -->
Hitachi established its Software Works in 1969. The company needed more experienced programmers than it could find, and much of what a new programmer had to learn about a product was known only to the people already working on it.
> 日立在 1969 年设立了软件工厂（Software Works）。公司需要的有经验程序员，比它能找到的更多；而一名新程序员要了解某个产品，其中许多知识只掌握在已经参与该产品的人手里。

<!-- block:p003 type:paragraph -->
Organizing software development as a factory allowed Hitachi to bring training, development and quality control together. Engineers documented how they worked and collected information about the defects they found. Knowing when a defect had been introduced and when somebody finally discovered it helped them decide where an earlier check would have saved the most work.
> 把软件开发组织成工厂，使日立能够把培训、开发和质量控制放在一起。工程师记录自己的工作方式，并收集所发现缺陷的信息。知道缺陷是何时引入的、又是何时才被发现的，有助于判断在更早的环节加一道检查，最能节省哪些工作。

<!-- block:p004 type:paragraph -->
Michael Cusumano’s study of Hitachi describes how the company developed these practices over many years.
> Michael Cusumano 对日立的研究，描述了这家公司如何用许多年发展出这些做法。

<!-- block:h003 type:heading -->
### 2. What makes a Software Factory?
> 2. 什么构成软件工厂？

<!-- block:p005 type:paragraph -->
A software factory is a way of organizing the work involved in turning a product requirement into software that people can use and maintain. The team agrees on how to carry out the parts of that work it does repeatedly, what information each person needs to begin and how to verify the result before passing it on.
> 软件工厂（software factory）是一种组织工作的方式，用来把产品需求变成人们能够使用和维护的软件。团队约定如何完成其中反复出现的工作、每个人开始前需要哪些信息，以及在把结果交给下一环节之前如何验证。

<!-- block:p006 type:paragraph -->
Much of the benefit comes from how often we can reuse the work we’ve already done. Once we’ve established how to verify a requirement and written an automated test for it, everyone who changes the program can check whether it still meets that requirement. We incurred the cost of working out how to verify it once. The savings accumulate for as long as we maintain the product.
> 很大一部分收益，来自我们已经做过的工作能够被重复使用多少次。一旦确定如何验证某项需求，并为此写好自动化测试，之后每个改动程序的人都能检查它是否仍然满足这项需求。弄清如何验证的成本只付出一次，节省则会在维护产品的整个期间不断累积。

<!-- block:p007 type:paragraph -->
The same principle applies to building the software, assessing the effects of a change and preparing a release. As we come to understand which decisions we make repeatedly and what information we use to make them, we can automate more of the process.
> 同样的原则也适用于构建软件、评估一次改动的影响，以及准备发布。当我们逐渐弄清哪些决定会反复做出、做这些决定时用到哪些信息，就能把流程中更多部分自动化。

<!-- block:h004 type:heading -->
### 3. The limitations of vibe coding
> 3. 氛围式编程的局限

<!-- block:p008 type:paragraph -->
Describing an application in everyday language and refining it as we use it helps us discover what we want. Much of the specification develops in the course of the conversation, as we correct misunderstandings and change our minds about how the application should work.
> 用日常语言描述一个应用，并在使用中不断修正，有助于我们发现自己想要什么。规格的很大一部分是在对话过程中形成的：我们纠正误解，也会改变对应用应当如何运作的想法。

<!-- block:p009 type:paragraph -->
The difficulty with maintaining software developed this way is recovering those decisions. Reading the code tells us how the application behaves today. It’s considerably harder to work out which parts of that behavior people rely on, which they’ve simply accepted and which nobody has noticed yet.
> 用这种方式开发出来的软件，维护时的难点在于找回那些决定。阅读代码能告诉我们应用今天如何表现，却很难判断这些行为中哪些是人们依赖的，哪些只是被接受了，哪些还没有人注意到。

<!-- block:p010 type:paragraph -->
We can write tests that record the current behavior and warn us when it changes. To establish whether the behavior is correct, we also need an independent account of what the application was meant to do. Preserving that information as we develop the product saves us having to reconstruct it every time somebody asks for a change.
> 我们可以写测试，记录当前行为，并在行为改变时发出警告。要判断行为是否正确，还需要一份独立的说明，写明应用原本应当做什么。在开发产品时保存这些信息，就不必在每次有人提出改动时重新把它拼回来。

<!-- block:h005 type:heading -->
### 4. The architecture of a modern AI Software Factory
> 4. 现代 AI 软件工厂的架构

<!-- block:p011 type:paragraph -->
The software that coordinates the work is called an orchestrator. It keeps a record of each task, decides when its prerequisites have been met and assigns it to a person, an agent or an automated process. A language model can help interpret a request and propose how to divide up the work. Once the team has agreed on the procedure, the orchestrator can follow it directly.
> 负责协调工作的软件称为编排器（orchestrator）。它保存每项任务的记录，判断前置条件何时已经满足，并把任务分配给人、智能体或自动化流程。语言模型可以帮助理解请求，并提出如何拆分工作。一旦团队就流程达成一致，编排器就可以直接按该流程执行。

<!-- block:p012 type:paragraph -->
Component · Responsibility
> 组件 · 职责

<!-- block:l001 type:list_item -->
- Project repository: Preserves the source, specification and design decisions for each revision
> 项目仓库：保存每个修订版本的源码、规格和设计决定

<!-- block:l002 type:list_item -->
- Orchestrator: Assigns work, records progress and enforces approval and retry limits
> 编排器：分配工作、记录进度，并执行审批与重试次数限制

<!-- block:l003 type:list_item -->
- Agent adapter: Provides the information and tools available to each role and checks the format of its response
> 智能体适配器：提供每个角色可用的信息和工具，并检查其响应格式

<!-- block:l004 type:list_item -->
- Workspace manager: Keeps concurrent changes separate and identifies the revision each worker started from
> 工作区管理器：把并行改动彼此隔离，并标明每个工作者开始时所基于的修订版本

<!-- block:l005 type:list_item -->
- Verification service: Runs the agreed checks and retains their results
> 验证服务：运行约定的检查，并保留检查结果

<!-- block:l006 type:list_item -->
- Release service: Controls which builds reach each environment and records what was installed
> 发布服务：控制哪些构建可以进入各个环境，并记录实际安装了什么

<!-- block:p013 type:paragraph -->
The record of a task has to survive the process working on it. Otherwise an interruption leaves the next worker with no reliable way of knowing how far the work progressed or which changes have already taken effect. On a shared system, the orchestrator also has to prevent two workers from taking responsibility for the same unfinished operation.
> 任务记录必须在处理它的进程之外继续存在。否则一旦中断，下一个工作者就无法可靠地知道工作推进到了哪里，以及哪些改动已经生效。在共享系统上，编排器还必须防止两个工作者同时接手同一项尚未完成的操作。

<!-- block:h006 type:heading -->
### 5. Defining the product before generating code
> 5. 在生成代码之前定义产品

<!-- block:h007 type:heading -->
#### Product vision
> 产品愿景

<!-- block:p014 type:paragraph -->
The product vision describes whose work we intend to improve and how we expect that work to change. It gives the product owner a basis for deciding which requests belong in the product and how to assess the benefit once people start using it.
> 产品愿景说明我们打算改善谁的工作，以及期望这项工作发生怎样的变化。它为产品负责人提供依据，用来判断哪些请求属于这个产品，以及在人们开始使用之后如何评估收益。

<!-- block:h008 type:heading -->
#### Requirements
> 需求

<!-- block:p015 type:paragraph -->
A functional requirement describes what someone can do with the software, under what conditions and what the result will be. Some of the most useful information concerns what happens to work already in progress when a user changes a decision or an operation ends prematurely. People who do the job every day often know how to deal with these circumstances without having to think about them. Understanding that part of their work takes time.
> 功能需求描述某人能用软件做什么、在什么条件下做，以及结果会是什么。其中特别有用的信息，是当用户改变决定或某项操作提前结束时，已经进行中的工作会怎样。每天做这项工作的人，往往不用多想就知道如何处理这些情况。理解他们工作中的这一部分需要时间。

<!-- block:h009 type:heading -->
#### Acceptance criteria
> 验收标准

<!-- block:p016 type:paragraph -->
Acceptance criteria describe what we must be able to observe to establish that a requirement has been met. Agreeing on them before implementation gives the developer and the tester a common understanding of the expected result. The tester can then assess the work independently of the decisions the developer made while writing the code. This is one of the reasons for involving both of them in behavior-driven development.
> 验收标准描述我们必须能够观察到什么，才能确认某项需求已经满足。在实现之前就此达成一致，能让开发者和测试者对预期结果有共同理解。测试者随后可以独立于开发者写代码时所作的决定来评估工作。这也是行为驱动开发（behavior-driven development）让双方都参与的原因之一。

<!-- block:h010 type:heading -->
#### Non-functional requirements
> 非功能需求

<!-- block:p017 type:paragraph -->
Performance, availability and recovery requirements also need a method of verification. For a response time measurement to be reproducible, we need to know where the measurement begins and ends, the load on the system and which requests count toward the result. For recovery we need two separate limits, one on the interruption people can tolerate and another on how much of their work they can afford to lose.
> 性能、可用性和恢复方面的需求，同样需要验证方法。要使响应时间的测量可以复现，我们需要知道测量从哪里开始、到哪里结束，系统当时的负载，以及哪些请求计入结果。对于恢复，我们需要两个彼此分开的限度：一个是人们能够容忍的中断时长，另一个是他们能够承受丢失多少工作。

<!-- block:h011 type:heading -->
### 6. Architecture as an input to AI
> 6. 把架构作为给 AI 的输入

<!-- block:h012 type:heading -->
#### ADRs, C4 diagrams and architectural constraints.
> 架构决策记录、C4 图与架构约束。

<!-- block:p018 type:paragraph -->
A developer who’s worked on a product for years knows a great deal about why the team chose to build it the way it did. An agent has access only to the part of that knowledge we’ve preserved and made available to it.
> 在一个产品上工作多年的开发者，很清楚团队为何选择以这种方式构建它。智能体只能接触到我们保存下来并提供给它的那部分知识。

<!-- block:p019 type:paragraph -->
An architecture decision record explains the problem the team was trying to solve, the alternatives it considered and the consequences it accepted. Keeping the original reasons is particularly useful when the circumstances that led to a decision have changed. The people maintaining the product can then decide whether the constraint still applies.
> 架构决策记录（architecture decision record，ADR）说明团队当时要解决的问题、考虑过的替代方案，以及接受了哪些后果。当导致某项决定的情况已经改变时，保留当初的理由尤其有用。维护产品的人随后可以判断这项约束是否仍然适用。

<!-- block:p020 type:paragraph -->
The C4 model describes the system at several levels of detail. The context diagram identifies its users and the other systems it communicates with. The container diagram shows how the work is divided among applications and data stores. Together with the relevant interface definitions, these diagrams help identify who else will be affected by a change.
> C4 模型在多个细节层级上描述系统。上下文图标出它的用户，以及它与之通信的其他系统。容器图展示工作如何在应用和数据存储之间划分。这些图再加上相关的接口定义，有助于判断一次改动还会影响谁。

<!-- block:p021 type:paragraph -->
Dependency rules and interface compatibility checks can be enforced in the build. They remain in effect regardless of how much of the design history a developer or an agent has read.
> 依赖规则和接口兼容性检查可以在构建中强制执行。无论开发者或智能体读过多少设计历史，它们都仍然有效。

<!-- block:h013 type:heading -->
### 7. Designing your engineering agents
> 7. 设计你的工程智能体

<!-- block:p022 type:paragraph -->
A role defines the work an agent can undertake, the information it receives and the authority it has to change the product. Several roles can use the same language model. Separating them is particularly useful when the person assessing the result needs to arrive at an independent judgment.
> 角色规定智能体可以承担哪些工作、接收哪些信息，以及它有多大权限改动产品。多个角色可以使用同一个语言模型。当评估结果的人需要作出独立判断时，把角色分开尤其有用。

<!-- block:h014 type:heading -->
#### Product Owner
> 产品负责人

<!-- block:p023 type:paragraph -->
The product owner resolves questions about scope and expected behavior with the people who requested the work. An agent can identify conflicting requirements, organize the answers and maintain the specification. Decisions about which competing needs take priority remain with the person responsible for the product.
> 产品负责人与提出工作请求的人一起，解决范围和预期行为方面的问题。智能体可以找出相互冲突的需求、整理答复并维护规格。相互竞争的需求中哪一项优先，这类决定仍由对产品负责的人作出。

<!-- block:h015 type:heading -->
#### Software Architect
> 软件架构师

<!-- block:p024 type:paragraph -->
The architect identifies the parts of the system affected by a requirement and the order in which they can change. This includes the work needed to preserve compatibility with software and data already in use.
> 架构师识别一项需求会影响系统的哪些部分，以及这些部分可以按什么顺序改动。其中也包括为保持与已在使用的软件和数据兼容而需要做的工作。

<!-- block:h016 type:heading -->
#### Developer
> 开发者

<!-- block:p025 type:paragraph -->
The development agent receives the approved task, the relevant design decisions and the conditions for accepting the work. It returns a change that can be reviewed independently, together with the results of the checks it ran.
> 开发智能体接收已批准的任务、相关设计决定，以及验收这项工作的条件。它返回一份可供独立审查的改动，并附上它所运行检查的结果。

<!-- block:h017 type:heading -->
#### QA Engineer
> 质量保障工程师

<!-- block:p026 type:paragraph -->
The tester derives the expected result from the approved requirement and compares it with the behavior of the application. The report identifies the version tested and separates the failures the tester observed from the checks it was unable to perform.
> 测试者从已批准的需求推出预期结果，并与应用的实际行为比较。报告标明所测试的版本，并把测试者观察到的失败，与它无法执行的检查区分开。

<!-- block:h018 type:heading -->
#### Security Engineer
> 安全工程师

<!-- block:p027 type:paragraph -->
The security review covers changes to permissions, sensitive information and the software the product depends on. Some paths through the application become apparent only after several changes have been combined, so the complete product also needs a review.
> 安全审查覆盖权限、敏感信息以及产品所依赖软件的改动。有些穿过应用的路径，只有在多项改动合并之后才会显现，因此完整产品也需要审查。

<!-- block:h019 type:heading -->
#### DevOps Engineer
> DevOps 工程师

<!-- block:p028 type:paragraph -->
The DevOps role covers the environments in which the software is built, released and operated. Keeping release credentials under separate control limits what a process running unreviewed code can do.
> DevOps 角色覆盖软件被构建、发布和运行的环境。把发布凭据置于单独控制之下，可以限制运行未经审查代码的进程能够做什么。

<!-- block:h020 type:heading -->
### 8. Repository structure and knowledge management
> 8. 仓库结构与知识管理

<!-- block:p029 type:paragraph -->
The information needed to maintain a product has a much longer life than the information needed to finish a particular run. Keeping the specification, interface definitions, tests and architectural decisions under version control alongside the source lets a developer recover the decisions that applied to an older release.
> 维护产品所需的信息，寿命远长于完成某一次运行所需的信息。把规格、接口定义、测试和架构决定与源码一起纳入版本控制，开发者就能找回适用于某个旧版本的那些决定。

<!-- block:p030 type:paragraph -->
Task ownership, retry counts and unfinished operations belong to the run. The orchestrator updates these records as the work progresses. Once a build has been released, its test results, component inventory and deployment history need to remain available for as long as the team has to maintain that version.
> 任务归属、重试次数和未完成操作属于这一次运行。编排器随着工作推进更新这些记录。一个构建一旦发布，它的测试结果、组件清单和部署历史，就需要在团队仍须维护该版本的整个期间保持可用。

<!-- block:h021 type:heading -->
### 9. Instructions, skills, prompts and MCP servers
> 9. 指令、技能、提示词与 MCP 服务器

<!-- block:p031 type:paragraph -->
Repository instructions describe the conventions that apply throughout the project. A task prompt narrows that information down to the work at hand. Keeping the two separate allows the team to change a project rule in one place.
> 仓库指令描述适用于整个项目的约定。任务提示词则把这些信息收窄到眼前的工作。把两者分开，团队就可以只在一个地方修改项目规则。

<!-- block:p032 type:paragraph -->
A skill packages the instructions, scripts and reference material needed to carry out a particular procedure. The agent can load the material when it needs it, leaving the rest of the context available for the work itself.
> 技能（skill）把完成某项特定流程所需的指令、脚本和参考材料打包在一起。智能体可以在需要时再加载这些材料，从而把其余上下文留给工作本身。

<!-- block:p033 type:paragraph -->
A Model Context Protocol server makes data and operations available to agents through a shared interface. The server and the operating environment enforce the permissions under which those operations run. Written instructions alone place no limit on what a process can do with the access it already has.
> 模型上下文协议（Model Context Protocol，MCP）服务器通过共享接口，向智能体提供数据和操作。服务器和运行环境负责执行这些操作所依据的权限。单靠书面指令，并不能限制一个进程用它已经拥有的访问权限去做什么。

<!-- block:h022 type:heading -->
### 10. Agent orchestration and task decomposition
> 10. 智能体编排与任务拆分

<!-- block:p034 type:paragraph -->
The most useful unit of work is a change whose result we can verify independently. The number of files involved tells us very little about how much of the work can proceed in parallel. What determines the order is the information each developer needs from the others.
> 最有用的工作单元，是其结果可以被独立验证的一项改动。涉及多少文件，几乎说明不了有多少工作可以并行推进。决定先后顺序的，是每位开发者需要从其他人那里得到的信息。

<!-- block:p035 type:paragraph -->
Once the team agrees on an interface, the orchestrator can assign the independent work to different agents. Each can check its part against the agreement. The combined changes still need to be tested together because neither agent has worked on the version we intend to release.
> 一旦团队就接口达成一致，编排器就可以把相互独立的工作分配给不同智能体。每个智能体都可以对照约定检查自己负责的部分。合并后的改动仍然需要一起测试，因为任何一个智能体都没有在我们打算发布的那个版本上工作过。

<!-- block:p036 type:paragraph -->
The reason a task stopped determines how it should resume. A temporary service interruption can justify another attempt. A defect needs a description of the failed check and the result obtained. A disagreement about the expected behavior requires a decision from the person responsible for that requirement.
> 任务停下的原因，决定它应当如何恢复。暂时的服务中断可以成为再试一次的理由。缺陷则需要说明失败的检查以及实际得到的结果。如果对预期行为存在分歧，就需要由对该需求负责的人作出决定。

<!-- block:h023 type:heading -->
### 11. Automated implementation and code review
> 11. 自动化实现与代码审查

<!-- block:p037 type:paragraph -->
An independent reviewer needs the request, the proposed change and the results obtained from running the software. Reading the developer’s explanation after forming an initial opinion reduces the influence of the assumptions that led to the implementation.
> 独立审查者需要请求、拟议的改动，以及运行软件后得到的结果。先形成初步意见，再阅读开发者的解释，可以减少导致该实现的那些假设所带来的影响。

<!-- block:p038 type:paragraph -->
The review also covers changes to the tests themselves. Removing an assertion, widening a tolerance or excluding part of a suite changes what we’re prepared to accept from every subsequent version of the program. Each of those decisions needs a reason we can trace back to the requirement.
> 审查也包括对测试本身的改动。删掉一条断言、放宽一个容差，或排除测试套件的一部分，都会改变我们准备从程序此后每一个版本接受什么。这些决定中的每一个，都需要一个能够追溯到需求的理由。

<!-- block:p039 type:paragraph -->
A finding becomes useful to the developer when it identifies where the problem arises, what effect it has and how to verify the correction. Keeping this information with the task also allows a different reviewer to resume the work.
> 当一条发现指出问题出现在哪里、造成什么影响，以及如何验证修正时，它对开发者才有用。把这些信息与任务保存在一起，也让另一位审查者能够接着做下去。

<!-- block:h024 type:heading -->
### 12. Testing and quality gates
> 12. 测试与质量门禁

<!-- block:p040 type:paragraph -->
A quality gate is a condition the work has to meet before it can proceed. Its reliability depends on how accurately we record what was tested. An empty list of failures tells us very little until we know which checks ran, whether they finished and which revision they covered.
> 质量门禁（quality gate）是工作在继续之前必须满足的条件。它是否可靠，取决于我们是否准确记录了测试了什么。一份空的失败列表说明不了多少问题，除非我们知道运行了哪些检查、它们是否完成，以及覆盖的是哪个修订版本。

<!-- block:p041 type:paragraph -->
Stage · Evidence needed to proceed
> 阶段 · 继续推进所需的证据

<!-- block:l007 type:list_item -->
- Implementation: Clean build and results from the expected unit tests and static checks
> 实现：干净的构建，以及预期单元测试和静态检查的结果

<!-- block:l008 type:list_item -->
- Integration: Compatibility and integration results for the combined revision
> 集成：合并后修订版本的兼容性与集成结果

<!-- block:l009 type:list_item -->
- Release: Acceptance, upgrade and recovery results for the release candidate
> 发布：候选发布版本的验收、升级和恢复结果

<!-- block:l010 type:list_item -->
- Deployment: Measurements of the behavior of the installed version
> 部署：对已安装版本行为的测量

<!-- block:p042 type:paragraph -->
A required check stays open while its result is missing. Keeping failed, skipped and unavailable checks separate allows the person responsible for the release to tell whether the product needs a correction or the team still needs to finish testing it.
> 必需检查在结果缺失时保持未完成。把失败、跳过和不可用的检查分开记录，负责发布的人才能判断是产品需要修正，还是团队仍需把测试做完。

<!-- block:h025 type:heading -->
### 13. Integrating security into the factory
> 13. 把安全纳入工厂

<!-- block:p043 type:paragraph -->
The factory begins executing new code long before anyone has approved the finished product. Build tools and installation scripts run with the permissions of the worker that starts them. Isolating these workers and limiting their access to the network and to credentials reduces the number of systems an unreviewed change can affect.
> 早在任何人批准成品之前，工厂就已经开始执行新代码。构建工具和安装脚本以启动它们的工作者的权限运行。隔离这些工作者，并限制它们对网络和凭据的访问，可以减少一处未经审查的改动所能影响的系统数量。

<!-- block:p044 type:paragraph -->
For software already in use, the team needs to know which components went into each release. A software bill of materials records the components, while build provenance identifies the source and the process that produced the artifact. Both records belong with the digest of the package the customer received.
> 对于已经在使用的软件，团队需要知道每个发布版本包含哪些组件。软件物料清单（software bill of materials）记录组件，构建溯源（build provenance）则标明产生该制品的源码和过程。这两份记录都应与客户收到的软件包摘要放在一起。

<!-- block:h026 type:heading -->
### 14. CI/CD and automated releases
> 14. CI/CD 与自动化发布

<!-- block:p045 type:paragraph -->
Continuous integration checks how each change works with the rest of the product. Continuous delivery keeps the resulting software in a condition in which it can be released. In continuous deployment, a change that meets the agreed conditions proceeds to production automatically.
> 持续集成检查每项改动如何与产品其余部分协同工作。持续交付使由此得到的软件保持在可以发布的状态。在持续部署中，满足约定条件的改动会自动进入生产环境。

<!-- block:p046 type:paragraph -->
Rebuilding the product after testing introduces another opportunity for a dependency or tool to change. Promoting the artifact we tested and verifying its digest at each transfer preserves the connection between the test results and the software we deliver. The configuration used in each environment needs a revision history of its own.
> 测试之后重新构建产品，会再给依赖或工具一次发生变化的机会。提升我们已经测试过的制品，并在每次传递时核对其摘要，可以保持测试结果与我们交付的软件之间的对应关系。每个环境所用的配置，也需要有自己的修订历史。

<!-- block:p047 type:paragraph -->
On GitHub, protected branches govern changes to the source, while deployment environments control access to a release destination. A deployment job can obtain short-lived credentials through federated identity. A canary release limits the initial exposure to a new version while the team compares its behavior with the previous one. Restoring the previous version also requires that it can still read the data written since the upgrade.
> 在 GitHub 上，受保护分支约束对源码的改动，部署环境则控制对发布目标的访问。部署任务可以通过联合身份获取短期凭据。金丝雀发布（canary release）限制新版本最初的暴露范围，同时团队把它的行为与上一版本比较。恢复上一版本，还要求它仍然能够读取升级之后写入的数据。

<!-- block:h027 type:heading -->
### 15. Human approval and decision-making
> 15. 人工审批与决策

<!-- block:p048 type:paragraph -->
The earlier we discover a misunderstanding about what somebody wanted, the less work we have to undo. Reviewing the plan before development begins lets the product owner correct the interpretation of a requirement while it’s still a description of work yet to be done.
> 越早发现对某人想要什么的误解，需要返工的就越少。在开发开始之前审查计划，产品负责人就能在需求还只是对尚未开展工作的描述时，纠正对它的理解。

<!-- block:p049 type:paragraph -->
Approving a release involves a different decision. The person responsible needs to know what the team verified, what remains unresolved and how the service can be restored. An approval applies to the revision, permissions and destination that person reviewed. A change to any of them calls for a fresh decision.
> 批准发布涉及的是另一种决定。负责人需要知道团队验证了什么、还有什么尚未解决，以及服务如何恢复。一次批准只适用于该人审查过的修订版本、权限和目标。其中任何一项发生变化，都需要重新作出决定。

<!-- block:h028 type:heading -->
### 16. Measuring productivity, quality and cost
> 16. 衡量生产力、质量与成本

<!-- block:p050 type:paragraph -->
To work out how much time automation saves, we need to include the time people spend reviewing the result and correcting it. Part of the work previously done during development now takes place after an agent has finished. Leaving those hours out of the calculation overstates the saving.
> 要算出自动化节省了多少时间，需要把人们审查结果和修正结果所花的时间算进去。原先在开发过程中完成的一部分工作，现在发生在智能体完成之后。把这些小时排除在计算之外，会高估节省。

<!-- block:p051 type:paragraph -->
Measure · Calculation
> 指标 · 计算方式

<!-- block:l011 type:list_item -->
- First-pass acceptance: Tasks accepted on the first attempt divided by tasks reaching verification
> 一次通过率：第一次尝试即被接受的任务，除以进入验证的任务

<!-- block:l012 type:list_item -->
- Human review effort: Review and correction hours per accepted change
> 人工审查投入：每项被接受的改动所花费的审查与修正小时数

<!-- block:l013 type:list_item -->
- Cost per accepted change: Model, runner and labor costs for all attempts divided by accepted changes
> 每项被接受改动的成本：所有尝试的模型、运行器和人力成本，除以被接受的改动数

<!-- block:l014 type:list_item -->
- Defects first found after release: Count by release and severity, linked to the checks performed
> 发布后才首次发现的缺陷：按发布版本和严重程度计数，并关联到已执行的检查

<!-- block:p052 type:paragraph -->
The cost per task depends on how finely the team divides up the work. To compare performance over time, it helps to follow the same product through to production. DORA’s five delivery measures cover deployment frequency, the time from committing a change to deploying it, the proportion of deployments requiring immediate intervention, recovery time after a failed deployment and the share of deployments prompted by incidents.
> 每项任务的成本，取决于团队把工作拆得多细。要比较不同时期的表现，最好跟踪同一个产品直至进入生产。DORA 的五项交付指标包括：部署频率、从提交改动到部署的时间、需要立即干预的部署比例、部署失败后的恢复时间，以及由事故引发的部署所占比例。

<!-- block:h029 type:heading -->
### 17. Common failure modes
> 17. 常见失败模式

<!-- block:p053 type:paragraph -->
Failure · Cause · Correction
> 失败 · 原因 · 纠正

<!-- block:l015 type:list_item -->
- Repeated implementation error. Cause: The next attempt lacks the original failure details. Correction: Retain the observed result and the failed assertion
> 实现错误反复出现。原因：下一次尝试缺少最初的失败细节。纠正：保留观察到的结果和失败的断言

<!-- block:l016 type:list_item -->
- Duplicate external change. Cause: A worker resumed without checking the destination. Correction: Reconcile the operation identifier with the destination before retrying
> 外部改动被重复执行。原因：工作者恢复时没有检查目标端。纠正：重试前，先将操作标识与目标端核对

<!-- block:l017 type:list_item -->
- Integration failure. Cause: Checks covered only the separate branches. Correction: Verify the combined revision
> 集成失败。原因：检查只覆盖了各个单独分支。纠正：验证合并后的修订版本

<!-- block:l018 type:list_item -->
- Missing tests. Cause: Discovery rules or exclusions changed. Correction: Compare the expected and executed suites
> 测试缺失。原因：发现规则或排除规则发生了变化。纠正：比较预期的测试套件与实际执行的测试套件

<!-- block:l019 type:list_item -->
- Unapproved work. Cause: Tasks lost their connection to the original request. Correction: Trace each task to the decision that authorized it
> 未经批准的工作。原因：任务失去了与原始请求的关联。纠正：把每项任务追溯到授权它的那项决定

<!-- block:l020 type:list_item -->
- Premature release. Cause: The pipeline accepted a missing result. Correction: Require confirmation that every mandatory check passed
> 过早发布。原因：流水线接受了缺失的结果。纠正：要求确认每一项强制检查都已通过

<!-- block:h030 type:heading -->
### 18. Building a complete Software Factory step by step
> 18. 一步步建成完整的软件工厂

<!-- block:l021 type:list_item -->
- 1. Establish the baseline. A repeatable build and a record of existing test results let the team separate earlier defects from those introduced during a change.
> 1. 建立基线。可重复的构建，加上已有测试结果的记录，使团队能够把先前就存在的缺陷，与改动过程中引入的缺陷区分开。

<!-- block:l022 type:list_item -->
- 2. Capture the request. The original wording, subsequent answers and acceptance criteria preserve the decisions the team will use to verify the work.
> 2. 记录请求。原始表述、随后的答复和验收标准，保存团队日后用来验证工作的那些决定。

<!-- block:l023 type:list_item -->
- 3. Define the workflow. Each transition specifies who can authorize it and what information the next worker needs.
> 3. 定义工作流。每一次流转都规定谁可以授权，以及下一个工作者需要哪些信息。

<!-- block:l024 type:list_item -->
- 4. Connect the development agent. An isolated workspace and an identified starting revision make the resulting change available for independent review.
> 4. 接入开发智能体。隔离的工作区，加上标明的起始修订版本，使由此产生的改动可供独立审查。

<!-- block:l025 type:list_item -->
- 5. Add verification. Tests and review findings return to the developer with the information needed to correct the work. Limits on attempts prevent indefinite retries.
> 5. 加入验证。测试和审查发现连同修正工作所需的信息一起返回给开发者。对尝试次数设限，可以防止无限重试。

<!-- block:l026 type:list_item -->
- 6. Provide for interruptions. Saving the state of unfinished operations allows a new worker to reconcile them before resuming the job.
> 6. 为中断做好准备。保存未完成操作的状态，使新的工作者能够在恢复任务之前先把它们核对清楚。

<!-- block:l027 type:list_item -->
- 7. Integrate the work. The combined revision goes through the checks required for the product as a whole.
> 7. 集成工作。合并后的修订版本要经过整个产品所要求的检查。

<!-- block:l028 type:list_item -->
- 8. Prepare the release. Deployment and recovery procedures are verified against the actual artifact and the data it has to preserve.
> 8. 准备发布。部署和恢复流程要针对实际制品，以及它必须保全的数据加以验证。

<!-- block:l029 type:list_item -->
- 9. Measure delivery. The results show where people still spend time waiting, reviewing or repeating work and where further automation is likely to save them time.
> 9. 衡量交付。结果会显示人们仍在哪里把时间花在等待、审查或重复劳动上，以及进一步自动化可能在哪里为他们节省时间。

<!-- block:p054 type:paragraph -->
This article was originally published in https://medium.com/@untxen/how-to-build-your-own-software-factory-0c8b2bac3f01
> 本文最初发布于 https://medium.com/@untxen/how-to-build-your-own-software-factory-0c8b2bac3f01

## 核心术语与高价值英文表达

- **software factory**（软件工厂）：把从需求到可维护软件的重复工作组织起来，并约定如何开始、交接和验证的方式。 — *"A software factory is a way of organizing the work involved in turning a product requirement into software that people can use and maintain."*
- **orchestrator**（编排器）：记录任务、判断前置条件并分配工作的协调软件，中断后仍须保留进度。 — *"The software that coordinates the work is called an orchestrator."*
- **vibe coding**（氛围式编程）：用日常语言描述并在使用中修正应用的做法，规格往往在对话中形成，事后难以找回当初的决定。 — *"The limitations of vibe coding"*
- **architecture decision record**（架构决策记录）：记录当时要解决的问题、备选方案和接受的后果，便于日后判断约束是否仍然成立。 — *"An architecture decision record explains the problem the team was trying to solve"*
- **quality gate**（质量门禁）：工作继续之前必须满足的条件；只有知道哪些检查运行、是否完成、覆盖哪个版本，失败列表才有意义。 — *"A quality gate is a condition the work has to meet before it can proceed."*
- **software bill of materials**（软件物料清单）：记录某个发布版本包含哪些组件，并与构建溯源和制品摘要一起保存。 — *"A software bill of materials records the components"*
