---
type: bilingual_article
article_id: 20261227-ai-the-whole-design-of-a-persistent-0bde6d
edition_date: '2026-12-27'
track: ai
title: 持久化智能体的完整设计：以 Claude Duet、Dots 或 Muse 为例
title_orig: The whole design of a persistent agent like Claude Duet, Dots or Muse
source_platform: X Article (via X)
author: Le Don
author_handle: '@LeDonTizi'
original_url: https://x.com/LeDonTizi/status/2136875705434530143
canonical_url: https://x.com/LeDonTizi/status/2136875705434530143
published_at: '2026-12-26'
source_lang: en
word_count: 5347
reading_minutes: 24
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 持久化智能体的完整设计：以 Claude Duet、Dots 或 Muse 为例
#### The whole design of a persistent agent like Claude Duet, Dots or Muse

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：X Article (via X) ｜ **作者**：Le Don (@LeDonTizi)
> - **发布时间**：2026-12-26 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~5347 词（约 24 分钟）
> - **原文链接**：[阅读原文](https://x.com/LeDonTizi/status/2136875705434530143)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-27_AI_the-whole-design-of-a-persistent-age_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261227-ai-the-whole-design-of-a-persistent-0bde6d-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261227-ai-the-whole-design-of-a-persistent-0bde6d-a4.pdf]]

## 今日入选理由

过去24小时内书签最高的达标AI长文：约5,347词，417书签、156赞，系统讲持久化智能体的36个机制，覆盖状态、上下文、恢复、权限与评测，不是新闻或发布稿。

## 核心洞察 (TL;DR)

- 持久化智能体由模型、框架和运行时组成。模型无状态，因此状态必须放在进程之外：只追加日志、原子替换的状态文件，以及短运行而不是长期守护进程。
- 可靠性来自数据库和分布式系统里的老机制：启动时恢复、把模型输出当作不可信输入、幂等效果、收件箱与发件箱，以及用故障注入验证崩溃测试本身。
- 自主性要有事先写好的边界：目标写成可判定的谓词，检测由确定性代码完成，无人值守运行有滑动窗口预算，批准与内容绑定，自主权只按预先定义的发布标准授予。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261227-ai-the-whole-design-of-a-persistent-0bde6d` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
Claude Duet, Dots and Muse keep working after you close the app. A language model cannot do that alone: inference is stateless, and between two calls the model keeps nothing. This article describes the system around the model that makes an agent persistent, as 36 mechanisms. For each one: the failure it prevents, how it works, who already uses it, and the invariant to keep.
> Claude Duet、Dots 和 Muse 在你关闭应用之后仍会继续工作。语言模型单靠自身做不到这一点：推理（inference）是无状态的，两次调用之间，模型什么都不保留。本文把模型周围那个让智能体（agent）得以持续存在的系统，描述为 36 个机制。对每一个机制，都会说明：它防止哪种失败、它如何工作、谁已经在使用它，以及应当守住的不变量（invariant）。

<!-- block:p002 type:paragraph -->
I spent the last two to three months building and testing persistent agents, and I wrote down what I learned as a free course. This is the condensed and more technical version.
> 过去两到三个月，我一直在构建和测试持久化智能体（persistent agents），并把所学写成了一门免费课程。本文是它的浓缩版，也更偏技术。

<!-- block:p003 type:paragraph -->
I don’t know how Duet, Dots and Muse are built inside. This is a reference design for that class of agent, and not a description of theirs. Most of the mechanisms are older than language models: they come from databases, operating systems and distributed systems. Where LangChain, Anthropic, OpenAI, Letta, Temporal, Stripe or others have built or explained one of them well, I link to their work. The drawings follow one running case, an agent that watches a nightly export job. The text is general.
> 我不知道 Duet、Dots 和 Muse 内部是如何构建的。本文是这一类智能体的参考设计，而不是对它们实现的描述。这些机制大多比语言模型更古老：它们来自数据库、操作系统和分布式系统。凡是 LangChain、Anthropic、OpenAI、Letta、Temporal、Stripe 或其他方已经很好地构建或解释过其中某个机制的地方，我都会链接到他们的工作。插图围绕一个贯穿始终的案例展开：一个监视夜间导出任务的智能体。正文则是通用的。

<!-- block:h004 type:heading -->
### Definitions and failure model
> 定义与失败模型

<!-- block:p005 type:paragraph -->
A persistent agent is a system that pursues goals across many separate runs, with state that outlives each process. It has three parts. The model maps a context to a text. The harness is the deterministic program that builds the context, validates the output and executes actions. The runtime provides the process, the disk and the clock.
> 持久化智能体是一个跨越多次独立运行追求目标的系统，其状态（state）比每一个进程都存活得更久。它由三部分组成。模型把上下文（context）映射为文本。框架（harness）是确定性的程序，负责构建上下文、校验输出并执行动作。运行时（runtime）提供进程、磁盘和时钟。

<!-- block:p006 type:paragraph -->
The design assumes five things. A process can stop at any instruction, without running its cleanup code. A write is durable only after the disk has confirmed it. A message can arrive twice, or its confirmation can be lost. Two processes can run at the same time. And the output of the model is untrusted input: it can be wrong, badly formed, or influenced by text that an attacker wrote.
> 该设计假设五件事。进程可能在任何一条指令处停止，而不执行其清理代码。一次写入只有在磁盘确认之后才是持久的。一条消息可能到达两次，或者它的确认可能丢失。两个进程可能同时运行。并且，模型的输出是不可信输入：它可能是错的、格式不良，或者受到攻击者所写文本的影响。

<!-- block:h007 type:heading -->
#### The control loop
> 控制循环

<!-- block:p008 type:paragraph -->
An agent needs two entry points, a message and a timer, and both must work on the same state.
> 智能体需要两个入口，一个是消息，一个是定时器，而且两者必须作用于同一份状态。

<!-- block:i009 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_001.png]]
*Animated drawing, final frame: an isometric view of the agent’s surroundings, labeled You, The clock, Thread, Second reader, Your phone, The shop’s files, and The state file. Caption: “07:40: your yes.”*
> 动画图，最后一帧：智能体周围环境的等距视图，标注为 You、The clock、Thread、Second reader、Your phone、The shop’s files 和 The state file。图注：“07:40: your yes.”

<!-- block:p010 type:paragraph -->
A message starts a run: append it to the log, build the context, call the model, validate the output, commit the effects, exit. A timer starts a different run: deterministic code evaluates each goal against the facts. A model is called only when a goal is false, inside a budget, and it can only produce a proposal. A person approves the proposal later, in a third run.
> 一条消息启动一次运行：把它追加到日志，构建上下文，调用模型，校验输出，提交效果，然后退出。定时器启动另一种运行：确定性代码根据事实评估每一个目标。只有当某个目标为假、且在预算之内时，才会调用模型，而且模型只能产出一个提案。稍后，由人在第三次运行中批准该提案。

<!-- block:p011 type:paragraph -->
In practice: LangChain describes another whole agent on one page, in Patterns for building persistent agents. Anthropic answers the same questions for agents in the cloud, in Building always-on agents. Full lesson
> 实践中：LangChain 在一页之内描述了另一个完整的智能体，见 Patterns for building persistent agents。Anthropic 针对云端智能体回答了同样的问题，见 Building always-on agents。完整课程

<!-- block:q012 type:quote -->
*The model proposes. The harness validates, commits and executes.*
> 模型提出方案。框架负责校验、提交和执行。

<!-- block:h013 type:heading -->
### 1. State outside the process
> 1. 进程之外的状态

<!-- block:h014 type:heading -->
#### Externalized state
> 外部化状态

<!-- block:p015 type:paragraph -->
A chat seems to remember because the client sends the history again with each call. When the process ends, that history is lost unless something wrote it down.
> 聊天看起来能记住事情，是因为客户端在每次调用时都会把历史再次发送过去。进程结束时，除非有什么东西把它写了下来，否则这段历史就会丢失。

<!-- block:i016 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_002.png]]
*Animated drawing, final frame: stacked blocks around the state file, labeled Found the old question, Thursday, and Gets both questions. Caption: “Save first, Thursday.”*
> 动画图，最后一帧：状态文件周围的堆叠方块，标注为 Found the old question、Thursday 和 Gets both questions。图注：“Save first, Thursday.”

<!-- block:p017 type:paragraph -->
Keep an append-only log on disk. Append the user’s message before the model call, and the reply after it. At the next start, rebuild the context from the log. The order matters: if the process dies during the call, the question is still there, and the next run can see that it has no answer.
> 在磁盘上保留一份只追加日志（append-only log）。在调用模型之前追加用户的消息，在调用之后追加回复。下次启动时，从日志重建上下文。顺序很重要：如果进程在调用期间死掉，问题仍然在那里，下一次运行就能看出它还没有得到回答。

<!-- block:p018 type:paragraph -->
In practice: The Claude API expects the whole conversation with each call. The OpenAI Agents SDK has sessions that keep the history for you, and LangGraph saves it with checkpointers. Full lesson
> 实践中：Claude API 期望每次调用都带上完整对话。OpenAI Agents SDK 提供会话（sessions）替你保存历史，LangGraph 则用检查点（checkpointers）保存历史。完整课程

<!-- block:q019 type:quote -->
*Every input is durable before the first computation that depends on it.*
> 每一项输入，都要在依赖它的第一次计算之前持久化。

<!-- block:h020 type:heading -->
#### Short runs instead of a daemon
> 用短运行代替守护进程

<!-- block:p021 type:paragraph -->
A process that stays alive for weeks collects memory leaks, old configuration and state that exists only in memory. A restart destroys that state.
> 一个连续存活数周的进程会积累内存泄漏、过时的配置，以及只存在于内存中的状态。一次重启就会毁掉这些状态。

<!-- block:i022 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_003.png]]
*Animated drawing, final frame: You, The clock: 02:15, The program starts again, goals, and The state file. Caption: “02:15, the clock starts a run.”*
> 动画图，最后一帧：You、The clock: 02:15、The program starts again、goals 和 The state file。图注：“02:15, the clock starts a run.”

<!-- block:p023 type:paragraph -->
Model the agent as a function from (state, event) to (new state, effects). Each run loads the state, handles one event, commits and exits. The operating system’s scheduler starts the next run. “Always on” becomes a property of the state and the schedule, and not of a process.
> 把智能体建模为一个从（状态，事件）到（新状态，效果）的函数。每次运行加载状态，处理一个事件，提交，然后退出。由操作系统的调度器启动下一次运行。“始终在线”于是成为状态和调度的属性，而不是某个进程的属性。

<!-- block:p024 type:paragraph -->
In practice: Anthropic calls them always-on agents, and describes the same cycle of short runs with pauses. LangChain calls them persistent agents: their goal outlasts any single run. Full lesson
> 实践中：Anthropic 称之为始终在线智能体（always-on agents），并描述了同样的短运行加暂停的循环。LangChain 称之为持久化智能体：它们的目标比任何单次运行都更长久。完整课程

<!-- block:q025 type:quote -->
*Between two runs, the state file is the complete agent.*
> 在两次运行之间，状态文件就是完整的智能体。

<!-- block:h026 type:heading -->
#### Storage is not memory
> 存储不等于记忆

<!-- block:p027 type:paragraph -->
A fact can be stored correctly and still have no effect, because it was not in the context of the run that needed it.
> 一个事实可以被正确存储，却仍然不起作用，因为它没有出现在需要它的那次运行的上下文中。

<!-- block:i028 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_004.png]]
*Animated drawing, final frame: The state file containing the log, notes, rules and goals, beside The context and The proposal. Caption: “The proposal: wait longer.”*
> 动画图，最后一帧：包含日志、笔记、规则和目标的 The state file，旁边是 The context 和 The proposal。图注：“The proposal: wait longer.”

<!-- block:p029 type:paragraph -->
Separate two operations: the write path, which decides what to keep, and the read path, which decides what enters the context. A standing rule needs an unconditional read path: it is injected in every run that calls the model. Test the read path directly, by asserting that the rule is in the assembled context.
> 把两个操作分开：写路径（write path）决定保留什么，读路径（read path）决定什么进入上下文。一条长期有效的规则需要无条件的读路径：它会被注入每一次调用模型的运行。直接测试读路径，断言该规则出现在组装好的上下文中。

<!-- block:p030 type:paragraph -->
In practice: LangChain has a good article on when saved text becomes memory. Claude Code solves a part of it with memory files that it loads at each start. Full lesson
> 实践中：LangChain 有一篇很好的文章，讨论保存下来的文本何时会成为记忆。Claude Code 用每次启动时加载的记忆文件解决了其中一部分问题。完整课程

<!-- block:q031 type:quote -->
*Information influences a run only if it is in that run’s context.*
> 信息只有进入某次运行的上下文，才会影响那次运行。

<!-- block:h032 type:heading -->
#### Four kinds of memory
> 四种记忆

<!-- block:p033 type:paragraph -->
One undifferentiated store mixes facts that have different lifetimes, different owners and different ways to load.
> 一个不加区分的存储，会把寿命不同、所有者不同、加载方式也不同的事实混在一起。

<!-- block:i034 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_005.png]]
*Animated drawing, final frame: goals, rules and The clock, 02:15, with the note “What is still to do?” Caption: “The work for later.”*
> 动画图，最后一帧：goals、rules 和 The clock, 02:15，并有“What is still to do?”的标注。图注：“The work for later.”

<!-- block:p035 type:paragraph -->
Use four stores. Episodic: the log, append-only, searched on demand. Semantic: notes, small, always loaded. Procedural: instructions and skills, written by a person, loaded when they match. Prospective: goals, evaluated by code on a schedule. When the agent makes a mistake, this split tells you which path to repair.
> 使用四个存储。情景记忆（episodic）：日志，只追加，按需检索。语义记忆（semantic）：笔记，体积小，始终加载。程序性记忆（procedural）：指令和技能，由人编写，在匹配时加载。前瞻记忆（prospective）：目标，由代码按计划评估。当智能体犯错时，这种划分会告诉你该修复哪条路径。

<!-- block:p036 type:paragraph -->
In practice: The names semantic, episodic and procedural memory come from psychology, and the CoALA paper brought them to agents. LangChain and Mem0 use them too. Full lesson
> 实践中：语义记忆、情景记忆和程序性记忆这些名称来自心理学，CoALA 论文把它们引入了智能体。LangChain 和 Mem0 也在使用它们。完整课程

<!-- block:q037 type:quote -->
*Each kind of memory has one place, one owner and one loading rule.*
> 每一种记忆都有一个位置、一个所有者和一条加载规则。

<!-- block:i038 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_006.png]]
*Figure 1. Where a new sentence goes. The filled boxes are in the state file. The flow asks “First: does the project say it?”, “What happened?”, “What is always true?”, “How do I work here?” and “What is still to do?”, leading to the log, a note, the method you write, or a goal.*
> 图 1。一句新的话该放到哪里。实心框位于状态文件中。流程依次询问“First: does the project say it?”、“What happened?”、“What is always true?”、“How do I work here?”和“What is still to do?”，分别通向日志、一条笔记、你写下的方法，或一个目标。

<!-- block:h039 type:heading -->
#### The context as a budget
> 把上下文当作预算

<!-- block:p040 type:paragraph -->
A larger window does not mean equal use of everything in it. Accuracy falls when irrelevant text grows, and a study of 2023 found that information in the middle of a long context is used least.
> 更大的窗口并不意味着其中的一切都会被同等利用。无关文本增多时，准确率会下降；2023 年的一项研究发现，长上下文中间部分的信息最不容易被用到。

<!-- block:i041 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_007.png]]
*Animated drawing, final frame: stacks of blocks labeled The model’s attention, Never restart payments, and The context window. Caption: “Take out what this night doesn’t need.”*
> 动画图，最后一帧：标有 The model’s attention、Never restart payments 和 The context window 的方块堆。图注：“Take out what this night doesn’t need.”

<!-- block:p042 type:paragraph -->
Treat tokens as a budget with priorities: instructions and rules first, then the current goal, recent turns, and retrieved passages. Give each class a maximum size. Keep the stable part at the beginning, so that the prompt cache can reuse it. Measure the task with and without each class, because more context can lower the score.
> 把 token 当作有优先级的预算：先是指令和规则，然后是当前目标、最近的对话轮次，以及检索到的段落。给每一类设定最大容量。把稳定的部分放在开头，以便提示缓存（prompt cache）能够复用它。分别测量包含和不包含每一类时的任务表现，因为更多的上下文可能降低得分。

<!-- block:p043 type:paragraph -->
In practice: Chroma tested 18 models, among them GPT-4.1, Claude 4, Gemini 2.5 and Qwen3, and found that they get less reliable as the input grows. Anthropic calls the remedy context engineering. Full lesson
> 实践中：Chroma 测试了 18 个模型，其中包括 GPT-4.1、Claude 4、Gemini 2.5 和 Qwen3，发现随着输入增长，它们变得越来越不可靠。Anthropic 把解决办法称为上下文工程（context engineering）。完整课程

<!-- block:q044 type:quote -->
*Select for the task. The size of the window is a limit, and not a target.*
> 为任务做选择。窗口的大小是一个上限，而不是一个目标。

<!-- block:h045 type:heading -->
#### Locating a fault
> 定位故障

<!-- block:p046 type:paragraph -->
The same symptom, nothing was done, can come from three layers. Changing the model is often the first repair that people try, and it fixes only one of them.
> 同一个症状——什么都没做——可能来自三个层次。更换模型往往是人们首先尝试的修复，而它只能修好其中一个层次。

<!-- block:i047 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_008.png]]
*Animated drawing, final frame: the runtime, the harness and The state file, with The clock: 02:15. Caption: “Switch the computer off.”*
> 动画图，最后一帧：运行时、框架和 The state file，以及 The clock: 02:15。图注：“Switch the computer off.”

<!-- block:p048 type:paragraph -->
Check the layers from the bottom. Runtime: is there a record that the run started? Harness, before the call: does the saved context contain what was needed? Model: given that context, was the output correct? Harness, after the call: was a correct output parsed, permitted and committed? This works only if each layer leaves evidence, so log the start, the context, the raw output and the decision.
> 从底层开始逐层检查。运行时：有没有运行已经开始的记录？调用之前的框架：保存下来的上下文是否包含所需内容？模型：在给定该上下文的情况下，输出是否正确？调用之后的框架：正确的输出是否被解析、被允许并被提交？这只有在每一层都留下证据时才有效，因此要记录启动、上下文、原始输出和决定。

<!-- block:p049 type:paragraph -->
In practice: LangChain compares the two to a doctor and a hospital. Claude Code and Codex are harnesses too. In this design, yours goes around theirs. Full lesson
> 实践中：LangChain 把这两者比作医生和医院。Claude Code 和 Codex 也是框架。在本设计中，你的框架包在它们外面。完整课程

<!-- block:q050 type:quote -->
*Every run leaves enough evidence to assign its failure to one layer.*
> 每次运行都留下足够的证据，以便把它的失败归到某一个层次。

<!-- block:i051 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_009.png]]
*Figure 2. Start at the top. The first filled boxe that you reach is the part to look at first. 1. Did the run take place? If no, the runtime. 2. Did the model get what it needed? If no, the harness, before the call. 3. Was any harm done? If yes, the harness, after the call. If no, the model.*
> 图 2。从顶部开始。你到达的第一个实心框，就是应当首先查看的部分。1. 运行是否发生？如果没有，看运行时。2. 模型是否得到了所需内容？如果没有，看调用之前的框架。3. 是否造成了损害？如果是，看调用之后的框架。如果没有，看模型。

<!-- block:h052 type:heading -->
### 2. Consistency of the state file
> 2. 状态文件的一致性

<!-- block:h053 type:heading -->
#### Atomic replacement
> 原子替换

<!-- block:p054 type:paragraph -->
Opening a file for writing truncates it first. A crash between the truncation and the last write leaves a partial file, and the old version is already gone.
> 以写入方式打开文件会先把它截断。如果在截断和最后一次写入之间发生崩溃，就会留下一个不完整的文件，而旧版本已经没了。

<!-- block:i055 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_010.png]]
*Animated drawing, final frame: files labeled Over the file and Beside the file, with the note “Still whole”. Caption: “The next run.”*
> 动画图，最后一帧：标有 Over the file 和 Beside the file 的文件，并注明“Still whole”。图注：“The next run.”

<!-- block:p056 type:paragraph -->
Write the new version to a temporary file in the same directory. Flush it to the disk with fsync. Rename it over the old name, which POSIX defines as atomic. Then flush the directory, so that the rename itself is durable. On macOS, fsync alone does not force the drive to empty its cache; F_FULLFSYNC does.
> 把新版本写入同一目录下的临时文件。用 fsync 把它刷到磁盘。再把它重命名为旧文件名，POSIX 规定这一操作是原子的。然后刷新目录，使重命名本身也持久化。在 macOS 上，单靠 fsync 并不能迫使驱动器清空其缓存；F_FULLFSYNC 才能做到。

<!-- block:p057 type:paragraph -->
In practice: SQLite explains each step of a safe save, with drawings. If you would rather not write files yourself, a SQLite database gives you this for free. Full lesson
> 实践中：SQLite 用图解释了安全保存的每一步。如果你不想自己写文件，SQLite 数据库可以免费提供这一点。完整课程

<!-- block:q058 type:quote -->
*A reader sees the complete old version or the complete new one, at every instant.*
> 在任何时刻，读者看到的要么是完整的旧版本，要么是完整的新版本。

<!-- block:h059 type:heading -->
#### Lost updates
> 丢失更新

<!-- block:p060 type:paragraph -->
Two processes read version 1. Each adds its own change and writes. The second write is valid, atomic, and erases the first change.
> 两个进程都读取了版本 1。各自加上自己的修改并写入。第二次写入是有效的、原子的，却抹掉了第一次修改。

<!-- block:i061 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_011.png]]
*Animated drawing, final frame: stacked versions of the state file beside folders. Caption: “Export saves its older copy.”*
> 动画图，最后一帧：状态文件的多个堆叠版本，旁边是文件夹。图注：“Export saves its older copy.”

<!-- block:p062 type:paragraph -->
Atomic writes do not solve this, because the race is between the read and the write. Take an exclusive advisory lock, read the file again under the lock, modify, replace, release. The kernel releases a flock when the last descriptor is closed, also after a kill. Never hold it during a model call, which can last minutes. With several locks, always take them in the same order.
> 原子写入解决不了这个问题，因为竞争发生在读和写之间。获取一个排他的建议锁（advisory lock），在锁内重新读取文件，修改，替换，然后释放。当最后一个描述符被关闭时，内核会释放 flock，即使进程是被 kill 掉的也一样。绝不要在模型调用期间持有它，因为调用可能持续数分钟。如果有多个锁，始终按相同顺序获取它们。

<!-- block:p063 type:paragraph -->
In practice: Git creates a lock file before it changes its own files. SQLite refuses a write if somebody else has written in between. Full lesson
> 实践中：Git 在修改自己的文件之前会创建一个锁文件。如果在此期间别人已经写入，SQLite 会拒绝这次写入。完整课程

<!-- block:q064 type:quote -->
*The read and the write of one update happen under the same lock.*
> 同一次更新的读和写，发生在同一把锁之下。

<!-- block:h065 type:heading -->
### 3. Context across sessions and models
> 3. 跨会话与跨模型的上下文

<!-- block:h066 type:heading -->
#### Model portability
> 模型可移植性

<!-- block:p067 type:paragraph -->
Each vendor’s tool keeps sessions in its own format and place. A conversation that exists only there cannot move to another model.
> 每家厂商的工具都以自己的格式和位置保存会话。只存在于那里的对话无法迁移到另一个模型。

<!-- block:i068 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_012.png]]
*Animated drawing, final frame: stacks labeled Claude Code and Codex, with Its session. Caption: “The answer.”*
> 动画图，最后一帧：标有 Claude Code 和 Codex 的堆叠，以及 Its session。图注：“The answer.”

<!-- block:p069 type:paragraph -->
Make the harness the owner of a neutral transcript: role, author, time, content. Put each tool behind a port, with one adapter that translates the transcript, starts the tool and parses its output. The adapter is also where capabilities differ, for example permissions or structured output. Portability of the format does not give equal behavior, so run your evaluation again after each change of model.
> 让框架拥有一份中立的对话记录（transcript）：角色、作者、时间、内容。把每个工具放在一个端口（port）之后，用一个适配器（adapter）来翻译对话记录、启动工具并解析其输出。适配器也是能力差异所在之处，例如权限或结构化输出。格式可移植并不意味着行为相同，因此每次更换模型后都要重新运行你的评测（evaluation）。

<!-- block:p070 type:paragraph -->
In practice: Codex can import from another agent. The Agent Client Protocol gives code editors one way to talk to many agents. Full lesson
> 实践中：Codex 可以从另一个智能体导入。Agent Client Protocol 为代码编辑器提供了一种与多种智能体对话的统一方式。完整课程

<!-- block:q071 type:quote -->
*The transcript belongs to the harness. A vendor session is derived from it.*
> 对话记录属于框架。厂商的会话是由它派生出来的。

<!-- block:h072 type:heading -->
#### Context cursors
> 上下文游标

<!-- block:p073 type:paragraph -->
Resending the full log to a session that already holds it costs tokens and repeats messages. Sending too little loses messages without an error.
> 把完整日志重新发送给一个已经持有它的会话，会消耗 token 并重复消息。发送得太少，则会在没有报错的情况下丢失消息。

<!-- block:i074 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_013.png]]
*Animated drawing, final frame: The log as a row of numbered blocks, beside The session of Claude Code and The session of Codex. Caption: “Another reader.”*
> 动画图，最后一帧：由编号方块排成的 The log，旁边是 The session of Claude Code 和 The session of Codex。图注：“Another reader.”

<!-- block:p075 type:paragraph -->
Store one offset for each session: the position up to which it has read the log. Read the end position E before the call, send the lines between the offset and E, and commit E after a successful answer. If you read the end after the call, a line that arrived meanwhile is skipped for ever. If the process dies before the commit, the lines are sent again: this is at-least-once delivery.
> 为每个会话存储一个偏移量：它已经读到日志的哪个位置。在调用之前读取结束位置 E，发送偏移量与 E 之间的行，并在得到成功回答之后提交 E。如果你在调用之后才读取结束位置，期间到达的一行就会被永远跳过。如果进程在提交之前死掉，这些行会被再次发送：这就是至少一次投递（at-least-once delivery）。

<!-- block:p076 type:paragraph -->
In practice: This is the consumer position of Apache Kafka: one log, and one number for each reader. Full lesson
> 实践中：这就是 Apache Kafka 的消费者位置（consumer position）：一份日志，每个读者一个数字。完整课程

<!-- block:q077 type:quote -->
*The cursor advances only to a position that was read before the call.*
> 游标只会推进到调用之前已经读取到的位置。

<!-- block:h078 type:heading -->
#### Rebuilding a session
> 重建会话

<!-- block:p079 type:paragraph -->
A vendor can delete, expire or lose a session, and its identifier then points to nothing.
> 厂商可能删除、使会话过期或丢失会话，于是它的标识符就指向了空处。

<!-- block:i080 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_014.png]]
*Animated drawing, final frame: Your state file as a tall stack of dated entries, beside The tool’s folder. Caption: “Your next message.”*
> 动画图，最后一帧：由带日期条目堆成的高塔 Your state file，旁边是 The tool’s folder。图注：“Your next message.”

<!-- block:p081 type:paragraph -->
Treat the session as a materialized view of the log. When resuming fails with “not found”, create a new session, replay the summary and the recent lines into it, store the new identifier, and retry once. Limit it to one retry, and only for this error: replaying after any error hides real faults and can repeat effects.
> 把会话当作日志的物化视图（materialized view）。当恢复会话失败并返回“not found”时，创建一个新会话，把摘要和最近的行重放到其中，存储新的标识符，并重试一次。只重试一次，并且只针对这种错误：在任何错误之后都重放，会掩盖真正的故障，还可能重复产生效果。

<!-- block:p082 type:paragraph -->
In practice: Databases and banks know this as event sourcing, and Martin Fowler wrote the classic text about it. Claude Code deletes a session after 30 days without use, so the case is not rare. Full lesson
> 实践中：数据库和银行把这称为事件溯源（event sourcing），Martin Fowler 为此写过经典文章。Claude Code 会删除 30 天未使用的会话，所以这种情况并不罕见。完整课程

<!-- block:q083 type:quote -->
*Any session can be deleted without loss, because it can be derived again.*
> 任何会话都可以被删除而不造成损失，因为它可以被重新推导出来。

<!-- block:h084 type:heading -->
#### Compaction with reasons
> 带理由的压缩

<!-- block:p085 type:paragraph -->
A summary is lossy compression, and the model chooses what to lose. It tends to keep decisions and to drop the evidence and the rejected alternatives. Later runs then try them again.
> 摘要是有损压缩，而且由模型决定丢掉什么。它往往保留决定，却丢掉证据和被否决的备选方案。之后的运行于是会再次尝试那些方案。

<!-- block:i086 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_015.png]]
*Animated drawing, final frame: The log beside The session, with a note marked “use it”. Caption: “2 December again (imagined).”*
> 动画图，最后一帧：The log 旁边是 The session，一条笔记标着“use it”。图注：“2 December again (imagined).”

<!-- block:p087 type:paragraph -->
Before compaction, extract structured records: the decision, the reason, what was tried, and what was observed. Append them to the log as first-class entries. Then summarize the rest, and keep a pointer from the summary to the original lines. Build each summary from the originals and not from the previous summary, because errors add up.
> 在压缩（compaction）之前，先提取结构化记录：决定、理由、尝试过什么，以及观察到了什么。把它们作为一等条目追加到日志中。然后再对其余内容做摘要，并保留一个从摘要指向原始行的指针。每一份摘要都从原文构建，而不是从上一份摘要构建，因为误差会累积。

<!-- block:p088 type:paragraph -->
In practice: Factory compared its own way to shorten a history with those of OpenAI and Anthropic. Manus treats the file system as the real context, so that nothing is lost for good. Full lesson
> 实践中：Factory 把自己缩短历史的方式与 OpenAI 和 Anthropic 的方式做了比较。Manus 把文件系统当作真正的上下文，这样就不会有任何东西永久丢失。完整课程

<!-- block:q089 type:quote -->
*No reason exists only in text that is about to be compressed.*
> 任何理由都不能只存在于即将被压缩的文本中。

<!-- block:h090 type:heading -->
#### Retrieval from a long log
> 从长日志中检索

<!-- block:p091 type:paragraph -->
Lexical search (BM25) fails when the query and the passage use different words. Vector search finds similar meanings, but also returns passages that are close and irrelevant, and it is weak on identifiers and numbers.
> 词法检索（lexical search，BM25）在查询和段落使用不同词语时会失败。向量检索（vector search）能找到相近的含义，但也会返回相近却无关的段落，而且在标识符和数字上表现较弱。

<!-- block:i092 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_016.png]]
*Animated drawing, final frame: notes and rules laid out as tiles, including “No, by post” and “10 Dec”. Caption: “The model chooses.”*
> 动画图，最后一帧：笔记和规则像瓷砖一样铺开，其中包括“No, by post”和“10 Dec”。图注：“The model chooses.”

<!-- block:p093 type:paragraph -->
Run both and merge the rankings, then let the model read the original lines around each hit. Two failures remain. A stale fact can rank above its correction, so return dates and prefer the latest. And nobody may search at all: the model must know that there is a log, and when to look. Measure recall separately from the quality of the answer.
> 两者都运行并合并排序结果，然后让模型阅读每个命中位置周围的原始行。仍有两种失败。过时的事实可能排在对它的更正之前，因此要返回日期并优先采用最新的。而且可能根本没有人去检索：模型必须知道存在一份日志，以及何时该去查看。要把召回率（recall）与回答质量分开测量。

<!-- block:p094 type:paragraph -->
In practice: The MemGPT paper, from the team that later founded Letta, lets the model search its own history. Anthropic’s contextual retrieval adds a short explanation to each piece before the search. Full lesson
> 实践中：MemGPT 论文来自后来创立 Letta 的团队，它让模型检索自己的历史。Anthropic 的上下文检索（contextual retrieval）会在检索之前给每一段加上一段简短说明。完整课程

<!-- block:q095 type:quote -->
*Retrieval has two failure points: the ranking, and the decision to search.*
> 检索有两个失败点：排序，以及是否决定去检索。

<!-- block:h096 type:heading -->
#### Progressive disclosure
> 渐进式披露

<!-- block:p097 type:paragraph -->
Loading every procedure in each call costs tokens and lowers attention. Loading none makes the agent improvise.
> 每次调用都加载全部流程会消耗 token 并降低注意力。一个都不加载，则会让智能体即兴发挥。

<!-- block:i098 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_017.png]]
*Animated drawing, final frame: The folder, Opened pages, and What the model receives. Caption: “A draft that follows the page.”*
> 动画图，最后一帧：The folder、Opened 页面，以及 What the model receives。图注：“A draft that follows the page.”

<!-- block:p099 type:paragraph -->
Load only an index: one name and one description for each skill. The model requests the full page when the description matches the task. The description therefore works as a classifier, and should state the trigger and not the topic. Evaluate it like one: a set of requests that should open the page, a set that should not, then precision and recall.
> 只加载一个索引：每个技能（skill）一个名称和一段描述。当描述与任务匹配时，模型再请求完整页面。因此，描述起到分类器的作用，应当写明触发条件，而不是主题。像评估分类器那样评估它：一组应当打开该页面的请求，一组不应当打开的请求，然后计算精确率（precision）和召回率。

<!-- block:p100 type:paragraph -->
In practice: This is how Agent Skills work in Claude: about 100 tokens for a name and its description, and the page only when it is needed. The open format has a guide for good descriptions. Full lesson
> 实践中：Claude 中的 Agent Skills 就是这样工作的：名称及其描述大约 100 个 token，页面只在需要时才加载。这个开放格式有一份编写良好描述的指南。完整课程

<!-- block:q101 type:quote -->
*A skill that is never selected is equivalent to a skill that does not exist.*
> 一个从未被选中的技能，等同于一个不存在的技能。

<!-- block:h102 type:heading -->
### 4. Durable execution
> 4. 持久化执行

<!-- block:h103 type:heading -->
#### Recovery at start
> 启动时恢复

<!-- block:p104 type:paragraph -->
SIGKILL and a power failure run no handler. A recovery that depends on a clean shutdown will be missing exactly when it is needed.
> SIGKILL 和断电不会运行任何处理程序。依赖干净关闭的恢复，恰恰会在最需要它的时候缺失。

<!-- block:i105 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_018.png]]
*Animated drawing, final frame: the state file Before the save, During the work and After the save. Caption: “The power goes out.”*
> 动画图，最后一帧：保存前、工作中和保存后的状态文件。图注：“The power goes out.”

<!-- block:p106 type:paragraph -->
Put recovery in the start path. Each run begins with a scan for incomplete work: a question without an answer, a request without a mark, a worker without a result. For each case, define one action: retry if it is safe, close it with a reason, or ask the person. Since every start executes this code, it is also tested every day.
> 把恢复放进启动路径。每次运行一开始都扫描未完成的工作：没有回答的问题、没有标记的请求、没有结果的工作进程。针对每种情况定义一个动作：如果安全就重试，附上理由将其关闭，或者询问当事人。由于每次启动都会执行这段代码，它每天也都会被测试到。

<!-- block:p107 type:paragraph -->
In practice: Temporal does this for large systems, and calls it durable execution. Pydantic AI connects its agents to Temporal, DBOS, Prefect or Restate. In LangGraph, checkpoints let an agent resume after a failure. Full lesson
> 实践中：Temporal 为大型系统做这件事，并称之为持久化执行（durable execution）。Pydantic AI 把它的智能体连接到 Temporal、DBOS、Prefect 或 Restate。在 LangGraph 中，检查点让智能体可以在失败后继续。完整课程

<!-- block:q108 type:quote -->
*Startup is recovery. There is no separate clean start.*
> 启动就是恢复。不存在单独的干净启动。

<!-- block:h109 type:heading -->
#### Model output as untrusted input
> 把模型输出当作不可信输入

<!-- block:p110 type:paragraph -->
“I will remember that” is text. If the interface shows it and no code acts on it, the user believes in an effect that never happened.
> “我会记住这件事”只是文本。如果界面显示了它，却没有任何代码据此行动，用户就会相信一个从未发生的效果。

<!-- block:i111 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_019.png]]
*Animated drawing, final frame: The log with dated entries, beside folders and meaning. Caption: “Now the harness acts.”*
> 动画图，最后一帧：带日期条目的 The log，旁边是文件夹和 meaning。图注：“Now the harness acts.”

<!-- block:p112 type:paragraph -->
Actions exist only as structured requests. Validate them in three stages. Syntax: does it match the schema? Authority: may this caller request this action here? Semantics: does it agree with the current state? A schema guarantees only the first one, and a model can fill a required field with an invented value. Return each rejection to the model with its reason, and show it to the user.
> 动作只以结构化请求的形式存在。分三个阶段校验它们。语法：它是否符合模式（schema）？权限：这个调用者是否可以在这里请求这个动作？语义：它是否与当前状态一致？模式只能保证第一项，而模型可能用一个编造的值填入必填字段。把每一次拒绝连同理由返回给模型，并展示给用户。

<!-- block:p113 type:paragraph -->
In practice: Tool calls in the Claude API give each request a form. The third door is still yours to build. OWASP lists what happens without it. Full lesson
> 实践中：Claude API 中的工具调用为每个请求提供了一种形式。第三道门仍然需要你自己来建。OWASP 列出了没有它时会发生什么。完整课程

<!-- block:q114 type:quote -->
*No effect without a validated request, and no silent rejection.*
> 没有经过校验的请求，就不产生效果；也没有静默的拒绝。

<!-- block:h115 type:heading -->
#### Idempotent effects
> 幂等效果

<!-- block:p116 type:paragraph -->
A crash between an effect and its record leaves two options: repeat it, with a risk of doing it twice, or skip it, with a risk of never doing it.
> 如果在一个效果和它的记录之间发生崩溃，就只剩两种选择：重复它，冒着做两次的风险；或者跳过它，冒着永远不做的风险。

<!-- block:i117 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_020.png]]
*Animated drawing, final frame: The next start beside The state file, with marks and numbered entries. Caption: “Then it finds 560-2.”*
> 动画图，最后一帧：The next start 旁边是 The state file，带有标记和编号条目。图注：“Then it finds 560-2.”

<!-- block:p118 type:paragraph -->
Give each request a key that is the same at each attempt, for example its position in the log. For effects inside the state file, commit the effect and the key in the same atomic replacement, and the gap disappears. For external effects, no such joint commit exists. Send the key to the other system, and rely on its deduplication.
> 给每个请求一个在每次尝试时都相同的键，例如它在日志中的位置。对于状态文件内部的效果，在同一次原子替换中提交效果和键，这个间隙就消失了。对于外部效果，不存在这样的联合提交。把键发送给对方系统，并依赖它的去重。

<!-- block:p119 type:paragraph -->
In practice: Stripe made this idea popular with idempotency keys: a second request with the same key gets the first answer again, and there is no second charge. Full lesson
> 实践中：Stripe 用幂等键（idempotency keys）让这个想法流行起来：带有相同键的第二个请求会再次得到第一次的回答，而不会产生第二次扣款。完整课程

<!-- block:q120 type:quote -->
*The effect and the evidence of the effect are committed together.*
> 效果与该效果的证据一起提交。

<!-- block:h121 type:heading -->
#### Inbox and outbox
> 收件箱与发件箱

<!-- block:p122 type:paragraph -->
Exactly-once delivery is not possible over an unreliable network. A sender that receives no confirmation cannot know if the message or the confirmation was lost.
> 在不可靠的网络上，恰好一次投递（exactly-once delivery）是不可能的。没有收到确认的发送方，无法知道丢失的是消息还是确认。

<!-- block:i123 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_021.png]]
*Animated drawing, final frame: blocks labeled notice 4812 and inbox, with One line and Crossed off. Caption: “The harness confirms again.”*
> 动画图，最后一帧：标有 notice 4812 和 inbox 的方块，以及 One line 和 Crossed off。图注：“The harness confirms again.”

<!-- block:p124 type:paragraph -->
Incoming: store the event with its identifier, then confirm, then process it, and ignore identifiers that you have seen. Outgoing: commit the intention to an outbox, send it with a stable key, then record the result. After a timeout, the state is “unknown” and not “failed”. Query the other system, or retry with the same key while that key is still valid.
> 入站：把事件连同其标识符存储起来，然后确认，再处理它，并忽略已经见过的标识符。出站：把意图提交到发件箱（outbox），用一个稳定的键发送它，然后记录结果。超时之后，状态是“未知”，而不是“失败”。查询对方系统，或者在该键仍然有效期间用同一个键重试。

<!-- block:p125 type:paragraph -->
In practice: Stripe sends a webhook again when it gets no confirmation. LangChain gives the same rule for proactive agents: record the offer before you send it. Full lesson
> 实践中：Stripe 在没有收到确认时会再次发送 webhook。LangChain 对主动型智能体给出了同样的规则：在发送之前先记录这个提议。完整课程

<!-- block:q126 type:quote -->
*At-least-once delivery plus idempotent processing gives an effect that happens once.*
> 至少一次投递加上幂等处理，得到的是只发生一次的效果。

<!-- block:i127 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_022.png]]
*Figure 3. What to do without an answer. The filled boxes are the three ways out. Does the receiver still recognize the number? If yes, send again, same number. If no, can you look at what it has? If yes, look, and send only what is missing. If no, ask a person.*
> 图 3。没有收到回答时该怎么办。实心框是三种出路。接收方是否仍然认得这个编号？如果是，再次发送，使用相同编号。如果否，你能否查看它已有的内容？如果是，去查看，并且只发送缺失的部分。如果否，询问一个人。

<!-- block:h128 type:heading -->
#### Fault injection
> 故障注入

<!-- block:p129 type:paragraph -->
A test that raises an exception still runs finally blocks and handlers. It tests error handling, and not a crash.
> 一个抛出异常的测试仍然会运行 finally 块和处理程序。它测试的是错误处理，而不是崩溃。

<!-- block:i130 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_023.png]]
*Animated drawing, final frame: blocks labeled request, proposal, stop file, test, Killed, Counts 2: red and Ended. Caption: “The oracle counts.”*
> 动画图，最后一帧：标有 request、proposal、stop file、test、Killed、Counts 2: red 和 Ended 的方块。图注：“The oracle counts.”

<!-- block:p131 type:paragraph -->
Start the harness as a separate process and send SIGKILL at each point between two durable writes. Start it again, and let an independent oracle check the invariants on the disk: nothing lost, nothing twice, no partial file. Then validate the test itself by mutation: remove the lock or the mark, and check that the test fails. SIGKILL does not simulate a power failure, because the page cache survives.
> 把框架作为独立进程启动，并在两次持久写入之间的每个位置发送 SIGKILL。再次启动它，让一个独立的判定器（oracle）检查磁盘上的不变量：没有丢失，没有重复，没有不完整的文件。然后用变异（mutation）来验证测试本身：去掉锁或标记，并检查测试是否失败。SIGKILL 并不能模拟断电，因为页缓存（page cache）仍然存在。

<!-- block:p132 type:paragraph -->
In practice: SQLite crashes its own database in tests, and breaks its own code to see if a test notices. For large systems, the same habit is called chaos engineering. Full lesson
> 实践中：SQLite 在测试中让自己的数据库崩溃，并破坏自己的代码，看测试是否能察觉。在大型系统中，同样的习惯被称为混沌工程（chaos engineering）。完整课程

<!-- block:q133 type:quote -->
*A crash test is evidence only if a broken implementation fails it.*
> 只有当一个有缺陷的实现会让崩溃测试失败时，这个测试才算证据。

<!-- block:h134 type:heading -->
### 5. Subagents
> 5. 子智能体

<!-- block:h135 type:heading -->
#### Work outside the conversation
> 对话之外的工作

<!-- block:p136 type:paragraph -->
A long tool call blocks the conversation, and its intermediate output fills the context that you need for the dialogue.
> 一次长时间的工具调用会阻塞对话，而它的中间输出会填满你进行对话所需的上下文。

<!-- block:i137 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_024.png]]
*Animated drawing, final frame: You at a laptop, The tickets, Stock, Search, Invoice, The log, and 3 places. Caption: “The free place.”*
> 动画图，最后一帧：坐在笔记本电脑前的 You、The tickets、Stock、Search、Invoice、The log，以及 3 places。图注：“The free place.”

<!-- block:p138 type:paragraph -->
Write a ticket to the state, then start a detached worker process with its own context. The conversation continues. Only a compact report returns to the main log. Limit concurrency, because rate limits and cost are shared, and queue what exceeds the limit. Parallel workers suit independent reading. They are a poor fit for edits that depend on each other.
> 向状态写入一张工单（ticket），然后启动一个拥有自己上下文的分离工作进程。对话继续进行。只有一份精简报告会回到主日志。限制并发，因为速率限制和成本是共享的，并把超出限制的部分排入队列。并行工作进程适合相互独立的阅读。对于相互依赖的编辑，它们并不合适。

<!-- block:p139 type:paragraph -->
In practice: Claude Code runs subagents in the background. Anthropic wrote about its multi-agent research system, and tells of an early version that started 50 subagents for a simple question. Full lesson
> 实践中：Claude Code 在后台运行子智能体（subagents）。Anthropic 写过它的多智能体研究系统，并提到早期版本曾为一个简单问题启动 50 个子智能体。完整课程

<!-- block:q140 type:quote -->
*A worker shares results with the conversation, and never its context.*
> 工作进程与对话共享结果，但绝不共享它的上下文。

<!-- block:h141 type:heading -->
#### Grounded reports
> 有依据的报告

<!-- block:p142 type:paragraph -->
A report is generated text. “No problem found” has the same form when the worker read every file and when it read none.
> 报告是生成出来的文本。无论工作进程读完了每一个文件，还是一个都没读，“未发现问题”的形式都一样。

<!-- block:i143 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_025.png]]
*Animated drawing, final frame: two blocks labeled complete and incomplete, with This Wednesday and After a good night. Caption: “What is left for you.”*
> 动画图，最后一帧：标有 complete 和 incomplete 的两个方块，以及 This Wednesday 和 After a good night。图注：“What is left for you.”

<!-- block:p144 type:paragraph -->
Compute the evidence outside the model. The harness records the tool events: which files were opened, which ranges, with which errors. Compare that set with the set that the task required. If the difference is not empty, mark the report as incomplete, whatever it says. This proves access, and not understanding. Checking the conclusion still needs a second reader or a test.
> 在模型之外计算证据。框架记录工具事件：打开了哪些文件、哪些范围、出现了哪些错误。把这个集合与任务所要求的集合进行比较。如果差集不为空，无论报告怎么说，都把它标记为不完整。这证明的是访问，而不是理解。要检查结论，仍然需要第二个读者或一个测试。

<!-- block:p145 type:paragraph -->
In practice: Transluce found that a version of OpenAI’s o3, before its release, said that it had run programs when it had no way to run one. Anthropic’s guide to evals for agents checks whether the sources support each claim. Full lesson
> 实践中：Transluce 发现，OpenAI 的 o3 在发布前的一个版本曾声称自己运行过程序，而它当时并没有运行程序的途径。Anthropic 的智能体评测指南会检查来源是否支持每一项主张。完整课程

<!-- block:q146 type:quote -->
*Claims come from the model. Evidence comes from the harness.*
> 主张来自模型。证据来自框架。

<!-- block:h147 type:heading -->
#### Liveness
> 存活检测

<!-- block:p148 type:paragraph -->
A status field says “running” because the worker wrote it. A dead worker cannot correct it, and a process identifier can be reused by another process.
> 状态字段显示“running”，是因为工作进程写下了它。已经死掉的工作进程无法更正它，而进程标识符可能被另一个进程重新使用。

<!-- block:i149 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_026.png]]
*Animated drawing, final frame: workers labeled Running, Photo, Parcel and Refund, with states Alive, Dead, About to end and Ended. Caption: “Parcel and Refund: “done”.”*
> 动画图，最后一帧：标有 Running、Photo、Parcel 和 Refund 的工作进程，状态为 Alive、Dead、About to end 和 Ended。图注：“Parcel and Refund: “done”.”

<!-- block:p150 type:paragraph -->
Each worker holds an exclusive lock for its whole life. The kernel releases it when the process ends, for any reason. A supervisor tries to take the lock: if it succeeds while the status says “running”, the worker is dead. Child processes can inherit the lock, so close it in them. A lock proves that the process exists, and not that it makes progress. For a worker that hangs, add a heartbeat or a time limit.
> 每个工作进程在其整个生命周期内持有一把排他锁。无论进程因何种原因结束，内核都会释放这把锁。监督者尝试获取这把锁：如果它成功了，而状态仍显示“running”，那么工作进程已经死了。子进程可能继承这把锁，因此要在子进程中关闭它。锁证明进程存在，而不证明它在取得进展。对于卡住的工作进程，再加上心跳（heartbeat）或时间限制。

<!-- block:p151 type:paragraph -->
In practice: Kubernetes has liveness probes for this question, and Temporal uses heartbeats. Full lesson
> 实践中：Kubernetes 用存活探针（liveness probes）回答这个问题，Temporal 则使用心跳。完整课程

<!-- block:q152 type:quote -->
*Liveness is observed from outside, and never declared by the worker.*
> 存活状态由外部观察，而绝不由工作进程自己声明。

<!-- block:h153 type:heading -->
### 6. Authority and trust
> 6. 权限与信任

<!-- block:h154 type:heading -->
#### Approvals bound to content
> 与内容绑定的批准

<!-- block:p155 type:paragraph -->
Approval in free text is ambiguous, and the model interprets its scope. An approval of a category also covers future actions that nobody has seen.
> 用自由文本作出的批准是含糊的，其范围由模型来解释。对某一类别的批准，也会覆盖未来那些没有人见过的动作。

<!-- block:i156 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_027.png]]
*Animated drawing, final frame: The model, Card 1: applied, The harness, The settings, and the note “Your yes to card 1: used”. Caption: “The door is shut again.”*
> 动画图，最后一帧：The model、Card 1: applied、The harness、The settings，以及标注“Your yes to card 1: used”。图注：“The door is shut again.”

<!-- block:p157 type:paragraph -->
Represent each change as an immutable proposal: target, expected current content, new content. The approval refers to its identifier and can be used once. Before writing, compare the target with the expected content and reject on any difference. This narrows the gap between check and use (TOCTOU), and an exclusive lock narrows it further among cooperating programs.
> 把每一项变更表示为一个不可变的提案：目标、预期的当前内容、新内容。批准指向它的标识符，并且只能使用一次。写入之前，把目标与预期内容进行比较，只要有任何差异就拒绝。这缩小了检查与使用之间的间隙（TOCTOU，time-of-check to time-of-use），而排他锁会在相互协作的程序之间进一步缩小它。

<!-- block:p158 type:paragraph -->
In practice: LangGraph calls it an interrupt: it saves the state of the agent, and waits for a person without a limit of time. Claude Code asks before it changes a file. Full lesson
> 实践中：LangGraph 称之为中断（interrupt）：它保存智能体的状态，并无限期地等待一个人。Claude Code 在修改文件之前会先询问。完整课程

<!-- block:q159 type:quote -->
*One approval authorizes one exact change, once.*
> 一次批准只授权一项确切的变更，且只授权一次。

<!-- block:h160 type:heading -->
#### Path confinement
> 路径约束

<!-- block:p161 type:paragraph -->
A prefix check on a path is a check on a string. The segment “..”, symbolic links, hard links and case-insensitive file systems make the string and the location differ.
> 对路径做前缀检查，检查的是一个字符串。“..”片段、符号链接、硬链接以及不区分大小写的文件系统，都会让字符串与实际位置不一致。

<!-- block:i162 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_028.png]]
*Animated drawing, final frame: stacked layers labeled photos, shop, work and shared, with dates.txt and a lock marked outside. Caption: “shared, then dates.txt.”*
> 动画图，最后一帧：标有 photos、shop、work 和 shared 的堆叠层，以及 dates.txt 和一个标为 outside 的锁。图注：“shared, then dates.txt.”

<!-- block:p163 type:paragraph -->
Resolve the path to its canonical form, following each link, and only then compare it with the canonical root, segment by segment. For a new file, resolve the parent directory. Repeat the check just before the write. On Linux, openat2 with RESOLVE_BENEATH lets the kernel enforce it. A list of permitted files is stronger than a permitted folder.
> 跟随每一个链接，把路径解析为规范形式（canonical form），然后才逐段与规范根目录比较。对于新文件，解析其父目录。在写入之前再重复一次检查。在 Linux 上，带 RESOLVE_BENEATH 的 openat2 可以让内核强制执行这一点。一份允许文件的清单，比一个允许的文件夹更强。

<!-- block:p164 type:paragraph -->
In practice: The weakness is called path traversal, number 22 on the CWE list. Snyk found one form of it, Zip Slip, in thousands of projects. Codex works inside a sandbox with such a boundary. Full lesson
> 实践中：这个弱点称为路径遍历（path traversal），在 CWE 列表中编号为 22。Snyk 在数千个项目中发现了它的一种形式，即 Zip Slip。Codex 在带有这种边界的沙箱中工作。完整课程

<!-- block:q165 type:quote -->
*Authorization applies to the resolved object, and never to its name.*
> 授权作用于解析后的对象，而绝不作用于它的名称。

<!-- block:h166 type:heading -->
#### Memory poisoning
> 记忆投毒

<!-- block:p167 type:paragraph -->
Prompt injection usually ends with the session. If injected text is saved as a note, it becomes persistent and influences every later run.
> 提示注入（prompt injection）通常随会话结束而结束。如果被注入的文本被保存为一条笔记，它就会持久存在，并影响之后的每一次运行。

<!-- block:i168 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_029.png]]
*Animated drawing, final frame: The import’s log, thread, model, harness and notes, with Later runs. Caption: “Every run receives it.”*
> 动画图，最后一帧：The import’s log、thread、model、harness 和 notes，以及 Later runs。图注：“Every run receives it.”

<!-- block:p169 type:paragraph -->
Track provenance. A durable note must cite a passage, and code verifies that this passage occurs in a message that the user wrote. Text from files, web pages or tool results can inform an answer, and cannot create a rule. Detection by a model is not enough: adaptive attacks passed most of the 12 defenses tested, with success rates above 90 percent.
> 追踪来源（provenance）。一条持久笔记必须引用一段文字，并由代码核实这段文字确实出现在用户写下的某条消息中。来自文件、网页或工具结果的文本可以为一则回答提供信息，但不能创建规则。仅靠模型检测是不够的：自适应攻击突破了所测试的 12 种防御中的大多数，成功率超过 90%。

<!-- block:p170 type:paragraph -->
In practice: Johann Rehberger did it to Gemini’s memory with one document. OWASP now has an entry for memory poisoning, and Simon Willison described a design with two models against it. Full lesson
> 实践中：Johann Rehberger 用一份文档就对 Gemini 的记忆做到了这一点。OWASP 现在有一个关于记忆投毒（memory poisoning）的条目，Simon Willison 也描述过一种用两个模型来防御它的设计。完整课程

<!-- block:q171 type:quote -->
*Only the user’s own words can become a standing instruction.*
> 只有用户自己的话，才能成为长期有效的指令。

<!-- block:h172 type:heading -->
#### Credentials outside the context
> 上下文之外的凭据

<!-- block:p173 type:paragraph -->
A secret in the context is copied to the transcript, the provider and every subagent. An injected instruction can also ask the model to reveal it.
> 上下文中的秘密会被复制到对话记录、服务提供方以及每一个子智能体。被注入的指令也可以要求模型把它泄露出来。

<!-- block:i174 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_030.png]]
*Animated drawing, final frame: keychain, the log, harness, model and payments, with Your computer and Outside the shop. Caption: “The model and the log get the result.”*
> 动画图，最后一帧：keychain、日志、harness、model 和 payments，以及 Your computer 和 Outside the shop。图注：“The model and the log get the result.”

<!-- block:p175 type:paragraph -->
Expose named operations with typed parameters. The harness maps the name to a request, reads the key from the keychain at that moment, sends the request to a fixed host, and removes secrets from the response and from the errors. Give each operation the narrowest scope: read-only by default, with writes behind an approval. The model can still misuse an operation that it is allowed to call, so the scope matters more than the secrecy.
> 暴露带有类型化参数的命名操作。框架把名称映射为一个请求，在那一刻从钥匙串（keychain）读取密钥，把请求发送到固定的主机，并从响应和错误中移除秘密。给每个操作最窄的权限范围：默认只读，写入则放在批准之后。模型仍然可能滥用它被允许调用的操作，因此权限范围比保密更重要。

<!-- block:p176 type:paragraph -->
In practice: The Model Context Protocol describes an action by its name, its description and what to give it. Stripe recommends restricted keys for AI agents. Full lesson
> 实践中：模型上下文协议（Model Context Protocol）用名称、描述以及需要提供的内容来描述一个动作。Stripe 建议为 AI 智能体使用受限密钥。完整课程

<!-- block:q177 type:quote -->
*The model holds the right to request, and never the credential.*
> 模型持有的是提出请求的权利，而绝不是凭据本身。

<!-- block:h178 type:heading -->
### 7. Autonomy
> 7. 自主性

<!-- block:h179 type:heading -->
#### Goals as predicates
> 把目标写成谓词

<!-- block:p180 type:paragraph -->
“Keep an eye on the job” cannot be evaluated, so no program can say when it fails.
> “留意那个任务”无法被评估，因此没有程序能判断它何时失败。

<!-- block:i181 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_031.png]]
*Animated drawing, final frame: The goal as a stack labeled condition, proof, orders in a file, due, ending, and when I say so, beside The goal is true and The goal is false. Caption: “Code tries it on two old nights.”*
> 动画图，最后一帧：The goal 是一个堆叠，标注 condition、proof、orders in a file、due、ending 和 when I say so，旁边是 The goal is true 和 The goal is false。图注：“Code tries it on two old nights.”

<!-- block:p182 type:paragraph -->
Write the goal as a predicate over observable facts, with four fields: the condition, the evidence that proves it, the time when that evidence is due, and an expiry. Test the predicate on historical data that contains at least one known failure and one known success. A condition that is easy to measure can differ from what you want, and an optimizer will find the difference.
> 把目标写成关于可观察事实的谓词（predicate），包含四个字段：条件、证明它的证据、该证据应到期的时间，以及一个失效期限。在至少包含一次已知失败和一次已知成功的历史数据上测试该谓词。一个容易测量的条件可能与你真正想要的不同，而优化器会找到这个差异。

<!-- block:p183 type:paragraph -->
In practice: LangChain puts it well: a goal names an outcome, and not an action. Claude Code has goals with a condition for one session. Google DeepMind collects examples of goals that were met in the wrong way. Full lesson
> 实践中：LangChain 说得很好：目标指明的是结果，而不是动作。Claude Code 有针对单次会话、带条件的目标。Google DeepMind 收集了目标被以错误方式达成的例子。完整课程

<!-- block:q184 type:quote -->
*A goal is a predicate that deterministic code can evaluate to false.*
> 目标是一个谓词，确定性代码可以把它评估为假。

<!-- block:h185 type:heading -->
#### A deterministic heartbeat
> 确定性心跳

<!-- block:p186 type:paragraph -->
Polling with a model costs tokens at each interval, and gives a probabilistic answer to a question that often has an exact one. At 96 checks a day, even a small error rate produces regular false alarms.
> 用模型轮询会在每个间隔消耗 token，并且对一个往往有确切答案的问题给出概率性的回答。每天检查 96 次时，即使很小的错误率也会产生规律性的误报。

<!-- block:i187 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_032.png]]
*Animated drawing, final frame: The clock: 02:21, harness, report, The state file and The export’s log, with Wake-ups: 1 and Looks by code: 154. Caption: “02:21: the report.”*
> 动画图，最后一帧：The clock: 02:21、harness、report、The state file 和 The export’s log，以及 Wake-ups: 1 和 Looks by code: 154。图注：“02:21: the report.”

<!-- block:p188 type:paragraph -->
Split detection from diagnosis. The scheduler starts code that evaluates each predicate at no token cost. Only a transition from true to false calls a model, with the evidence attached. Store the identity of the failure, so that the same incident does not start a new run at each interval.
> 把检测与诊断分开。调度器启动代码，以零 token 成本评估每个谓词。只有从真变为假的转变才会调用模型，并附上证据。存储这次失败的身份，这样同一事件就不会在每个间隔都启动一次新的运行。

<!-- block:p189 type:paragraph -->
In practice: OpenClaw has a heartbeat that wakes a model every 30 minutes, and also condition watchers, where code looks first. LangChain describes a heartbeat too. Full lesson
> 实践中：OpenClaw 有一个每 30 分钟唤醒一次模型的心跳，也有条件监视器（condition watchers），由代码先查看。LangChain 也描述了一种心跳。完整课程

<!-- block:q190 type:quote -->
*Detection is deterministic. The model is called on a transition, and not on a schedule.*
> 检测是确定性的。模型是在状态转变时被调用，而不是按时间表被调用。

<!-- block:h191 type:heading -->
#### Absence of evidence
> 证据的缺失

<!-- block:p192 type:paragraph -->
A check that searches for errors succeeds when the job never ran, when the log was moved, and when the monitor is broken.
> 一个查找错误的检查，在任务从未运行、日志被移走、以及监视器本身损坏时，都会显示成功。

<!-- block:i193 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_033.png]]
*Animated drawing, final frame: a timeline of export, proof, good, failed and messages, marked Message at 03:00. Caption: “Wednesday at 03:00.”*
> 动画图，最后一帧：由 export、proof、good、failed 和 messages 组成的时间线，标有 Message at 03:00。图注：“Wednesday at 03:00.”

<!-- block:p194 type:paragraph -->
Require positive evidence with a deadline: an artifact with the right date and a plausible size. The state is then one of three: satisfied, pending until the deadline plus a grace period, or failed. The monitor needs the same treatment. It sends a signal to an external service at each run, and that service raises an alarm when the signal stops.
> 要求带截止时间的正面证据：一个日期正确、大小合理的产物。于是状态是三者之一：已满足、在截止时间加宽限期之前处于待定，或者失败。监视器本身也需要同样的处理。它在每次运行时向一个外部服务发送信号，而当信号停止时，由该服务发出警报。

<!-- block:p195 type:paragraph -->
In practice: Healthchecks.io is a small service for this: it warns you when a job does not report in time. Prometheus asks the next question: who watches the watcher? And GitLab published what silent backups cost it in 2017. Full lesson
> 实践中：Healthchecks.io 是一个做这件事的小服务：当任务没有按时报告时，它会提醒你。Prometheus 提出了下一个问题：谁来监视监视者？GitLab 则在 2017 年公布了静默备份给它造成的代价。完整课程

<!-- block:q196 type:quote -->
*Missing evidence after the deadline is a failure.*
> 截止时间之后仍然缺失的证据，就是一次失败。

<!-- block:h197 type:heading -->
#### Budgets for unattended runs
> 无人值守运行的预算

<!-- block:p198 type:paragraph -->
Failures are correlated. One full disk can break ten jobs, and each failure can start its own model run.
> 失败是相关的。一块写满的磁盘可能弄坏十个任务，而每一次失败都可能启动它自己的模型运行。

<!-- block:i199 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_034.png]]
*Animated drawing, final frame: Friday and Saturday along a timeline, with midnight, the last 24 hours and The count. Caption: “Saturday, 23:45.”*
> 动画图，最后一帧：时间线上的 Friday 和 Saturday，以及 midnight、the last 24 hours 和 The count。图注：“Saturday, 23:45.”

<!-- block:p200 type:paragraph -->
Limit the number of unattended runs with a sliding window over the last 24 hours. A fixed counter that resets at midnight admits up to twice the limit around the reset. Reserve the budget in the same atomic write that creates the run, or two processes can both pass the check. Record each refusal. Add a cost limit for each run, because a count does not bound the price.
> 用过去 24 小时的滑动窗口（sliding window）限制无人值守运行的次数。在午夜重置的固定计数器，会在重置前后允许最多两倍于上限的次数。在创建该次运行的同一次原子写入中预留预算，否则两个进程可能都通过检查。记录每一次拒绝。再为每次运行加上成本上限，因为次数并不能约束价格。

<!-- block:p201 type:paragraph -->
In practice: Cloudflare explains why a counter that resets lets too much through. Stripe uses four limiters side by side. Full lesson
> 实践中：Cloudflare 解释了为什么会重置的计数器会放过过多请求。Stripe 并行使用四种限流器。完整课程

<!-- block:q202 type:quote -->
*The worst case is bounded by a number that was chosen in advance.*
> 最坏情况由一个事先选定的数字来限定。

<!-- block:h203 type:heading -->
#### Memory consolidation
> 记忆整合

<!-- block:p204 type:paragraph -->
Notes accumulate duplicates, expired facts and contradictions. With two contradictory rules in the context, the choice of the model is arbitrary.
> 笔记会积累重复、过期的事实和矛盾。当上下文中有两条相互矛盾的规则时，模型的选择就是任意的。

<!-- block:i205 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_035.png]]
*Animated drawing, final frame: notes labeled The accountant, Lumen and Payments, with dates and Until 18 Nov. Caption: “Then a card with your sentence.”*
> 动画图，最后一帧：标有 The accountant、Lumen 和 Payments 的笔记，带有日期和 Until 18 Nov。图注：“Then a card with your sentence.”

<!-- block:p206 type:paragraph -->
Run a periodic job over the whole memory. It detects expiry, duplication and conflict, and it proposes merges, each with the identifiers of its sources. A person accepts or rejects each one. Replaced notes are marked and kept, so that each change can be reversed. Automatic rewriting is risky, because each pass is another lossy compression.
> 定期对整个记忆运行一个任务。它检测过期、重复和冲突，并提出合并方案，每个方案都带有其来源的标识符。由人接受或拒绝每一个方案。被替换的笔记会被标记并保留，这样每一项变更都可以撤销。自动改写是有风险的，因为每一次处理都是又一次有损压缩。

<!-- block:p207 type:paragraph -->
In practice: Anthropic has Dreams for its managed agents, and they never change the first memory. Letta has dreaming too. LangChain describes a dreaming job that organizes the agent’s notes. Full lesson
> 实践中：Anthropic 为其托管智能体提供了 Dreams，它们从不改变最初的记忆。Letta 也有 dreaming。LangChain 描述了一个整理智能体笔记的 dreaming 任务。完整课程

<!-- block:q208 type:quote -->
*Consolidation is a reviewed and reversible change, with its sources.*
> 整合是一项经过审阅、可以撤销、并保留来源的变更。

<!-- block:h209 type:heading -->
#### A policy for initiative
> 主动性策略

<!-- block:p210 type:paragraph -->
If the agent acts only on request, it stays silent about what it noticed. If it acts freely, each mistake has an effect.
> 如果智能体只在被请求时才行动，它就会对自己注意到的事情保持沉默。如果它自由行动，每一次错误都会产生效果。

<!-- block:i211 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_036.png]]
*Animated drawing, final frame: harness, A new note, 2 new rules, yes, and Proposes, with Never and Alone. Caption: “But it takes a protection away.”*
> 动画图，最后一帧：harness、A new note、2 new rules、yes 和 Proposes，以及 Never 和 Alone。图注：“But it takes a protection away.”

<!-- block:p212 type:paragraph -->
Define action classes in code, and not in the prompt: allowed (read, compute, draft), approval required (write, send, spend), forbidden. Unknown actions belong to the strictest class. Make the policy monotonic: the agent may propose more monitoring or a tighter limit, and may never propose to loosen its own limits. Give interruptions a budget too.
> 在代码中而不是在提示词中定义动作类别：允许（读取、计算、起草）、需要批准（写入、发送、花费）、禁止。未知动作归入最严格的类别。让策略保持单调：智能体可以提议增加监视或收紧限制，但绝不可以提议放宽自己的限制。也给打断设置预算。

<!-- block:p213 type:paragraph -->
In practice: Claude Duet is designed to ask before it sends an email or makes a payment. LangChain advises one unasked offer in 24 hours, as a start. Full lesson
> 实践中：Claude Duet 被设计为在发送邮件或付款之前先询问。LangChain 建议起步时每 24 小时最多提出一次未经请求的提议。完整课程

<!-- block:q214 type:quote -->
*Privileges can be reduced by the agent, and extended only by a person.*
> 权限可以由智能体减少，但只能由人扩展。

<!-- block:h215 type:heading -->
### 8. Unattended operation
> 8. 无人值守运行

<!-- block:h216 type:heading -->
#### Remote approval
> 远程批准

<!-- block:p217 type:paragraph -->
An approval endpoint on a private network is still reachable by the browser on your phone, and any website that you visit can send requests through that browser.
> 位于私有网络上的批准端点，仍然可以被你手机上的浏览器访问，而你访问的任何网站都可以经由那个浏览器发送请求。

<!-- block:i218 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_037.png]]
*Animated drawing, final frame: Your phone and A stranger’s phone connected through The private network to The shop’s computer, with web and page. Caption: “In a private network.”*
> 动画图，最后一帧：Your phone 和 A stranger’s phone 通过 The private network 连接到 The shop’s computer，并有 web 和 page。图注：“In a private network.”

<!-- block:p219 type:paragraph -->
Use three independent checks. Reachability: a private overlay network, with no public port. Identity: the network or a login authenticates the user, and not only the device. Intent: reject cross-site requests by checking Origin or Sec-Fetch-Site, require a single-use token, and forbid framing against clickjacking. Give the remote channel fewer rights than the local one, because a phone can be lost.
> 使用三项相互独立的检查。可达性：一个私有覆盖网络（overlay network），不开放公共端口。身份：由网络或登录来认证用户，而不只是认证设备。意图：通过检查 Origin 或 Sec-Fetch-Site 拒绝跨站请求，要求一次性令牌，并禁止被嵌入框架以防止点击劫持（clickjacking）。给远程通道的权限要少于本地通道，因为手机可能丢失。

<!-- block:p220 type:paragraph -->
In practice: Tailscale makes such a private network, and can tell your harness who is asking. OWASP explains the attack from another website. Full lesson
> 实践中：Tailscale 可以建立这样的私有网络，并且能告诉你的框架是谁在请求。OWASP 解释了来自其他网站的这种攻击。完整课程

<!-- block:q221 type:quote -->
*Reachability, identity and intent are verified separately.*
> 可达性、身份和意图要分别验证。

<!-- block:h222 type:heading -->
#### Traces and evaluations
> 轨迹与评测

<!-- block:p223 type:paragraph -->
A few good answers say little about a stochastic system. On τ-bench, agents that solved a task once often failed when they repeated it.
> 几次好的回答，对一个随机系统说明不了多少。在 τ-bench 上，曾经解决过某个任务的智能体，在重复执行时常常失败。

<!-- block:i224 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_038.png]]
*Animated drawing, final frame: dated stacks for 1 February and 9 November, with rule, method, export and restart, and the notes The rule is missing and The model’s mistake. Caption: “1 February: the report.”*
> 动画图，最后一帧：1 February 和 9 November 的带日期堆叠，包含 rule、method、export 和 restart，并标注 The rule is missing 和 The model’s mistake。图注：“1 February: the report.”

<!-- block:p225 type:paragraph -->
A trace records one run as nested steps with inputs, outputs, latency and cost, and it locates the first wrong step. An evaluation runs a fixed set of cases several times and compares distributions. Grade with code where possible. If a model grades, validate it against human labels. Turn each production failure into a case, and keep some cases aside to detect overfitting.
> 轨迹（trace）把一次运行记录为嵌套的步骤，包含输入、输出、延迟和成本，并能定位第一个出错的步骤。评测则多次运行一组固定用例，并比较分布。尽可能用代码评分。如果由模型评分，要用人的标注来验证它。把每一次生产故障变成一个用例，并留出一部分用例来检测过拟合（overfitting）。

<!-- block:p226 type:paragraph -->
In practice: LangSmith turns a real trace into a test case. Langfuse records traces for the same purpose. Anthropic advises 20 to 50 cases for a start. Full lesson
> 实践中：LangSmith 可以把真实轨迹变成测试用例。Langfuse 出于同样目的记录轨迹。Anthropic 建议起步时准备 20 到 50 个用例。完整课程

<!-- block:q227 type:quote -->
*Compare versions on the same cases, with the same grader and repeated trials.*
> 在相同的用例上、用相同的评分器、经过重复试验来比较不同版本。

<!-- block:h228 type:heading -->
#### A release criterion
> 发布标准

<!-- block:p229 type:paragraph -->
A month without incidents feels like proof. Statistically, it is a weak bound.
> 一个月没有事故，感觉像是证明。从统计上看，这只是一个很弱的界限。

<!-- block:i230 type:image -->
![[20261227-ai-the-whole-design-of-a-persistent-0bde6d_fig_039.png]]
*Animated drawing, final frame: an empty outlined stack beside a tall bar, labeled Good nights: 0 and Still possible: 100%. Caption: “The agent changes.”*
> 动画图，最后一帧：一个空的轮廓堆叠旁边是一根高柱，标注 Good nights: 0 和 Still possible: 100%。图注：“The agent changes.”

<!-- block:p231 type:paragraph -->
With zero failures in n independent runs, the upper limit of the 95 percent confidence interval is about 3/n. Thirty clean nights still allow a failure rate of 10 percent. Three hundred allow 1 percent. The bound applies only to the configuration that was tested, so a new model, prompt or tool resets n. Define the threshold, the permitted actions and the stop switch before the trial begins.
> 在 n 次独立运行中零失败时，95% 置信区间的上限约为 3/n。三十个干净的夜晚，仍然允许 10% 的失败率。三百个夜晚允许 1%。这个界限只适用于被测试的那个配置，因此新的模型、提示词或工具都会让 n 重新归零。在试验开始之前，先定义阈值、允许的动作和停止开关。

<!-- block:p232 type:paragraph -->
In practice: Google calls the careful way a canary release: first a small part, then everybody. A study of ChatGPT showed in 2023 that the behavior of a model can change while its name stays the same. Full lesson
> 实践中：Google 把这种谨慎的方式称为金丝雀发布（canary release）：先给一小部分，再给所有人。2023 年一项关于 ChatGPT 的研究表明，模型的行为可能在名称不变的情况下发生变化。完整课程

<!-- block:q233 type:quote -->
*Autonomy is granted by a criterion that was written before the data.*
> 自主性是依据一个在看到数据之前就写好的标准来授予的。

<!-- block:h234 type:heading -->
### A minimal system, and an order for the rest
> 最小系统，以及其余部分的顺序

<!-- block:p235 type:paragraph -->
The smallest persistent agent has four parts: a harness that calls a model and exits, a state file that is replaced atomically, one goal with a scheduler, and no write access to anything else. Each other mechanism answers a specific new risk:
> 最小的持久化智能体有四个部分：一个调用模型然后退出的框架、一个以原子方式替换的状态文件、一个带调度器的目标，以及对其他任何东西都没有写权限。其余每个机制都对应一种特定的新风险：

<!-- block:l236 type:list_item -->
- Concurrent runs or interrupted work: file lock, recovery at start
> 并发运行或工作被中断：文件锁、启动时恢复

<!-- block:l237 type:list_item -->
- You depend on a check: positive evidence with a deadline, external dead man’s switch
> 你依赖某项检查：带截止时间的正面证据、外部的死人开关（dead man’s switch）

<!-- block:l238 type:list_item -->
- Unattended model calls: sliding-window budget, then subagents with grounded reports
> 无人值守的模型调用：滑动窗口预算，然后是带有依据报告的子智能体

<!-- block:l239 type:list_item -->
- Write access: content-bound approvals, path confinement
> 写权限：与内容绑定的批准、路径约束

<!-- block:l240 type:list_item -->
- External systems: named operations, read-only credentials, outbox
> 外部系统：命名操作、只读凭据、发件箱

<!-- block:l241 type:list_item -->
- Several kinds of tasks: skills with evaluated descriptions
> 多种任务：带有经过评估的描述的技能

<!-- block:l242 type:list_item -->
- The log exceeds the context: compaction with reasons, hybrid retrieval
> 日志超出上下文：带理由的压缩、混合检索

<!-- block:l243 type:list_item -->
- Proven reliability: initiative, consolidation, remote approval
> 已被证明的可靠性：主动性、整合、远程批准

<!-- block:p244 type:paragraph -->
The order follows one rule: a limit is in place before the capability that it limits. The budget comes before the first unattended run, and the approval before the first write.
> 这个顺序遵循一条规则：限制要先于它所限制的能力就位。预算要在第一次无人值守运行之前到位，批准要在第一次写入之前到位。

<!-- block:h245 type:heading -->
### Limitations
> 局限性

<!-- block:p246 type:paragraph -->
The design has one machine and one owner. It stops when the machine is off, and an external alarm can only report it. Several users would need identities, separate memories and a policy for each one. The weights of the model do not change, so all improvement comes from the text around it. And these mechanisms bound the consequences of a wrong output. They do not make the output correct.
> 该设计只有一台机器和一个所有者。机器关闭时它就停止，外部警报只能报告这一点。多个用户将需要身份、彼此分开的记忆，以及针对每个人的策略。模型的权重不会改变，因此所有改进都来自它周围的文本。而且这些机制限制的是错误输出的后果。它们并不能让输出变得正确。

<!-- block:p247 type:paragraph -->
Each “Full lesson” link opens the complete lesson, with an example, questions and sources. The whole course is free, with no account. If you have built one of these systems and solved a part in another way, I would like to know how.
> 每个“完整课程”链接都会打开完整的课程，包含示例、问题和来源。整个课程免费，无需账号。如果你构建过这类系统，并且用另一种方式解决了其中某一部分，我很想知道你是怎么做的。

## 核心术语与高价值英文表达

- **persistent agent**（持久化智能体）：跨越多次独立运行追求目标、且状态比单个进程存活更久的系统。 — *"A persistent agent is a system that pursues goals across many separate runs"*
- **harness**（框架）：围绕模型的确定性程序，负责构建上下文、校验输出并执行动作。 — *"The harness is the deterministic program that builds the context, validates the output and executes actions."*
- **invariant**（不变量）：每个机制都要求始终成立的条件，用来判断实现是否正确。 — *"the invariant to keep"*
- **atomic replacement**（原子替换）：先把新版本完整写入临时文件并刷盘，再原子地重命名覆盖旧文件，使读者只会看到完整的旧版或新版。 — *"A reader sees the complete old version or the complete new one, at every instant."*
- **idempotency key**（幂等键）：每次重试都保持相同的请求标识，使重复请求不会重复产生效果。 — *"Give each request a key that is the same at each attempt"*
- **memory poisoning**（记忆投毒）：被注入的文本若被保存为持久笔记，就会影响之后的每一次运行。 — *"If injected text is saved as a note, it becomes persistent"*
- **predicate**（谓词）：可由确定性代码根据可观察事实判定真假的目标表述。 — *"A goal is a predicate that deterministic code can evaluate to false."*
