---
type: bilingual_article
article_id: 20261224-ai-we-are-entering-the-software-sin-e5f811
edition_date: '2026-12-24'
track: ai
title: 我们正在进入软件奇点
title_orig: We are entering the software singularity
source_platform: Boris Cherny's Blog (via X)
author: Boris Cherny
author_handle: '@bcherny'
original_url: https://x.com/bcherny/status/2135160262756123032
canonical_url: https://borischerny.com/ai/2026/12/21/software-singularity.html
published_at: '2026-12-21'
source_lang: en
word_count: 1734
reading_minutes: 8
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 我们正在进入软件奇点
#### We are entering the software singularity

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：Boris Cherny's Blog (via X) ｜ **作者**：Boris Cherny (@bcherny)
> - **发布时间**：2026-12-21 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~1734 词（约 8 分钟）
> - **原文链接**：[阅读原文](https://borischerny.com/ai/2026/12/21/software-singularity.html) ｜ [X 原帖](https://x.com/bcherny/status/2135160262756123032)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-24_AI_we-are-entering-the-software-singula_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261224-ai-we-are-entering-the-software-sin-e5f811-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261224-ai-we-are-entering-the-software-sin-e5f811-a4.pdf]]

## 今日入选理由

过去 7 天 X 上 AI/软件工程赛道书签最高的深度长文（约 1.47 万书签）。Claude Code 负责人以一线数据回顾从机器码到提示词的抽象跃迁，提出「软件奇点」：软件变得比规划它更快。过去 24 小时内无同等量级的达标长文，故以 7 天内高口碑长文补位。

## 核心洞察 (TL;DR)

- 以「摩擦」（friction）为线索，把编程史分为机器码与汇编、高级语言、提示 AI 三个时代，每次抽象跃迁都让把想法变成程序的成本下降一个数量级。
- Anthropic 内部由 Claude 编写并合并的代码占比，从 2025 年 2 月的个位数低位升至如今接近 100%；一名产品工程师的产出相当于几年前 10–100 名工程师。
- 瓶颈从写代码转向说清楚要构建什么；作者据此定义「软件奇点」：软件变得比规划它更快的那个时刻。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261224-ai-we-are-entering-the-software-sin-e5f811` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:h001 type:heading -->
## We are entering the software singularity
> 我们正在进入软件奇点

<!-- block:p002 type:paragraph -->
In 1948, the era of software began. Starting with machine code, we began to program by loading virtual instructions into a computer’s memory rather than using physical punch cards and switches as we had done in the decades prior. We then built the first high level languages. These increased in sophistication over the coming decades: from COBOL, to Prolog, to Python and Haskell and Java and every language family in between. Now, we write prompts that the model uses to generate source code.
> 1948 年，软件时代开始了。从机器码（machine code）起步，我们开始把虚拟指令加载进计算机内存来编程，而不再像此前几十年那样使用实体的打孔卡和开关。随后我们构建了第一批高级语言（high level languages）。在接下来的几十年里，这些语言日益精进：从 COBOL 到 Prolog，再到 Python、Haskell、Java，以及其间的每一个语言家族。如今，我们编写提示词（prompts），由模型据此生成源代码。

<!-- block:p003 type:paragraph -->
If we plot the universe of programs by language, we can compare how much code it takes to represent a given program over time. The x-axis represents the year the language was introduced.
> 如果按语言绘制程序的全域，我们就能比较：随着时间推移，表示同一个程序需要多少代码。横轴代表该语言问世的年份。

<!-- block:i004 type:image -->
![[20261224-ai-we-are-entering-the-software-sin-e5f811_fig_001.png]]
*Chart of how many characters it takes to express the universe of programs over time*
> 随时间推移，表达程序全域所需字符数的变化图

<!-- block:p005 type:paragraph -->
This is an imperfect proxy for what I call friction, or economists might call transaction cost: the overhead between what a person wants and a machine doing it. Looking at it through this lens, there are three distinct eras of software programming:
> 这是对我所称的「摩擦」（friction）——经济学家或许会称之为「交易成本」（transaction cost）——的一种不完美的替代指标：即一个人想要的东西与机器去执行它之间的额外开销。从这个视角看，软件编程有三个截然不同的时代：

<!-- block:l006 type:list_item -->
- Machine code and assembly (1948–1957)
> 机器码与汇编（1948–1957）

<!-- block:l007 type:list_item -->
- High level languages (1957–2024)
> 高级语言（1957–2024）

<!-- block:l008 type:list_item -->
- Prompting AI (2024–present)
> 提示 AI（2024 年至今）

<!-- block:p009 type:paragraph -->
High level languages were closer to English than to the ones-and-zeros of computer hardware. Coming from Assembly, the friction it cost to will a program into existence dropped by an order of magnitude: not only did it take less keystrokes to build working software, but it also required less specialized education and domain expertise. By offloading some of the hard work to the compiler, programmers became more productive. At the same time, the higher level of abstraction made the field accessible to more people. This increased the demand for programmers and ballooned the volume of software in the world, in turn making it easier to reach for software as the solution to a much broader set of problems. Over the better part of a century, software grew from being a niche technology focused on government and research, to becoming something that powers most of modern life, from transportation, to finance, to health care, commerce, and entertainment. And yet, the vast majority of problems that could be solved with software were not, because there were still relatively few programmers in the world. Much of the time, the cost was simply too high to be worth it.
> 高级语言更接近英语，而不是计算机硬件的 0 和 1。与汇编相比，把一个程序「意愿」出来所需的摩擦下降了一个数量级：不仅构建可运行软件所需的击键更少，所需的专门教育和领域专长也更少。通过把一部分艰苦工作交给编译器，程序员的生产力提高了。与此同时，更高层次的抽象让更多人得以进入这个领域。这增加了对程序员的需求，也让世界上的软件总量急剧膨胀，进而使人们更容易把软件当作解决方案，去应对范围宽广得多的问题。在近一个世纪的时间里，软件从一种聚焦于政府和科研的小众技术，成长为驱动现代生活大部分领域的东西：从交通、金融，到医疗、商业和娱乐。然而，绝大多数本可以用软件解决的问题并没有被解决，因为世界上的程序员仍然相对稀少。很多时候，成本只是 太高，不值得去做。

<!-- block:i010 type:image -->
![[20261224-ai-we-are-entering-the-software-sin-e5f811_fig_002.png]]
*How many people in the world can program, over time, visualized as planets*
> 以行星形式呈现的、随时间变化的全球会编程的人数

<!-- block:p011 type:paragraph -->
A few years ago, friction began to drop again, by another order of magnitude, as LLMs became powerful enough to enable us to create programs through prompting rather than writing source code by hand. The friction continues to drop: it takes less prompting to write a program today than it did a year ago. The length of task a model can finish on its own, measured in skilled human time, was about fifty minutes in March 2025 and is now roughly thirty to forty hours, and often significantly longer in practice. We have gone from hardware, to machine code, to high level languages, to agents, to agents managing agents.
> 几年前，随着大语言模型（LLMs）强大到足以让我们通过提示词、而不是手写源代码来创建程序，摩擦再次下降了一个数量级。摩擦还在继续下降：今天写出一个程序所需的提示，比一年前更少。以熟练人类所需的时间来衡量，模型能够独立完成的任务长度，在 2025 年 3 月约为五十分钟，如今大约是三十到四十小时，而在实践中往往还要长得多。我们经历了从硬件，到机器码，到高级语言，到智能体（agents），再到由智能体管理智能体的过程。

<!-- block:p012 type:paragraph -->
Models are becoming better at writing code, and as a result, they are writing an increasing percentage of the code across the industry. When Claude Code launched in February 2025, Claude wrote a low single-digit percentage of the code merged at Anthropic. Fifteen months later, it wrote more than 80%. Today it’s nearly 100%, and I haven’t written a line by hand in over a year. At Google, the share of new code written by AI tripled, to three-quarters, in about a year and a half. LLMs writing more of the code has become increasingly common across the industry.
> 模型越来越擅长写代码，因此它们在整个行业中编写的代码占比也越来越高。2025 年 2 月 Claude Code 发布时，Anthropic 合并的代码中由 Claude 编写的只占个位数的低位百分比。十五个月后，这一比例超过了 80%。如今已接近 100%，而我本人已经一年多没有手写过一行代码。在 Google，由 AI 编写的新代码占比在大约一年半里增长了两倍，达到四分之三。由大语言模型编写更多代码，在整个行业中已变得越来越普遍。

<!-- block:p013 type:paragraph -->
As the friction to write code declines, so the pace of software development accelerates. At Anthropic, the output of one product engineer is what the output of 10-100 engineers used to be a couple of years ago, and the rate of increase in output is itself accelerating (this is not a statement about acceleration in model research, but rather the pace of development of the products that we build for ourselves and for customers). And even as we produce more code, shipped defects have decreased substantially, and reliability and performance have improved as a result. Over the last year, many of us have stopped manually writing, debugging, and optimizing code; we have also increasingly automated the process of shepherding code to production. Claude Code is written using Claude, as is our tooling for releasing code to production.
> 随着写代码的摩擦下降，软件开发的速度也随之加快。在 Anthropic，一名产品工程师的产出，相当于几年前 10 到 100 名工程师的产出，而且产出增长的速度本身也在加快（这并不是在说模型研究的加速，而是指我们为自己和客户构建的产品的开发速度）。而且，尽管我们产出了更多代码，交付后的缺陷却大幅减少，可靠性和性能因此得到提升。过去一年里，我们中的许多人已经不再手动编写、调试和优化代码；我们也越来越多地把把代码护送上线的过程自动化了。Claude Code 是用 Claude 编写的，我们把代码发布到生产环境的工具链也是如此。

<!-- block:p014 type:paragraph -->
Getting there was not a straight path. In March I shipped a bug that made Claude forgetful for two weeks, a change that made it past every human and automated check we had. When we replayed the review afterward with all of the code in view, Opus 4.6 still missed it, and Opus 4.7, released ten weeks later, caught it. I have experienced many such mistakes on the road from high level languages to prompting; each failure is a test case that I examine, iterate on, and automate the solution for so that it does not happen again.
> 走到这一步并不是一条直线。今年 3 月，我发布了一个 bug，让 Claude 连续两周变得健忘；这项改动躲过了我们所有的人工和自动化检查。事后我们在能看到全部代码的情况下重放了那次评审，Opus 4.6 仍然漏掉了它，而十周后发布的 Opus 4.7 则发现了它。在从高级语言走向提示词的路上，我经历过许多这样的错误；每一次失败都是一个测试用例，我会审视它、迭代它，并把解决方案自动化，以免它再次发生。

<!-- block:i015 type:image -->
![[20261224-ai-we-are-entering-the-software-sin-e5f811_fig_003.png]]
*Speech, then printing press, then software, then AI*
> 语言，然后是印刷机，然后是软件，然后是 AI

<!-- block:p016 type:paragraph -->
The acceleration in product development is driven partly by repeatedly identifying and resolving bottlenecks across design, coding, permission prompts, code review, merging code, security review, and other processes. Because our infrastructure is expressed in code, the model is double-leveraged: it both writes the code, and makes it even faster and cheaper to deliver that code to users via better infrastructure. Much of the speed-up is also cultural: at Anthropic, individuals are empowered to experiment with new ideas, to propose and own large product areas and business lines, and to do their work with little unnecessary red tape and bureaucracy. As a result, the scope of work that a single person owns is rapidly expanding: it is often the case that one or two engineers own products and features that previously would have required dozens or hundreds of engineers. Very small teams, sometimes just one or two people, are building new programming languages, browsers, and operating systems (these are some of the most complex kinds of software we have built, as an industry). In a growing number of domains, we have to keep finding harder problems to give the model.
> 产品开发的加速，部分源于我们反复识别并解决设计、编码、权限提示、代码评审、代码合并、安全评审以及其他流程中的瓶颈。因为我们的基础设施是用代码表达的，模型获得了双重杠杆（double-leveraged）：它既编写代码，又通过更好的基础设施，让把这些代码交付给用户变得更快、更便宜。速度的提升很大程度上也来自文化：在 Anthropic，个人被授权去试验新想法，去提出并负责大型产品领域和业务线，并在几乎没有不必要的繁文缛节和官僚流程的情况下开展工作。结果是，单个人所负责的工作范围正在迅速扩大：常常是一两名工程师负责过去需要几十甚至几百名工程师的产品和功能。非常小的团队，有时只有一两个人，正在构建新的编程语言、浏览器和操作系统（这些是我们这个行业所构建过的最复杂的软件类型之一）。在越来越多的领域里，我们不得不持续寻找更难的问题交给模型。

<!-- block:p017 type:paragraph -->
As building software hits less friction, the time it takes to complete work is collapsing. In the past, I worked on software projects that were measured in weeks, months, and years. Large new products, major infrastructure migrations and new systems – these sometimes took hundreds or thousands of engineers many years to complete. Now, it is vanishingly rare for a project to take this long. What took hundreds of engineers several years now takes a handful of engineers a few months. The distance from idea to production continues to shrink. I see this in my own work, my colleagues’ work, and hear this in conversations with friends, customers, and CTOs.
> 随着构建软件遇到的摩擦减少，完成工作所需的时间正在急剧缩短。过去，我参与的软件项目是以周、月和年来衡量的。大型新产品、重大基础设施迁移和新系统，有时需要数百乃至数千名工程师花费多年才能完成。现在，一个项目要花这么长时间已经极为罕见。过去需要数百名工程师花费数年的工作，如今只需少数几名工程师花几个月。从想法到上线的距离仍在不断缩短。我在自己的工作、同事的工作中看到了这一点，也在与朋友、客户和 CTO 的交谈中听到了这一点。

<!-- block:p018 type:paragraph -->
There are still exceptions: some large infrastructure projects continue to take many months to complete; significant product changes impacting many users, or requiring coordination across many teams, can still take a long time. In most cases the slowdown is caused by coordination with non-engineering functions, other teams and organizations, or a company’s own processes. In some cases, it still requires significant human effort to steer the model to produce the correct code and coherent systems and usable products – this is something that I struggle with, and expect will soon be improved by more advanced models.
> 仍然存在例外：一些大型基础设施项目仍然需要许多个月才能完成；影响大量用户、或需要跨多个团队协调的重大产品变更，仍然可能耗时很久。多数情况下，拖慢进度的原因是与非工程职能、其他团队和组织之间的协调，或公司自身的流程。在某些情况下，仍然需要大量人力去引导模型产出正确的代码、连贯的系统和可用的产品——这是我自己也在为之头疼的问题，我预计更先进的模型很快会改善这一点。

<!-- block:i019 type:image -->
![[20261224-ai-we-are-entering-the-software-sin-e5f811_fig_004.png]]
*Approaching an event horizon*
> 正在逼近事件视界

<!-- block:p020 type:paragraph -->
It is becoming harder to see ahead. When I started the Claude Code team, we built six-month roadmaps to plot the course for where the product is going. Our first roadmap took 4-6 months to complete; the one after took 2-3 months; then one month; we have since given up on long-term roadmapping, and instead focus on improving our process for iterating and figuring out what to build next. As a team we set a goal, agree on a shared approach, then we leave it up to individuals and sub-teams to decide how to get there. I am increasingly finding that most of the work it takes to build software is no longer the coding; rather, it is articulating what should be built: the product problem, the high level system design, the process for verifying assumptions. Once we can clearly state these, we hand off execution to Claude to build while we dream up the next big idea.
> 看清前方正变得越来越难。我刚组建 Claude Code 团队时，我们会制定六个月的路线图，来规划产品的走向。第一份路线图花了 4 到 6 个月完成；下一份花了 2 到 3 个月；再下一份一个月；此后我们放弃了长期路线图规划，转而专注于改进迭代流程，以及弄清楚下一步该构建什么。作为团队，我们设定一个目标，就共同的路径达成一致，然后把如何到达那里交给个人和小组去决定。我越来越发现，构建软件所需的大部分工作已经不再是编码，而是阐明应该构建什么：产品问题、高层系统设计，以及验证假设的流程。一旦我们能把这些清楚地表述出来，就把执行交给 Claude 去构建，而我们则去构想下一个大想法。

<!-- block:p021 type:paragraph -->
I often find myself asking what the software of the future will look like. Imagine explaining Chromium to a programmer in 1950, or Grand Theft Auto to a game developer in the 1970s – because the level of abstraction had not yet been built up enough, and because creating software was a slow and tedious process, it was hard to imagine large-scale applications like these, let alone the market demanding more internet applications and home video games. I also think about explaining to my grandfather – a programmer in the 60’s and 70’s – how prompting now makes it possible for non-engineers to write the software of their choosing in the blink of an eye. As we’ve moved up the abstraction ladder, we have a new higher level language to express code, and it turns out that it’s English (or Japanese, or Spanish, …)! Both of these ideas must have sounded impossible a few decades ago. What will exist a decade from now that sounds impossible to us today?
> 我常常问自己，未来的软件会是什么样子。想象一下向 1950 年的程序员解释 Chromium，或向 1970 年代的游戏开发者解释《侠盗猎车手》（Grand Theft Auto）——由于抽象层次尚未搭建得足够高，也由于创造软件是一个缓慢而繁琐的过程，当时很难想象这类大规模应用，更不用说市场会需要更多互联网应用和家用电子游戏。我也会想到，要如何向我的祖父——一位 20 世纪六七十年代的程序员——解释：如今通过提示词，非工程师也能在眨眼之间写出自己想要的软件。随着我们沿着抽象阶梯向上攀登，我们有了一种新的、层次更高的语言来表达代码，而它竟然就是英语（或日语、西班牙语……）！几十年前，这两个想法听起来一定都像是不可能的。十年后，又会有什么东西存在，是今天的我们听起来觉得不可能的呢？

<!-- block:p022 type:paragraph -->
It is easy to get caught up in the day-to-day as a programmer, but stepping back, the last couple of years have represented a phase shift. A small team can do an order of magnitude more work, an order of magnitude faster, tackling the hardest possible software projects that in the past were inaccessible if your team was too small, or if you didn’t have the right education or experience. It is becoming harder and harder to see what is ahead because by the time we can imagine it, we can simply build it. Every day, it feels like the limit is no longer the code – it is my own ability to imagine what’s next.
> 作为程序员，很容易陷在日常琐事里；但退后一步看，过去两三年代表了一次相变（phase shift）。一个小团队能以快一个数量级的速度，完成多一个数量级的工作，去攻克那些最难的软件项目——过去，如果你的团队太小，或者你没有合适的教育背景或经验，这些项目是无法企及的。看清前方正变得越来越难，因为当我们能够想象出某样东西时，我们往往已经可以直接把它构建出来。每天我都感觉到，限制不再是代码，而是我自己想象下一步的能力。

<!-- block:p023 type:paragraph -->
We are entering the software singularity: the point at which software becomes faster to build than to plan. It is a narrower idea than the singularity of Good, Vinge, Kurzweil, and Hanson. It doesn’t require machines smarter than we are, only ones that can turn an idea into working software faster than we can decide what comes next. And perhaps, it is the first evidence of a general singularity in the making.
> 我们正在进入软件奇点（software singularity）：软件变得比规划它更快的那个时刻。这是一个比古德（Good）、文奇（Vinge）、库兹韦尔（Kurzweil）和汉森（Hanson）所说的奇点更狭义的概念。它不需要比我们更聪明的机器，只需要能把一个想法变成可运行软件、且速度超过我们决定下一步做什么的机器。或许，这也是一场更普遍的奇点正在形成的第一个证据。

<!-- block:p024 type:paragraph -->
What comes next? That is up to all of us.
> 接下来会发生什么？这取决于我们所有人。

<!-- block:i025 type:image -->
![[20261224-ai-we-are-entering-the-software-sin-e5f811_fig_005.png]]

## 核心术语与高价值英文表达

- **software singularity**（软件奇点）：软件变得比规划它更快的那个时刻：模型把想法变成可运行软件的速度，超过了人决定下一步做什么的速度。 — *"the point at which software becomes faster to build than to plan"*
- **friction**（摩擦）：人想要的东西与机器实际执行之间的额外开销，经济学家称之为交易成本。 — *"the overhead between what a person wants and a machine doing it"*
- **transaction cost**（交易成本）：经济学概念，文中借用来描述从意图到可运行程序之间的额外成本。 — *"economists might call transaction cost"*
- **double-leveraged**（双重杠杆）：模型既编写代码，又改进交付代码的基础设施，使交付更快、更便宜。 — *"the model is double-leveraged"*
- **phase shift**（相变）：借自物理学的说法，指过去两三年软件开发方式发生的根本性转变。 — *"the last couple of years have represented a phase shift"*
