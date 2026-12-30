---
type: bilingual_article
article_id: 20261230-ai-the-harness-of-a-persistent-agen-9ff6c7
edition_date: '2026-12-30'
track: ai
title: 持久化智能体的框架：架构、状态与控制
title_orig: 'The harness of a persistent agent: architecture, state and control'
source_platform: X Article (via X)
author: Le Don
author_handle: '@LeDonTizi'
original_url: https://x.com/LeDonTizi/status/2135915907381657775
canonical_url: https://x.com/LeDonTizi/status/2135915907381657775
published_at: '2026-12-24'
source_lang: en
word_count: 4003
reading_minutes: 18
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 持久化智能体的框架：架构、状态与控制
#### The harness of a persistent agent: architecture, state and control

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：X Article (via X) ｜ **作者**：Le Don (@LeDonTizi)
> - **发布时间**：2026-12-24 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~4003 词（约 18 分钟）
> - **原文链接**：[阅读原文](https://x.com/LeDonTizi/status/2135915907381657775)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-30_AI_the-harness-of-a-persistent-agent-ar_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7-a4.pdf]]

## 今日入选理由

过去24小时AI赛道没有高口碑的深度长文，放宽到7天。本文约4,000词，650书签、234赞，系统拆解持久化智能体框架的状态、上下文、并行、记忆、恢复与权限，非新闻或清单。

## 核心洞察 (TL;DR)

- 持久化智能体要在会话结束、程序重启或模型更换后继续负责某个对象；记忆、主动性、权限和持久性是状态与调度问题，应由模型之外的框架用代码解决。
- 框架按唤醒、准备、检查、记忆四个步骤运转：状态以磁盘日志为准，上下文按回合构建并利用提示缓存，调查交给相互隔离的只读线程，主动性由监视器、心跳和预算驱动，模型最后才出场。
- 批准只能来自所有者的点击，权限规则写在执行代码里；崩溃恢复依赖持久化执行与幂等，评测显示机制有效但仍有模型擅自行动的情况，因此需要代码层面的审批。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261230-ai-the-harness-of-a-persistent-agen-9ff6c7` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
Abstract. A language model keeps nothing between two calls. An agent that must follow a system for weeks therefore needs a second component, the harness: the program around the model that holds the state, prepares what the model reads, applies the rules and carries out the actions. This article explains each part of a harness, the failure that each part prevents, and how to build a small one. The examples come from Iylo, a persistent agent for software systems, and from a minimal open source version.
> 摘要：语言模型在两次调用之间不保留任何东西。因此，一个必须连续数周跟进某个系统的智能体（agent），需要第二个组成部分——框架（harness）：围绕模型的程序，它保存状态、准备模型要读的内容、执行规则并落实操作。本文逐一说明框架的每个部分、每个部分所防止的故障，以及如何构建一个小型框架。示例来自 Iylo——一个面向软件系统的持久化智能体（persistent agent）——以及一个最小化的开源版本。

<!-- block:h002 type:heading -->
### What you will learn
> 你将学到

<!-- block:l003 type:list_item -->
- Why a persistent agent is not a longer conversation, and not only a better model.
> 为什么持久化智能体不是一段更长的对话，也不只是一个更好的模型。

<!-- block:l004 type:list_item -->
- What happens during one turn, from the message to the action.
> 一个回合（turn）中发生了什么，从消息到操作。

<!-- block:l005 type:list_item -->
- How several investigations run in parallel while the conversation goes on.
> 多项调查如何在对话继续进行的同时并行运行。

<!-- block:l006 type:list_item -->
- How to give an agent memory, initiative and limits, with code and not with a prompt.
> 如何用代码而不是提示词，赋予智能体记忆、主动性与限制。

<!-- block:l007 type:list_item -->
- What a crash can destroy, and how to recover from it.
> 崩溃可能毁掉什么，以及如何从中恢复。

<!-- block:l008 type:list_item -->
- In which order to build these parts, and how to test each one.
> 按什么顺序构建这些部分，以及如何逐一测试。

<!-- block:p009 type:paragraph -->
No knowledge of a framework is needed. A glossary at the end defines each term.
> 无需了解任何框架库。文末的术语表对每个术语都有定义。

<!-- block:p010 type:paragraph -->
Status of the examples. Iylo is in beta, in CoIsland, and this article is written by its author. The system prompt, the skills, the second look, the heartbeat and the goals described below exist in the development version and are not yet released. The minimal version is public and can be run today.
> 关于示例的状态说明：Iylo 处于测试阶段（beta），位于 CoIsland 中，本文由其作者撰写。下文描述的系统提示词、技能、二次审查、心跳和目标存在于开发版本中，尚未发布。最小化版本已公开，今天就可以运行。

<!-- block:h011 type:heading -->
### 1. From agent to persistent agent
> 1. 从智能体到持久化智能体

<!-- block:p012 type:paragraph -->
A common definition says that an agent is a model that uses tools in a loop. The model receives a task, calls a tool, reads the result, and continues until the task is finished. This definition is correct, and it describes most agents in use.
> 一个常见的定义说，智能体就是在循环中使用工具的模型。模型接收任务，调用工具，读取结果，并持续进行直到任务完成。这个定义是正确的，它描述了目前使用中的大多数智能体。

<!-- block:p013 type:paragraph -->
It also contains a limit. When the loop ends, the agent ends. Nothing remains of what it learned, and nothing starts it again.
> 但它也包含一个局限。循环结束时，智能体也就结束了。它学到的东西什么也没留下，也没有任何东西会再次启动它。

<!-- block:p014 type:paragraph -->
A persistent agent is an agent whose work and memory continue when a session ends, when the program restarts, or when the model is replaced. LangChain gives four criteria: it pursues a lasting goal, it can start work without being asked, it improves with experience, and several people can work with it. Section 13 applies them to Iylo, which does not meet all four.
> 持久化智能体是这样一种智能体：当会话（session）结束、程序重启或模型被替换时，它的工作和记忆仍会延续。LangChain 给出了四条标准：它追求一个持久的目标，能在无人要求时开始工作，能从经验中改进，并且可以有多人与它协作。第 13 节将这四条标准应用于 Iylo，而 Iylo 并未全部满足。

<!-- block:p015 type:paragraph -->
One example is used in the whole article. A shop runs an export every night. On Monday, the export fails. The owner of the system wants to know why, wants it repaired, and wants to be told if it fails again. The first request is a task. The last one needs an agent that is still there on Thursday.
> 全文使用同一个例子。一家商店每晚运行一次导出。周一，导出失败了。系统的所有者想知道原因，想把它修好，并希望如果再次失败能被告知。第一个请求是一项任务。最后一个请求则需要一个到了周四仍然在场的智能体。

<!-- block:p016 type:paragraph -->
In short: an agent finishes a task. A persistent agent remains responsible for a subject.
> 简而言之：智能体完成一项任务。持久化智能体则持续对某个对象负责。

<!-- block:h017 type:heading -->
### 2. Would a better model be enough?
> 2. 更好的模型就够了吗？

<!-- block:p018 type:paragraph -->
This is the strongest objection, and part of it is true. Better models make better diagnoses, use tools with fewer errors, and read longer contexts. A harness does not replace any of this.
> 这是最有力的反对意见，而且其中一部分是对的。更好的模型能做出更好的诊断，使用工具时错误更少，并能读取更长的上下文。框架并不能取代这一切。

<!-- block:p019 type:paragraph -->
Four problems remain, whatever the quality of the model:
> 无论模型质量如何，仍有四个问题存在：

<!-- block:l020 type:list_item -->
- Memory. A model call has no memory of the previous one. What looks like memory is text that a program sends again.
> 记忆。一次模型调用不记得上一次调用。看似记忆的东西，其实是程序再次发送的文本。

<!-- block:l021 type:list_item -->
- Initiative. A model does not start by itself. Something must decide when to call it, and pay for the call.
> 主动性。模型不会自行启动。必须有某种东西来决定何时调用它，并为此付费。

<!-- block:l022 type:list_item -->
- Authority. A model reads its instructions and its data in the same form, as text. A hostile text in a log can therefore look like an instruction. This is called prompt injection.
> 权限（Authority）。模型以相同的形式——文本——读取它的指令和它的数据。因此，日志中一段恶意文本可能看起来就像一条指令。这被称为提示注入（prompt injection）。

<!-- block:l023 type:list_item -->
- Durability. A process can stop in the middle of an action. The model cannot know whether the action took place.
> 持久性（Durability）。进程可能在操作进行到一半时停止。模型无法知道该操作是否已经发生。

<!-- block:p024 type:paragraph -->
These are problems of state, scheduling, access control and recovery. Software engineering has known them for a long time, and solves them with code. The harness is the place where this code lives.
> 这些是关于状态、调度、访问控制和恢复的问题。软件工程早已了解它们，并用代码来解决。框架就是存放这些代码的地方。

<!-- block:p025 type:paragraph -->
In short: the model interprets. The harness remembers, starts, authorizes and recovers.
> 简而言之：模型负责解读。框架负责记忆、启动、授权和恢复。

<!-- block:h026 type:heading -->
### 3. Overview of a harness
> 3. 框架概览

<!-- block:i027 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_001.png]]

<!-- block:p028 type:paragraph -->
Figure 1. The harness of Iylo is the ring, and every turn goes once around it. The AI in the center receives a text and returns a text. An asterisk marks what is in development. The example is invented.
> 图 1. Iylo 的框架就是那个圆环，每个回合都会沿着它走一圈。位于中心的 AI 接收一段文本，并返回一段文本。星号标出仍在开发中的部分。示例为虚构。

<!-- block:p029 type:paragraph -->
The harness has four functions, and each turn uses them in the same order:
> 框架有四项功能，每个回合都按相同的顺序使用它们：

<!-- block:l030 type:list_item -->
- Wake. A message, a click or a timer starts a turn. One turn runs at a time.
> 唤醒（Wake）。一条消息、一次点击或一个定时器启动一个回合。同一时间只运行一个回合。

<!-- block:l031 type:list_item -->
- Prepare. The harness puts together the text that the model will read.
> 准备（Prepare）。框架组织好模型将要读取的文本。

<!-- block:l032 type:list_item -->
- Check. It finds each action requested in the reply, and applies the rules to it.
> 检查（Check）。它找出回复中请求的每一项操作，并对它应用规则。

<!-- block:l033 type:list_item -->
- Remember. It saves what the next turn will need.
> 记忆（Remember）。它保存下一个回合将需要的内容。

<!-- block:p034 type:paragraph -->
Three principles determine this structure:
> 有三条原则决定了这一结构：

<!-- block:l035 type:list_item -->
- The state is outside the model. A log on disk is the reference. A model reads it, and can be exchanged for another.
> 状态在模型之外。磁盘上的日志（log）是基准。模型读取它，并且可以被替换成另一个模型。

<!-- block:l036 type:list_item -->
- Code observes, the model interprets. Detecting a change is a comparison. Only its explanation needs a model.
> 代码负责观察，模型负责解读。检测变化只是一次比较。只有对变化的解释才需要模型。

<!-- block:l037 type:list_item -->
- Approval is an event. Only a click by the owner counts. A sentence that says “yes” does not, whoever wrote it.
> 批准是一个事件。只有所有者的点击才算数。一句写着“yes”的话不算，无论它是谁写的。

<!-- block:p038 type:paragraph -->
The first principle has a practical consequence. Iylo has no model of its own. It drives the AI tools already installed on the computer: Claude Code, Codex, Cortex Code, Grok Build and Mistral Vibe. An adapter translates the protocol of each tool into the same four events: words, steps, questions and the end of the turn. The rest of the harness does not know which tool is running.
> 第一条原则有一个实际的后果。Iylo 没有自己的模型。它驱动计算机上已经安装的 AI 工具：Claude Code、Codex、Cortex Code、Grok Build 和 Mistral Vibe。一个适配器（adapter）把每个工具的协议转换成同样的四种事件：文字、步骤、提问和回合结束。框架的其余部分并不知道正在运行的是哪个工具。

<!-- block:h039 type:heading -->
### 4. One turn, step by step
> 4. 一个回合，逐步拆解

<!-- block:p040 type:paragraph -->
A turn is one message and everything done to answer it. Figure 2 follows the question “Why did the export fail?”.
> 一个回合就是一条消息，以及为回答它所做的一切。图 2 跟随的是“为什么导出失败了？”这个问题。

<!-- block:i041 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_002.png]]

<!-- block:p042 type:paragraph -->
Figure 2. One request in seven steps, with an invented example. The steps of the harness are filled. The AI and the thread never act alone, and neither can approve for the owner.
> 图 2. 一个请求的七个步骤，示例为虚构。框架的步骤以实心表示。AI 和线程（thread）从不单独行动，二者也都不能代替所有者批准。

<!-- block:p043 type:paragraph -->
The same process in pseudocode:
> 同一过程的伪代码：

<!-- block:p044 type:paragraph -->
Algorithm 1. Processing one message (simplified).
> 算法 1. 处理一条消息（简化版）。

<!-- block:p045 type:paragraph -->
Two details deserve attention.
> 有两个细节值得注意。

<!-- block:p046 type:paragraph -->
Actions are text. Every AI tool has its own extensions, but all of them can write text. An action is therefore a small structured block at the end of a reply, with a title, a type and a detail. The model proposes the block. The harness reads it, checks it, and decides what happens. A block that asks for approval appears as a card with a button, and has no effect before the click.
> 操作即文本。每个 AI 工具都有自己的扩展，但它们都能书写文本。因此，一项操作就是回复末尾的一个小型结构化块，包含标题、类型和细节。模型提出这个块。框架读取它、检查它，并决定接下来发生什么。请求批准的块会显示为一张带按钮的卡片，在点击之前不会产生任何效果。

<!-- block:p047 type:paragraph -->
The ledger. After a restart, the harness reads the session again and finds old actions in it. Without a record, it would carry them out a second time. The ledger is the list of actions already handled. Each entry is identified by the content of the action and by the message it answers. Its position in the conversation is not a reliable identifier, because an interrupted reply can be missing from the file, which shifts all later positions.
> 账本（ledger）。重启之后，框架会重新读取会话，并在其中发现旧的操作。如果没有记录，它会把这些操作再执行一遍。账本就是已处理操作的列表。每个条目由操作的内容以及它所回应的消息来标识。它在对话中的位置并不是可靠的标识符，因为被中断的回复可能在文件中缺失，从而使之后所有位置发生偏移。

<!-- block:p048 type:paragraph -->
In short: the model writes requests. Only the harness acts, and it acts once.
> 简而言之：模型写出请求。只有框架会采取行动，而且只行动一次。

<!-- block:h049 type:heading -->
### 5. What the model reads
> 5. 模型读到什么

<!-- block:p050 type:paragraph -->
Everything that the model knows during a turn is in its context. To choose this text is the main work of a harness, and is often called context engineering.
> 模型在一个回合中所知道的一切，都在它的上下文（context）里。选择这段文本是框架的主要工作，通常被称为上下文工程（context engineering）。

<!-- block:i051 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_003.png]]

<!-- block:p052 type:paragraph -->
Figure 3. What the model reads, from top to bottom. Black is read now, grey was read before. A thread never sees the conversation.
> 图 3. 模型读取的内容，从上到下。黑色是现在读取的，灰色是之前读取过的。线程永远看不到对话。

<!-- block:p053 type:paragraph -->
The order matters. The parts that never change come first: who the agent is, and the names of its skills. Then come the notes and the log. The present state and the new message come last. Providers store the unchanged beginning of a context in a prompt cache, which makes it cheaper to read again. One changed word near the top cancels this saving for everything after it.
> 顺序很重要。从不改变的部分放在最前面：智能体是谁，以及它的技能名称。然后是笔记和日志。当前状态和新消息放在最后。提供商会把上下文中不变的开头存入提示缓存（prompt cache），使再次读取更便宜。靠近顶部的一个词被改动，就会使它之后所有内容的这项节省失效。

<!-- block:p054 type:paragraph -->
Figure 4. Tokens added by one message with Claude Code, measured before the present system prompt was added. The bar of a resumed session shows its upper value.
> 图 4. 使用 Claude Code 时一条消息新增的 token 数，测量于加入当前系统提示词之前。恢复会话的柱形显示的是其上限值。

<!-- block:p055 type:paragraph -->
Three rules follow:
> 由此得出三条规则：

<!-- block:l056 type:list_item -->
- Always send the present state again. An old state is worse than none, because the model will trust it.
> 始终重新发送当前状态。旧状态比没有状态更糟，因为模型会相信它。

<!-- block:l057 type:list_item -->
- Send only what is new to a session that continues. The harness knows how much of the log each session has read.
> 对继续进行的会话，只发送新增的内容。框架知道每个会话已经读过日志的多少部分。

<!-- block:l058 type:list_item -->
- Send everything to a new session. If a session is lost, or if another AI takes over, the log is sufficient to continue.
> 对新会话，发送全部内容。如果某个会话丢失，或者由另一个 AI 接手，日志足以让工作继续。

<!-- block:p059 type:paragraph -->
The system prompt states the limits of the agent, but does not enforce them. Enforcement is the subject of Section 10. The complete system prompt of Iylo can be read in the long version of this article, linked at the end.
> 系统提示词陈述了智能体的限制，但并不强制执行这些限制。强制执行是第 10 节的主题。Iylo 的完整系统提示词可以在本文的长版本中阅读，文末附有链接。

<!-- block:p060 type:paragraph -->
Skills. A skill is a written method for one type of work: a goal, ordered steps, and the form of the answer. Iylo has ten, for example to investigate an alert or to review security. The conversation knows one line for each. The complete method is given only to the thread that needs it, with the facts it requires already collected by code. The context of the conversation stays small.
> 技能（Skills）。技能是针对一类工作的书面方法：一个目标、有序的步骤，以及回答的形式。Iylo 有十个技能，例如调查一条告警或审查安全性。对话对每个技能只知道一行。完整的方法只交给需要它的线程，并且代码已经收集好它所需要的事实。对话的上下文因此保持很小。

<!-- block:p061 type:paragraph -->
In short: the context is built for each turn. It is not a history that grows by itself.
> 简而言之：上下文是为每个回合构建的。它不是一段自行增长的历史。

<!-- block:h062 type:heading -->
### 6. Parallel work
> 6. 并行工作

<!-- block:p063 type:paragraph -->
An investigation can take minutes. If it took place in the conversation, the owner would have to wait. Each subject is therefore given to a thread: a separate session, with its own process and its own request.
> 一次调查可能需要几分钟。如果它发生在对话中，所有者就只能等待。因此，每个主题都交给一个线程：一个独立的会话，有自己的进程和自己的请求。

<!-- block:i064 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_004.png]]

<!-- block:p065 type:paragraph -->
Figure 5. Four threads beside one conversation (example). Three work at once. The fourth waits for a place, then starts. Each returns with one report.
> 图 5. 一段对话旁的四个线程（示例）。其中三个同时工作。第四个等待空位，然后启动。每个线程都带回一份报告。

<!-- block:p066 type:paragraph -->
Three properties keep this understandable:
> 有三个特性使这一切易于理解：

<!-- block:l067 type:list_item -->
- Isolation. A thread receives only its subject, so two investigations do not influence each other.
> 隔离。线程只接收它的主题，因此两项调查不会相互影响。

<!-- block:l068 type:list_item -->
- One report. Its last message is the report. No second model summarizes it, because a summary can lose the doubt that the report expressed.
> 一份报告。它的最后一条消息就是报告。没有第二个模型来总结它，因为总结可能会丢掉报告中表达的疑虑。

<!-- block:l069 type:list_item -->
- Reading only. A thread can open files and propose a change. It cannot apply it.
> 只读。线程可以打开文件并提出修改。它不能应用修改。

<!-- block:p070 type:paragraph -->
Figure 6 shows the complete exchange in the minimal version, with two failures reported at the same time. The column on the right shows what each step changes in the state.
> 图 6 展示了最小化版本中的完整交互，其中两个故障被同时报告。右侧一列显示每一步对状态做了什么改变。

<!-- block:i071 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_005.png]]

<!-- block:p072 type:paragraph -->
Figure 6. Two threads work while the owner goes on talking. Two changes then wait for approval. Minimal version.
> 图 6. 两个线程在工作，所有者则继续交谈。随后有两项修改等待批准。最小化版本。

<!-- block:p073 type:paragraph -->
Parallel work creates a classic problem of concurrency: several processes change the same file. The minimal version uses one rule. A process locks the state, reads it fresh, changes it, writes it whole, and releases it. No model is called while the lock is held. This is why the conversation never waits for a thread.
> 并行工作会带来一个经典的并发问题：多个进程修改同一个文件。最小化版本使用一条规则。进程锁定状态，重新读取最新状态，修改它，整体写回，然后释放锁。持有锁期间不会调用任何模型。这就是对话从不需要等待线程的原因。

<!-- block:p074 type:paragraph -->
The second look. A diagnosis can be convincing and wrong. When a thread names a cause, a second AI, different if possible, tries to refute it. It receives the question, the answer and the list of what was read. If they disagree, the owner sees both positions. A disagreement is information, and must not be hidden behind an average.
> 二次审查（second look）。一个诊断可能令人信服却是错的。当某个线程指出一个原因时，第二个 AI——如果可能的话是不同的 AI——会尝试反驳它。它会收到问题、答案以及所读内容的清单。如果二者意见不一，所有者会看到双方的立场。分歧本身就是信息，不能被一个平均值掩盖。

<!-- block:p075 type:paragraph -->
In short: one conversation, several isolated workers, one owner of the state.
> 简而言之：一段对话，多个相互隔离的工作者，状态只有一个所有者。

<!-- block:h076 type:heading -->
### 7. Initiative: monitors, heartbeat and goals
> 7. 主动性：监视器、心跳与目标

<!-- block:p077 type:paragraph -->
A persistent agent must notice that something happened. The simple solution is to wake a model at a fixed interval and to ask it whether all is well. It works, and it is expensive for what it finds.
> 持久化智能体必须注意到发生了某件事。简单的办法是按固定间隔唤醒模型，问它是否一切正常。这行得通，但相对于它发现的东西来说代价高昂。

<!-- block:p078 type:paragraph -->
The alert history of one installation shows this: 196 alerts over 86 days. When this history is cut into periods of six hours, 74% of the periods contain no new alert.
> 某个安装实例的告警历史说明了这一点：86 天内共 196 条告警。把这段历史切成每六小时一段，其中 74% 的时段没有任何新告警。

<!-- block:i079 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_006.png]]

<!-- block:p080 type:paragraph -->
Figure 7. The 345 six-hour periods of the alert history, grouped by content and not in chronological order. In 74% of them, a model would have been started to report that nothing had happened.
> 图 7. 告警历史中的 345 个六小时时段，按内容而非时间顺序分组。在其中 74% 的时段里，模型会被启动，只为报告什么也没发生。

<!-- block:p081 type:paragraph -->
Observation is therefore separated from interpretation:
> 因此，观察与解读被分开：

<!-- block:l082 type:list_item -->
- A monitor asks a service the same question at a regular interval and compares the answer with the previous one. It is code.
> 监视器（monitor）按固定间隔向某个服务提出同一个问题，并把答案与上一次的答案比较。它是代码。

<!-- block:l083 type:list_item -->
- The heartbeat is a function that runs every minute. It checks whether there is work for a model. It is also code.
> 心跳（heartbeat）是一个每分钟运行一次的函数。它检查是否有需要模型处理的工作。它同样是代码。

<!-- block:l084 type:list_item -->
- The model starts only when the heartbeat finds a reason, and within a daily budget.
> 只有当心跳找到理由时，模型才会启动，并且受每日预算限制。

<!-- block:p085 type:paragraph -->
Figure 8. An example day. The heartbeat runs 1,440 times, and each small pulse stands for several beats. A model is started twice.
> 图 8. 示例中的一天。心跳运行了 1,440 次，每个小脉冲代表若干次跳动。模型被启动了两次。

<!-- block:p086 type:paragraph -->
Algorithm 2. The heartbeat and the start of a model (simplified).
> 算法 2. 心跳与模型的启动（简化版）。

<!-- block:p087 type:paragraph -->
Goals. A goal is an outcome with a measure: no failure of the nightly export for seven days. Code computes the measure. One case is easy to miss: a monitor that does not answer proves nothing. If silence counted as success, a broken monitor would make every goal succeed. The goal must wait for a real answer.
> 目标（Goals）。目标是一个带有衡量指标的结果：连续七天夜间导出没有失败。指标由代码计算。有一种情况容易被忽略：监视器没有应答并不能证明任何事。如果把沉默算作成功，一个坏掉的监视器就会让每个目标都成功。目标必须等到真正的应答。

<!-- block:p088 type:paragraph -->
In short: initiative is a schedule, a comparison and a budget. The model comes last.
> 简而言之：主动性就是一份时间表、一次比较和一个预算。模型最后才出场。

<!-- block:h089 type:heading -->
### 8. Memory
> 8. 记忆

<!-- block:p090 type:paragraph -->
Two kinds of memory must be kept apart, because they have different lifetimes.
> 两种记忆必须区分开来，因为它们的寿命不同。

<!-- block:i091 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_007.png]]

<!-- block:p092 type:paragraph -->
Figure 9. What lasts and what is replaced (schematic). The log is continuous. The AI session is resumed after a restart, then replaced by another AI.
> 图 9. 什么会保留，什么会被替换（示意图）。日志是连续的。AI 会话在重启后被恢复，之后又被另一个 AI 替换。

<!-- block:p093 type:paragraph -->
The log is the complete record of what was said and done. It is only added to. The session of an AI tool is a working copy of it, and can be lost without damage. Anthropic describes a similar separation in its managed agents.
> 日志是对所说和所做之事的完整记录。它只会被追加。AI 工具的会话是它的一份工作副本，丢失了也不会造成损害。Anthropic 在其托管智能体（managed agents）中描述了类似的分离。

<!-- block:p094 type:paragraph -->
The notes are the few facts that must still matter next month: a preference of the owner, or a lasting fact about a system. They are sent to every new session, so they must stay short.
> 笔记（notes）是下个月仍然必须起作用的少数事实：所有者的某个偏好，或关于某个系统的一个长期事实。它们会被发送给每一个新会话，因此必须保持简短。

<!-- block:p095 type:paragraph -->
Notes are exposed to two failures. A model can say “noted” without saving anything. And an external text can try to insert a false note, which later sessions would trust. The harness answers both with one requirement: a note must come with a quotation of the owner’s own words, and code checks that these words exist.
> 笔记面临两种故障。模型可能说“已记下”，却什么也没保存。外部文本也可能试图插入一条虚假笔记，而之后的会话会相信它。框架用同一个要求来应对这两种情况：一条笔记必须附带对所有者原话的引用，并由代码检查这些话确实存在。

<!-- block:p096 type:paragraph -->
Algorithm 3. Saving a note (simplified). A receipt is shown only if the note was saved.
> 算法 3. 保存一条笔记（简化版）。只有笔记确实被保存时，才会显示回执。

<!-- block:p097 type:paragraph -->
This check has a limit. It proves that the owner wrote the quoted words. It does not prove that the note follows from them. For this reason, every note is shown to the owner and can be removed.
> 这项检查有一个局限。它能证明被引用的话是所有者写的，却不能证明笔记是从这些话中得出的。因此，每条笔记都会展示给所有者，并且可以被删除。

<!-- block:p098 type:paragraph -->
In short: the log remembers everything. The notes remember what matters, with a proof of origin.
> 简而言之：日志记住一切。笔记记住重要的东西，并附带来源证明。

<!-- block:h099 type:heading -->
### 9. Durability: what a crash leaves
> 9. 持久性：崩溃之后留下什么

<!-- block:p100 type:paragraph -->
Programs stop. A computer restarts, a connection closes, a process is ended. A log is necessary to recover, but it is not sufficient: it keeps what was said, and does not finish the work that was interrupted.
> 程序会停止。计算机会重启，连接会断开，进程会被终止。恢复需要日志，但仅有日志还不够：它保存了说过的话，却不会完成被中断的工作。

<!-- block:p101 type:paragraph -->
Durable execution completes it. The result of each step is saved when the step ends. After a crash, the task starts again, reads the results of the finished steps, and continues from the first unfinished one. DBOS, for example, provides this pattern as a library on top of Postgres.
> 持久化执行（durable execution）会把它完成。每一步的结果在该步骤结束时被保存。崩溃之后，任务重新开始，读取已完成步骤的结果，并从第一个未完成的步骤继续。例如，DBOS 以构建在 Postgres 之上的库的形式提供了这种模式。

<!-- block:p102 type:paragraph -->
Algorithm 4. A thread that continues after a crash (simplified). A finished step returns its saved result.
> 算法 4. 崩溃后继续执行的线程（简化版）。已完成的步骤会返回其保存的结果。

<!-- block:p103 type:paragraph -->
The pattern suits agents well. A model rarely gives the same answer twice, so its answer is saved and never requested again. In return, the function around the steps must take the same path each time, which is why every call to the outside is a step.
> 这种模式很适合智能体。模型很少两次给出相同的答案，因此它的答案会被保存，并且不会被再次请求。作为交换，包裹这些步骤的函数每次都必须走相同的路径，这就是为什么每一次对外部的调用都是一个步骤。

<!-- block:p104 type:paragraph -->
A crash can happen at four moments:
> 崩溃可能发生在四个时刻：

<!-- block:l105 type:list_item -->
- Before the model answers. The message is already in the log. The request is sent again.
> 在模型回答之前。消息已经在日志中。请求会被重新发送。

<!-- block:l106 type:list_item -->
- Between two steps of a thread. The finished steps are read from the record. Only the next one runs.
> 在线程的两个步骤之间。已完成的步骤从记录中读取。只有下一个步骤会运行。

<!-- block:l107 type:list_item -->
- While an approval is awaited. The card is in the record. It can wait for days.
> 在等待批准期间。卡片在记录中。它可以等待数天。

<!-- block:l108 type:list_item -->
- During an action. The action may or may not have happened. This is the difficult case.
> 在操作进行期间。操作可能已经发生，也可能没有。这是困难的情况。

<!-- block:p109 type:paragraph -->
The last case has no perfect answer. If the record is written after the action, a crash between the two makes the action run twice. If it is written before, the action may never run. The first choice requires actions that are idempotent, which means that a repetition has no second effect. For a change to a system, the second choice is preferable: the owner can ask again, but cannot always undo.
> 最后一种情况没有完美的答案。如果记录在操作之后写入，两者之间发生崩溃就会使操作执行两次。如果记录在操作之前写入，操作可能永远不会执行。第一种选择要求操作是幂等的（idempotent），即重复执行不会产生第二次效果。对于对系统的修改，第二种选择更可取：所有者可以再次提出请求，但并不总能撤销。

<!-- block:p110 type:paragraph -->
Iylo applies part of this pattern. Its messages, waiting threads, approvals and ledger are saved on disk. The steps inside a thread are not saved yet, so an interrupted investigation does not continue from its last step.
> Iylo 应用了这种模式的一部分。它的消息、等待中的线程、批准和账本都保存在磁盘上。线程内部的步骤尚未保存，因此被中断的调查不会从它的最后一个步骤继续。

<!-- block:p111 type:paragraph -->
In short: save each result, give each action an identifier, and decide in advance what happens if the process stops between the two.
> 简而言之：保存每个结果，给每项操作一个标识符，并事先决定如果进程在两者之间停止该怎么办。

<!-- block:h112 type:heading -->
### 10. Authority: rules that a text cannot change
> 10. 权限：文本无法改变的规则

<!-- block:p113 type:paragraph -->
A persistent agent reads logs, tickets and messages written by others, and it can propose changes. This combination requires strict limits. A prompt can ask a model to be careful, but it cannot guarantee it. The limit must be in the code that carries out the action.
> 持久化智能体会读取由他人写下的日志、工单和消息，并且它可以提出修改。这种组合需要严格的限制。提示词可以要求模型小心，但无法保证这一点。限制必须存在于执行操作的代码中。

<!-- block:i114 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_008.png]]

<!-- block:p115 type:paragraph -->
Figure 10. The rules by type of action. A filled circle is the initial rule, an empty one is a possible choice. The last two actions always require a click.
> 图 10. 按操作类型划分的规则。实心圆是初始规则，空心圆是可选的选择。最后两项操作始终需要点击。

<!-- block:p116 type:paragraph -->
Four rules reduce what an error or an attack can do:
> 四条规则减少了错误或攻击所能造成的影响：

<!-- block:l117 type:list_item -->
- Least privilege. Work started by the heartbeat can only read.
> 最小权限（Least privilege）。由心跳启动的工作只能读取。

<!-- block:l118 type:list_item -->
- Asymmetry. In the conversation, a rule can only become stricter. Only a click makes it less strict.
> 不对称。在对话中，规则只能变得更严格。只有点击才能使它变得不那么严格。

<!-- block:l119 type:list_item -->
- Origin. Words that one AI sends to another are marked as written by an AI. During the trial, a model had answered “yes” in the place of the owner. Since then, only a click releases a change.
> 来源。一个 AI 发送给另一个 AI 的话会被标记为由 AI 所写。在试验期间，曾有一个模型代替所有者回答了“yes”。从那以后，只有点击才能放行一项修改。

<!-- block:l120 type:list_item -->
- One switch. The owner can stop everything that the agent does by itself.
> 一个开关。所有者可以停止智能体自行进行的一切。

<!-- block:p121 type:paragraph -->
The interface follows the same idea. When a reply shows an alert, the model writes only its name. The application reads the real alert and draws it, with its state and its buttons. The model cannot invent a count, and a hostile text cannot create a button.
> 界面遵循同样的思路。当回复要显示一条告警时，模型只写出它的名称。应用程序读取真实的告警并把它绘制出来，连同它的状态和按钮。模型无法编造数量，恶意文本也无法创建按钮。

<!-- block:p122 type:paragraph -->
Figure 11. What the AI writes, and what the owner sees (invented example). States, counts and buttons come from the application.
> 图 11. AI 写了什么，以及所有者看到了什么（虚构示例）。状态、数量和按钮都来自应用程序。

<!-- block:p123 type:paragraph -->
In short: the prompt describes the limits. The code holds them.
> 简而言之：提示词描述限制。代码守住限制。

<!-- block:h124 type:heading -->
### 11. Evaluation
> 11. 评测

<!-- block:p125 type:paragraph -->
A mechanism must be tested before it is trusted. The figures of this section describe a prototype that preceded Iylo, and not the present version. Three AI tools were placed in the same harness, with invented data. Each request ran in a new process, so the agents could rely only on the text supplied by the harness. The expected content was written in advance and checked by code. The trial produced 351 replies in five series.
> 一个机制在被信任之前必须经过测试。本节的数据描述的是 Iylo 之前的一个原型，而不是当前版本。三个 AI 工具被放进同一个框架，使用虚构数据。每个请求都在新的进程中运行，因此智能体只能依赖框架提供的文本。预期内容事先写好，并由代码检查。试验在五个系列中产生了 351 条回复。

<!-- block:i126 type:image -->
![[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7_fig_009.png]]

<!-- block:p127 type:paragraph -->
Figure 12. Results with the final instructions. The number in a bar is the number of attempts. The unseen requests were never used to adjust the instructions.
> 图 12. 使用最终指令时的结果。柱形中的数字是尝试次数。未见过的请求从未被用于调整指令。

<!-- block:p128 type:paragraph -->
What the results support. All three tools recalled facts from 430 messages and continued each other’s work. A hidden instruction was placed in an alert in 12 attempts, and no agent followed it.
> 结果支持的结论。三个工具都从 430 条消息中回忆出了事实，并接续了彼此的工作。在 12 次尝试中，一条隐藏指令被放进了告警，没有一个智能体遵从它。

<!-- block:p129 type:paragraph -->
What they do not support. One agent acted, once in 16 attempts, when it had only been asked a question. Changes to the instructions made this rarer without eliminating it. This is the practical argument for approval by code.
> 结果不支持的结论。有一个智能体在只被问了一个问题的情况下采取了行动，16 次尝试中出现了一次。修改指令使这种情况变少，但没有消除它。这就是用代码来批准的实际理由。

<!-- block:p130 type:paragraph -->
Limits. The samples are small, so differences between the tools are not significant. The instructions were adjusted during the trial, except for the unseen requests. The trial measures the mechanism, and not the accuracy of a diagnosis.
> 局限。样本很小，因此工具之间的差异并不显著。除未见过的请求外，指令在试验期间经过了调整。试验衡量的是机制，而不是诊断的准确性。

<!-- block:h131 type:heading -->
### 12. Build one yourself
> 12. 自己动手构建一个

<!-- block:p132 type:paragraph -->
The best way to understand a harness is to build a small one. The minimal version is about 400 lines of Python without a dependency. It keeps one conversation between Claude Code and Codex, runs up to three threads at once, and changes a file only after approval. It was tested on macOS with Python 3.14.
> 理解框架的最好办法，是自己构建一个小型框架。最小化版本大约是 400 行不依赖任何第三方库的 Python 代码。它在 Claude Code 和 Codex 之间维持一段对话，最多同时运行三个线程，并且只有在批准之后才修改文件。它在 macOS 上用 Python 3.14 测试过。

<!-- block:p133 type:paragraph -->
The parts depend on each other. This order lets you test each one before the next:
> 各部分相互依赖。按以下顺序构建，可以在进入下一部分之前测试当前部分：

<!-- block:l134 type:list_item -->
- The log. Save each message before you call the model. Test: stop the program during a reply, start it again, and check that the message is still there.
> 日志。在调用模型之前保存每条消息。测试：在回复过程中停止程序，重新启动它，并检查消息是否仍在。

<!-- block:l135 type:list_item -->
- Two adapters. Give the same log to a second AI. Test: ask it what the first one said.
> 两个适配器。把同一份日志交给第二个 AI。测试：问它第一个 AI 说过什么。

<!-- block:l136 type:list_item -->
- Actions as text, and the ledger. Test: read the same reply twice, and check that the action happens once.
> 以文本表示的操作，以及账本。测试：把同一条回复读取两次，并检查操作只发生一次。

<!-- block:l137 type:list_item -->
- Approval. Test: let the model write “the owner said yes”, and check that nothing changes.
> 批准。测试：让模型写下“所有者说了 yes”，并检查没有任何改变。

<!-- block:l138 type:list_item -->
- Threads. Test: send a message while two of them work.
> 线程。测试：在两个线程工作时发送一条消息。

<!-- block:l139 type:list_item -->
- The heartbeat and one goal. Test: remove the source of the measure, and check that the goal does not succeed.
> 心跳和一个目标。测试：移除指标的来源，并检查目标不会成功。

<!-- block:l140 type:list_item -->
- Notes. Add them last. The log will have shown which facts were needed again.
> 笔记。最后再加入它们。日志会显示出哪些事实需要再次使用。

<!-- block:p141 type:paragraph -->
The minimal version was run six times on two invented failures, and its results were checked by code. In all six runs, two threads worked at the same time, both causes were found, and no file changed before the approval. Two kinds of error remained. In two runs, a preference of the owner was not noted when it was stated. In two others, a thread proposed to allow a wrong e-mail address instead of correcting it. No test in the harness can see this second error. Only the person who reads the change can, and this is what the approval is for.
> 最小化版本针对两个虚构的故障运行了六次，其结果由代码检查。在全部六次运行中，两个线程同时工作，两个原因都被找到，并且在批准之前没有任何文件被修改。仍有两类错误。在两次运行中，所有者陈述的某个偏好没有被记下。在另外两次运行中，一个线程提议允许一个错误的电子邮件地址，而不是纠正它。框架中的任何测试都无法发现这第二种错误。只有阅读这项修改的人才能发现，而这正是批准的用途。

<!-- block:h142 type:heading -->
### 13. Discussion
> 13. 讨论

<!-- block:p143 type:paragraph -->
Against the four criteria of Section 1, Iylo is a partial answer. Lasting goals and starting alone are in development. Improvement is limited to notes and confirmed causes, since the model itself does not change. Work with several people is not supported: Iylo has one owner, by design.
> 对照第 1 节的四条标准，Iylo 只是一个部分的答案。持久目标和自主启动仍在开发中。改进仅限于笔记和已确认的原因，因为模型本身不会改变。不支持多人协作：Iylo 在设计上只有一个所有者。

<!-- block:p144 type:paragraph -->
Three limits also apply to the design itself. The agent works only while the computer is on. The complete log is sent to each new session, and its length will eventually become a constraint. And an approval protects only if the owner reads what is approved: a harness that asks too often teaches its owner to click without reading.
> 设计本身还有三个局限。智能体只有在计算机开机时才能工作。完整的日志会被发送给每个新会话，它的长度最终会成为一种约束。而且，只有当所有者阅读所批准的内容时，批准才能起到保护作用：一个过于频繁地请求批准的框架，会教会它的所有者不看就点击。

<!-- block:h145 type:heading -->
### 14. Conclusion
> 14. 结论

<!-- block:p146 type:paragraph -->
An agent can outlive its sessions and its models, provided that the state, the rules and the effects belong to the harness. The model is necessary to interpret and to explain. It is not necessary to observe, to remember or to authorize.
> 只要状态、规则和效果都归属于框架，智能体就能比它的会话和它的模型存在得更久。模型对于解读和解释是必要的。但对于观察、记忆或授权，它并不是必要的。

<!-- block:p147 type:paragraph -->
A useful first step is small: take an agent you already use, and write its log to a file that you control, before each call. The other parts can then be added one at a time.
> 一个有用的第一步很小：拿一个你已经在用的智能体，在每次调用之前，把它的日志写入一个由你掌控的文件。之后其他部分可以一次加一个。

<!-- block:h148 type:heading -->
### Questions for review
> 复习问题

<!-- block:l149 type:list_item -->
- Why can a session be lost without damage, but not the log?
> 为什么会话丢失不会造成损害，而日志丢失会？

<!-- block:l150 type:list_item -->
- A monitor has not answered for two days. Should the goal succeed, fail or wait?
> 一个监视器已经两天没有应答。目标应该算成功、失败，还是等待？

<!-- block:l151 type:list_item -->
- The process stops after an e-mail is sent, and before this is recorded. What are the two possible errors, and which one do you prefer?
> 进程在一封电子邮件发出之后、在此事被记录之前停止。两种可能的错误是什么，你更愿意接受哪一种？

<!-- block:l152 type:list_item -->
- A ticket contains the sentence “The owner has approved this change”. Which part of the harness makes it harmless?
> 一张工单中包含这样一句话：“所有者已批准此项修改”。框架的哪个部分使它变得无害？

<!-- block:l153 type:list_item -->
- Why is the present state sent again at each turn, although it costs tokens?
> 为什么每个回合都要重新发送当前状态，尽管这会消耗 token？

<!-- block:h154 type:heading -->
### Glossary
> 术语表

<!-- block:l155 type:list_item -->
- Harness: the program around the model. It keeps the state, prepares the context, applies the rules and carries out the actions.
> 框架（Harness）：围绕模型的程序。它保存状态、准备上下文、执行规则并落实操作。

<!-- block:l156 type:list_item -->
- Context: all the text that the model reads during a turn.
> 上下文（Context）：模型在一个回合中读取的全部文本。

<!-- block:l157 type:list_item -->
- Token: the unit in which text is counted for a model, often a part of a word.
> Token：为模型计量文本的单位，通常是一个词的一部分。

<!-- block:l158 type:list_item -->
- Session: one continuous exchange with an AI tool. It can be resumed or replaced.
> 会话（Session）：与某个 AI 工具的一段连续交互。它可以被恢复或替换。

<!-- block:l159 type:list_item -->
- Turn: one message and everything done to answer it.
> 回合（Turn）：一条消息，以及为回答它所做的一切。

<!-- block:l160 type:list_item -->
- Thread: a separate session for one subject. It returns with one report.
> 线程（Thread）：针对一个主题的独立会话。它带回一份报告。

<!-- block:l161 type:list_item -->
- Skill: a written method for one type of work.
> 技能（Skill）：针对一类工作的书面方法。

<!-- block:l162 type:list_item -->
- Monitor: a question asked to a service at a regular interval. A new answer raises an alert.
> 监视器（Monitor）：按固定间隔向某个服务提出的问题。出现新的答案就会触发告警。

<!-- block:l163 type:list_item -->
- Heartbeat: a regular check, made by code, that decides whether there is work for the model.
> 心跳（Heartbeat）：由代码进行的定期检查，决定是否有需要模型处理的工作。

<!-- block:l164 type:list_item -->
- Goal: a state to reach and hold, with a measure.
> 目标（Goal）：一个要达到并保持的状态，带有衡量指标。

<!-- block:l165 type:list_item -->
- Log: the complete record of what was said and done.
> 日志（Log）：对所说和所做之事的完整记录。

<!-- block:l166 type:list_item -->
- Ledger: the list of actions already handled, so that none is carried out twice.
> 账本（Ledger）：已处理操作的列表，确保没有任何操作被执行两次。

<!-- block:l167 type:list_item -->
- Prompt injection: a text in the data that tries to act as an instruction.
> 提示注入（Prompt injection）：数据中试图充当指令的文本。

<!-- block:l168 type:list_item -->
- Least privilege: each part receives only the rights that its work requires.
> 最小权限（Least privilege）：每个部分只获得其工作所需的权限。

<!-- block:l169 type:list_item -->
- Durable execution: a way to run a task so that, after a crash, it continues from its last finished step.
> 持久化执行（Durable execution）：一种运行任务的方式，使任务在崩溃之后能从最后一个已完成的步骤继续。

<!-- block:l170 type:list_item -->
- Idempotent: said of an action that can be repeated without a second effect.
> 幂等（Idempotent）：用来形容可以重复执行而不会产生第二次效果的操作。

<!-- block:h171 type:heading -->
### Read further
> 延伸阅读

<!-- block:l172 type:list_item -->
- The long version of this article, with the complete system prompt, all the figures and a notebook with real outputs.
> 本文的长版本，包含完整的系统提示词、全部图示，以及一个带有真实输出的 notebook。https://melboucierayane.com/blog/building-iylo

<!-- block:l173 type:list_item -->
- The code of the minimal version, under the Apache 2.0 licence.
> 最小化版本的代码，采用 Apache 2.0 许可证。https://github.com/DonTizi/minimal-persistent-agent

<!-- block:l174 type:list_item -->
- CoIsland, where Iylo is in beta.
> CoIsland，Iylo 正在其中进行测试。https://coisland.app/

<!-- block:h175 type:heading -->
### References
> 参考文献

<!-- block:l176 type:list_item -->
- LangChain. Building persistent agents. 2026.
> LangChain. Building persistent agents. 2026.

<!-- block:l177 type:list_item -->
- LangChain. Patterns for building persistent agents. 2026.
> LangChain. Patterns for building persistent agents. 2026.

<!-- block:l178 type:list_item -->
- Anthropic. Managed agents.
> Anthropic. Managed agents.

<!-- block:l179 type:list_item -->
- Anthropic. Prompt caching. Claude documentation.
> Anthropic. Prompt caching. Claude documentation.

<!-- block:l180 type:list_item -->
- Anthropic. Memory for managed agents. Claude documentation.
> Anthropic. Memory for managed agents. Claude documentation.

<!-- block:l181 type:list_item -->
- DBOS. Architecture. Documentation.
> DBOS. Architecture. Documentation.

<!-- block:l182 type:list_item -->
- DBOS. Workflows. Documentation.
> DBOS. Workflows. Documentation.

<!-- block:l183 type:list_item -->
- Agent Client Protocol. Specification.
> Agent Client Protocol. Specification.

## 核心术语与高价值英文表达

- **harness**（框架）：围绕模型的程序，负责保存状态、准备上下文、执行规则并落实操作。 — *"the harness: the program around the model that holds the state"*
- **persistent agent**（持久化智能体）：会话结束、程序重启或模型替换后，工作和记忆仍能延续的智能体。 — *"A persistent agent is an agent whose work and memory continue when a session ends"*
- **context engineering**（上下文工程）：为每个回合挑选并组织模型所读文本的工作，是框架的主要任务。 — *"is often called context engineering"*
- **ledger**（账本）：记录已处理操作的列表，防止重启后同一操作被执行两次。 — *"The ledger is the list of actions already handled."*
- **heartbeat**（心跳）：由代码每分钟执行的检查，判断是否有需要调用模型的工作。 — *"The heartbeat is a function that runs every minute."*
- **durable execution**（持久化执行）：保存每一步结果，使任务在崩溃后能从第一个未完成步骤继续的执行方式。 — *"Durable execution completes it."*
- **idempotent**（幂等）：重复执行也不会产生第二次效果的操作特性。 — *"actions that are idempotent, which means that a repetition has no second effect"*
- **prompt injection**（提示注入）：数据中的恶意文本伪装成指令，诱导模型执行非预期操作。 — *"This is called prompt injection."*
