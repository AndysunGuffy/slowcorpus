---
type: bilingual_article
article_id: 20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e
edition_date: '2026-12-31'
track: cogsci
title: 如果从零开始，我会这样学完整的计算机科学
title_orig: This Is How I'd Learn All of Computer Science From Zero
source_platform: X Article (via X)
author: Sriram
author_handle: '@aisolram'
original_url: https://x.com/aisolram/status/2137493815686783338
canonical_url: https://x.com/aisolram/status/2137493815686783338
published_at: '2026-12-28'
source_lang: en
word_count: 3733
reading_minutes: 17
tags:
- bilingual-corpus
- track/cogsci
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 如果从零开始，我会这样学完整的计算机科学
#### This Is How I'd Learn All of Computer Science From Zero

> [!info] 语料元数据
> - **赛道领域**：认知科学 · 教育科技 · 硬件交互
> - **来源平台**：X Article (via X) ｜ **作者**：Sriram (@aisolram)
> - **发布时间**：2026-12-28 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~3733 词（约 17 分钟）
> - **原文链接**：[阅读原文](https://x.com/aisolram/status/2137493815686783338)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-31_认知_this-is-how-i-d-learn-all-of-compute_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e-a4.pdf]]

## 今日入选理由

过去 24 小时认知与教育方向虽有超过千词的长文，但书签和口碑偏弱，因此放宽到 7 天。本篇约 3,700 词，132 个书签、74 个赞，讨论如何按层次学习、何时借助 AI，以及项目如何迫使学习者向下理解系统，是该窗口内更扎实的学习长文。

## 核心洞察 (TL;DR)

- 从零学习计算机科学，关键不是收集路线图，而是按“语言与数学、核心系统、现代层、工具习惯”的顺序，把被打乱的层次重新接起来。
- 项目应迫使学习者向下理解：微型 shell、聊天服务器或玩具语言，比只学会一个框架更能暴露下一层。
- AI 可以用于解释和复习，但应先自己卡住；否则得到的是尚未理解的问题的答案，也看不出系统权衡。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:h001 type:heading -->
## Introduction
> 引言

<!-- block:p002 type:paragraph -->
Open a terminal, type a command, press Enter. A moment later, something appears on the screen.
> 打开终端，输入一条命令，按下回车。片刻之后，屏幕上出现了一些东西。

<!-- block:p003 type:paragraph -->
Most of computer science is a careful answer to the question of what just happened.
> 计算机科学的大部分内容，都是对“刚才发生了什么”这个问题的细致回答。

<!-- block:p004 type:paragraph -->
Almost nobody gets told that at the start. They get a roadmap with eighty boxes on it. They get operating systems in one semester, networks in another, compilers as the elective everyone warns them about, and a machine learning course that assumes they remember matrices.
> 几乎没有人在一开始就被告知这一点。他们拿到的是一张有八十个格子的路线图。操作系统占一个学期，网络占另一个学期，编译原理是人人提醒你小心的选修课，还有一门假定你还记得矩阵的机器学习课。

<!-- block:p005 type:paragraph -->
So they collect. The bookmark folder fills up. The textbook PDF opens to page 14, again, because that is where they stopped last time.
> 于是他们开始收集。书签文件夹越来越满。教材 PDF 又打开到第 14 页，因为上次就是停在那里。

<!-- block:p006 type:paragraph -->
Maybe you have never written a line of code. Maybe you have shipped software for six years and still change the subject when someone says "virtual memory." Either way, I doubt discipline is your problem. You were handed one story cut into nine pieces, and nobody mentioned that the pieces were shuffled.
> 也许你从未写过一行代码。也许你已经交付了六年软件，但一有人说到“虚拟内存”（virtual memory），你仍然会岔开话题。无论哪种情况，我都不认为问题出在你的自律上。你拿到的是一个被切成九块的故事，却没有人告诉你这些碎片被打乱了顺序。

<!-- block:p007 type:paragraph -->
So here is the order I would learn them in, if I were starting from zero today.
> 所以，如果今天让我从零开始，下面就是我会采用的学习顺序。

<!-- block:i008 type:image -->
![[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e_fig_001.png]]
*One keypress travels through all of this.*
> 一次按键会穿过这一切。

<!-- block:h009 type:heading -->
## The Set-Up
> 准备工作

<!-- block:p010 type:paragraph -->
First, the uncomfortable number.
> 首先，是那个令人不太舒服的数字。

<!-- block:p011 type:paragraph -->
Teach Yourself Computer Science, the best single guide I know to this territory, covers nine subjects and suggests 100 to 200 hours on each. At an hour a day, that is somewhere between two and a half and five years.
> Teach Yourself Computer Science 是我所知这一领域最好的单份指南。它涵盖九个科目，并建议每个科目投入 100 到 200 小时。按每天一小时计算，大约需要两年半到五年。

<!-- block:p012 type:paragraph -->
Better to hear that now than in month three, when you would probably decide you were slow.
> 与其到第三个月才听到这件事——那时你大概会认定自己学得慢——不如现在就知道。

<!-- block:p013 type:paragraph -->
The payoff starts much sooner than that, though. Each layer explains something that has already annoyed you: why the app froze, why the total came out as 0.30000000000000004, why it worked on your machine and nowhere else.
> 不过，回报开始得比这早得多。每一层都会解释一件已经让你烦过的事：应用为什么卡住，总数为什么会变成 0.30000000000000004，为什么它在你的机器上能运行、在别处却不行。

<!-- block:p014 type:paragraph -->
Then there is the question of how to study. Andrej Karpathy wrote a short post in 2020 on becoming an expert at anything, and it still gets passed around. Take on real projects and go deep, learning what you need when you need it. Explain what you learn in your own words. Compare yourself only to who you used to be.
> 然后是如何学习的问题。Andrej Karpathy 在 2020 年写过一篇关于如何成为任何事情的专家的短文，至今仍被人们传来传去。接下真实项目并深入进去，在需要时再学所需的内容。用自己的话解释你学到的东西。只和过去的自己比较。

<!-- block:q015 type:quote -->
*Embedded post by @karpathy.*
> 嵌入帖子，作者 @karpathy。

<!-- block:p016 type:paragraph -->
People pushed back in the replies, arguing that learning from the bottom up has value too. I think both sides are right, and the way to satisfy both is to choose projects that force you downward. A to-do app will teach you a framework. A tiny shell, a chat server or a toy language will teach you computer science, because there is nowhere to hide from the layer below.
> 有人在回复里反驳，认为自下而上的学习也有价值。我认为双方都对，而同时满足双方的办法，是选择那些会迫使你向下深入的项目。一个待办事项应用会教你一个框架。一个微型 shell、一个聊天服务器或一门玩具语言会教你计算机科学，因为在下一层前面无处可藏。

<!-- block:p017 type:paragraph -->
And yes, there is the other question. Why learn any of this when a model can write the code?
> 当然，还有另一个问题。既然模型能写代码，为什么还要学这些？

<!-- block:p018 type:paragraph -->
Andrew Ng, who interviews AI engineers, answered it in 2025: "Without understanding how computers work, you can't just 'vibe code' your way to greatness." Ng's reasoning is that even if, say, 30 percent of computer science knowledge is now obsolete, the remaining 70 is what makes people productive.
> 会面试 AI 工程师的 Andrew Ng 在 2025 年回答了这个问题：“如果不理解计算机如何工作，你不可能靠‘氛围编程’（vibe code）走向卓越。”Ng 的理由是，即使比如说 30% 的计算机科学知识已经过时，剩下的 70% 才是让人变得高效的部分。

<!-- block:q019 type:quote -->
*Embedded post by @AndrewYNg.*
> 嵌入帖子，作者 @AndrewYNg。

<!-- block:p020 type:paragraph -->
This essay is about the 70.
> 这篇文章讲的就是那 70%。

<!-- block:h021 type:heading -->
## The Fundamentals
> 基础

<!-- block:h022 type:heading -->
### Pick One Language And Stay
> 选定一门语言，并坚持下去

<!-- block:p023 type:paragraph -->
Beginners lose months to the question of which language to learn. Pick Python if you want the gentlest start. Pick C if you want to see the machine sooner. Then stop reading comparison threads.
> 初学者会在“该学哪门语言”这个问题上浪费几个月。如果你想要最温和的起点，选 Python。如果你想更早看见机器，选 C。然后别再看那些比较帖了。

<!-- block:p024 type:paragraph -->
What you are learning is a small set of ideas that nearly every language shares: values, variables, conditions, loops, functions, and ways to organize data. The second language takes a fraction of the time the first one did, because by then you are mostly learning new spelling.
> 你真正在学的，是几乎所有语言共有的一小套观念：值、变量、条件、循环、函数，以及组织数据的方式。第二门语言花的时间只是第一门的一小部分，因为到那时你主要是在学新的写法。

<!-- block:p025 type:paragraph -->
AI has made this more true. In another post, Ng describes writing plenty of JavaScript with AI help despite being much stronger in Python. The syntax matters less now, Ng argues, but someone who doesn't understand arrays, dictionaries, caches and memory will get worse code out of the model.
> AI 让这一点更加成立。Ng 在另一篇帖子里说，尽管他的 Python 远强于 JavaScript，借助 AI 他最近写了很多 JavaScript。他认为，AI 辅助编程让具体的编程语言变得不那么重要，但一个不理解数组、字典、缓存和内存的人，从模型那里得到的代码会更差。

<!-- block:q026 type:quote -->
*Embedded post by @AndrewYNg.*
> 嵌入帖子，作者 @AndrewYNg。

<!-- block:p027 type:paragraph -->
If you are starting from zero, take Harvard's CS50x. It is free, it is hard in a fair way, and it makes you write C before it hands you Python. When Python then does in one line what took you twenty, you know exactly what it is doing on your behalf.
> 如果你从零开始，去学哈佛的 CS50x。它免费，难度公平，并且会先让你写 C，再把 Python 交给你。当 Python 用一行就完成你原先要写二十行的事情时，你清楚知道它替你做了什么。

<!-- block:p028 type:paragraph -->
If you already program for a living, learn the language you use one level deeper. Find out what it does with memory. Find out what happens when you pass a list into a function and change it there. Plenty of working developers have been burned by that one without ever learning why.
> 如果你已经靠编程谋生，就把你正在用的语言再往深学一层。弄清它如何处理内存。弄清当你把一个列表传入函数并在那里修改它时，会发生什么。不少在职开发者都在这一点上吃过亏，却始终不知道原因。

<!-- block:p029 type:paragraph -->
Do the problem sets. Watching someone else code feels like progress in the same way that watching someone else exercise does.
> 去做习题集。看别人写代码，感觉像是在进步，就像看别人锻炼一样。

<!-- block:h030 type:heading -->
### The Math That Earns Its Place
> 值得投入的数学

<!-- block:p031 type:paragraph -->
Math scares off more people than any other part of this, usually because of how it was taught to them at fifteen.
> 数学吓退的人，比这部分内容里的任何其他部分都多，通常是因为他们十五岁时被教数学的方式。

<!-- block:p032 type:paragraph -->
You need less than you fear, and it comes in two servings. The first is discrete math: logic, sets, counting, proofs, graphs. This is the math of things that come in whole steps, which is what programs are made of. The second is linear algebra, probability and a little calculus, and it can wait until you reach machine learning.
> 你需要的比你担心的少，而且它分成两份。第一份是离散数学：逻辑、集合、计数、证明、图。这是关于以整数步出现的事物的数学，而程序正是由这些事物构成的。第二份是线性代数、概率和一点微积分，它可以等到你进入机器学习时再学。

<!-- block:p033 type:paragraph -->
Here is why the first serving matters. Say you have a sorted list of a million names and want to find one. Checking them one by one could take a million steps. Open the list in the middle, throw away the half that can't contain the name, and repeat. You are done in about twenty.
> 下面说明第一份为什么重要。假设你有一个已排序的、包含一百万个名字的列表，想找到其中一个。逐个检查可能需要一百万步。从列表中间打开，丢掉不可能包含该名字的那一半，然后重复。大约二十步你就完成了。

<!-- block:p034 type:paragraph -->
Make it a billion names and you need about thirty.
> 如果变成十亿个名字，你大约需要三十步。

<!-- block:p035 type:paragraph -->
You can watch this happen. I built StackDecode, a free site for CS and AI students, so take my recommendation with that in mind. Its binary search page lets you type in your own sorted list and step through each cut.
> 你可以亲眼看到这个过程。我做了 StackDecode，一个面向计算机科学和 AI 学生的免费网站，所以请带着这一点来看待我的推荐。它的二分查找页面允许你输入自己的已排序列表，并逐步查看每一次切割。

<!-- block:i036 type:image -->
![[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e_fig_002.png]]
*Twenty cuts, and one name is left.*
> 二十次切割之后，只剩下一个名字。

<!-- block:p037 type:paragraph -->
A faster computer cannot buy you that. Only the idea can, and the study of such ideas is what people mean by algorithms.
> 更快的计算机买不到这一点。只有这个想法可以，而研究这类想法的学科，就是人们所说的算法（algorithms）。

<!-- block:p038 type:paragraph -->
For the discrete side, MIT's Mathematics for Computer Science is free, with lectures, a full textbook and problem sets. For algorithms, Steven Skiena's The Algorithm Design Manual reads like advice from someone who has had to use them. When you get to linear algebra, watch 3Blue1Brown's series first and calculate second.
> 离散数学方面，MIT 的 Mathematics for Computer Science 是免费的，有讲座、完整教材和习题集。算法方面，Steven Skiena 的 The Algorithm Design Manual 读起来像是一个不得不实际使用算法的人给出的建议。学到线性代数时，先看 3Blue1Brown 的系列，再动手计算。

<!-- block:p039 type:paragraph -->
Study the math next to the code, a little each week. If you try to finish it before you allow yourself to build anything, you will quit.
> 把数学和代码放在一起学，每周学一点。如果你试图在允许自己动手做任何东西之前先把数学学完，你会放弃。

<!-- block:p040 type:paragraph -->
If machine learning is where you are headed, Justin Skycak wrote a long post mapping the whole route from high school math to modern AI papers in four stages. Some of the resources in it are Skycak's own, and the post says so. The map is useful either way.
> 如果你的目标是机器学习，Justin Skycak 写过一篇长文，把从高中数学到现代 AI 论文的整条路线分成四个阶段。其中有些资源是 Skycak 自己的，帖子里也说明了这一点。无论如何，这张地图都有用。

<!-- block:q041 type:quote -->
*Embedded post by @justinskycak.*
> 嵌入帖子，作者 @justinskycak。

<!-- block:h042 type:heading -->
## The Core Systems
> 核心系统

<!-- block:p043 type:paragraph -->
In 2024 Rona Wang asked X for the best way to learn operating systems after missing the class in school. One of the most useful answers was a reading order: Operating Systems: Three Easy Pieces, then Computer Systems: A Programmer's Perspective. For complete beginners, it said to start with Nand2Tetris.
> 2024 年，Rona Wang 在 X 上询问，在学校错过操作系统课之后，学习操作系统的最佳方式是什么。最有用的回答之一给出了一个阅读顺序：先读 Operating Systems: Three Easy Pieces，再读 Computer Systems: A Programmer's Perspective。对于完全的初学者，它建议从 Nand2Tetris 开始。

<!-- block:q044 type:quote -->
*Embedded post by @rcx86.*
> 嵌入帖子，作者 @rcx86。

<!-- block:p045 type:paragraph -->
I would give the same answer, and I would start there even if you aren't a complete beginner.
> 我会给出同样的回答，而且即使你不是完全的初学者，我也会从那里开始。

<!-- block:p046 type:paragraph -->
Nand to Tetris has you build a computer in simulation, beginning with a single kind of logic gate. You make the arithmetic unit, the memory, the processor, an assembler, and eventually enough software to run a game. The materials are free. Somewhere in the middle, the computer stops being magic, and it never goes back.
> Nand to Tetris 让你在模拟环境中建造一台计算机，从一种逻辑门开始。你做出算术单元、内存、处理器、汇编器，最终做出足以运行一个游戏的软件。材料是免费的。在中间某个时刻，计算机不再是魔法，而且再也回不到那种状态。

<!-- block:h047 type:heading -->
### The Operating System Is Lying To You
> 操作系统在对你说谎

<!-- block:p048 type:paragraph -->
Your laptop has a handful of processor cores and, right now, probably several hundred running processes.
> 你的笔记本电脑有少数几个处理器核心，而此刻大概有几百个正在运行的进程。

<!-- block:p049 type:paragraph -->
Each one behaves as though it has the processor to itself and a private stretch of memory that nobody else can touch. Neither is true. The operating system pauses and resumes them so quickly that you never notice, and it hands every program a set of made-up memory addresses that get translated into real ones behind the scenes.
> 每个进程都表现得好像它独占处理器，并且拥有一段别人碰不到的私有内存。这两点都不成立。操作系统以你察觉不到的速度暂停和恢复它们，并给每个程序一组虚构的内存地址，这些地址在幕后被翻译成真实地址。

<!-- block:p050 type:paragraph -->
It is a very useful lie. It is the reason one crashed app doesn't take the others down with it.
> 这是一个非常有用的谎言。正因如此，一个崩溃的应用不会把其他应用一起拖垮。

<!-- block:i051 type:image -->
![[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e_fig_003.png]]
*Each app thinks it is alone.*
> 每个应用都以为自己独自占有整台计算机。

<!-- block:p052 type:paragraph -->
Operating Systems: Three Easy Pieces is free, funny, and organized around three ideas. Virtualization is the lie I just described. Concurrency is what goes wrong when two things happen at once, such as two threads adding one to the same counter and the total rising by only one. Persistence is how data survives when the power goes out.
> Operating Systems: Three Easy Pieces 免费、有趣，并围绕三个观念组织。虚拟化（virtualization）就是我刚才描述的那个谎言。并发（concurrency）是两件事同时发生时会出的问题，比如两个线程给同一个计数器加一，总数却只增加了一。持久化（persistence）是断电后数据如何保存下来。

<!-- block:p053 type:paragraph -->
Two words will come up on almost every page: process and thread. Alex Xu's short explanation of the difference is a good one to read before you start.
> 几乎每一页都会出现两个词：进程（process）和线程（thread）。Alex Xu 对二者区别的简短解释，很适合在开始之前阅读。

<!-- block:q054 type:quote -->
*Embedded post by @alexxubyte.*
> 嵌入帖子，作者 @alexxubyte。

<!-- block:p055 type:paragraph -->
Read it with a project open beside it: a tiny shell that reads a command, starts the program, and waits for it to finish. It is a weekend of work, and when it runs you will have rebuilt the thing you type into every day. If you want it broken into steps, StackDecode has a shell project guide.
> 读它的时候，旁边打开一个项目：一个微型 shell，读取命令，启动程序，并等待它结束。这是一个周末的工作量，而当它运行起来时，你已经重建了自己每天都在输入的那个东西。如果你希望它被拆成步骤，StackDecode 有一份 shell 项目指南。

<!-- block:h056 type:heading -->
### Networks Lose Things
> 网络会丢东西

<!-- block:p057 type:paragraph -->
The internet does not promise to deliver your data.
> 互联网并不保证送达你的数据。

<!-- block:p058 type:paragraph -->
Packets get dropped. They show up twice, or in the wrong order. Everything that feels solid about the web is built on top of that mess by protocols that assume the worst.
> 数据包会被丢弃。它们会重复出现，或者顺序错乱。网络上一切显得稳固的东西，都是由那些假定最坏情况的协议，建立在这团混乱之上的。

<!-- block:p059 type:paragraph -->
When you visit a site, your computer first asks DNS to turn the name into an address. Then TCP opens a conversation, numbers what it sends, and resends whatever the other side never confirmed. TLS encrypts it. HTTP, the part most developers know, is a polite request riding on top of all that.
> 当你访问一个网站时，你的计算机先请 DNS 把名称转换成地址。然后 TCP 开启一段对话，给它发送的内容编号，并重发对方从未确认收到的部分。TLS 负责加密。HTTP，也就是大多数开发者熟悉的那一层，是骑在这一切之上的一份礼貌请求。

<!-- block:p060 type:paragraph -->
ByteByteGo's walkthrough of what happens when you type an address into a browser covers the same trip, one step at a time, right up to the page being drawn.
> ByteByteGo 关于“在浏览器里输入一个地址会发生什么”的讲解，覆盖了同一段旅程，一步一步，直到页面被绘制出来。

<!-- block:q061 type:quote -->
*Embedded post by @bytebytego.*
> 嵌入帖子，作者 @bytebytego。

<!-- block:i062 type:image -->
![[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e_fig_004.png]]
*Networks lose things. TCP sends them again.*
> 网络会丢东西。TCP 会再发一次。

<!-- block:p063 type:paragraph -->
Once you can see those steps, "the site is slow" turns into a question you can investigate. It might be the name lookup. It might be the server. It might be plain distance, since a round trip between New York and London costs more than fifty milliseconds even at the speed of light through glass.
> 一旦你能看见这些步骤，“网站很慢”就变成一个你可以调查的问题。可能是名称查找。可能是服务器。也可能只是距离，因为即使以光在玻璃中的速度，纽约和伦敦之间的一次往返也要五十多毫秒。

<!-- block:p064 type:paragraph -->
Computer Networking: A Top-Down Approach by Kurose and Ross is the standard textbook, and it starts from the applications you already use. For something friendlier, Julia Evans has free zines that explain networking in drawings. When you are ready to build, Beej's Guide to Network Programming will take you to a working chat server, and it is free too.
> Kurose 和 Ross 的 Computer Networking: A Top-Down Approach 是标准教材，并且从你已经在用的应用讲起。如果想要更友好的材料，Julia Evans 有一些免费的小册子，用图画解释网络。当你准备动手构建时，Beej's Guide to Network Programming 会带你做出一个能工作的聊天服务器，而且它也是免费的。

<!-- block:p065 type:paragraph -->
Then install Wireshark, load any page, and look at the packets. It is strange and slightly thrilling to see your own traffic go by.
> 然后安装 Wireshark，加载任意页面，看看那些数据包。看见自己的流量经过，感觉奇怪，又有点令人兴奋。

<!-- block:h066 type:heading -->
### How Text Becomes Action
> 文本如何变成行动

<!-- block:p067 type:paragraph -->
Your code is a text file. The processor has never heard of it.
> 你的代码是一个文本文件。处理器从未听说过它。

<!-- block:p068 type:paragraph -->
Something has to turn those characters into behavior, and that something is a compiler or an interpreter. Take 1 + 2 * 3. You know to multiply first. The machine only knows because a program split that line into pieces and arranged them into a tree, with the multiplication sitting underneath the addition.
> 必须有某种东西把这些字符变成行为，而这种东西就是编译器（compiler）或解释器（interpreter）。以 1 + 2 * 3 为例。你知道要先做乘法。机器之所以知道，是因为有一个程序把这一行拆成片段，并排列成一棵树，乘法位于加法之下。

<!-- block:i069 type:image -->
![[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e_fig_005.png]]
*Meaning has a shape.*
> 意义有形状。

<!-- block:p070 type:paragraph -->
After that, languages go their own ways. C is usually turned into machine code before you run it. Python is compiled to a simpler set of instructions, called bytecode, which another program then carries out.
> 在那之后，各种语言走上各自的路。C 通常在运行之前被转换成机器码。Python 被编译成一套更简单的指令，称为字节码（bytecode），再由另一个程序执行。

<!-- block:p071 type:paragraph -->
Compilers have a reputation as the scary elective, and one book has done a lot to fix it. Robert Nystrom's Crafting Interpreters is free to read online and walks you through building the same small language twice, first in Java and then in C. You type every line yourself. It is probably the most enjoyable technical book I could hand you.
> 编译原理有着吓人选修课的名声，而有一本书为此做了很多补救。Robert Nystrom 的 Crafting Interpreters 可以在线免费阅读，并带你把同一门小语言构建两遍，先用 Java，再用 C。每一行都由你自己输入。它大概是我能交给你的最愉快的技术书。

<!-- block:p072 type:paragraph -->
If Java puts you off, you are not alone. Zack, who calls it the best programming book they have read, posted a guide to getting the most out of it. The main tip is to skip the Java and do the first half in a language you already like.
> 如果 Java 让你却步，你并不孤单。Zack 称它是自己读过的最好的编程书，并发布了一份如何从中获得最大收益的指南。主要建议是跳过 Java，用你已经喜欢的语言完成前半部分。

<!-- block:q073 type:quote -->
*Embedded post by @zack_overflow.*
> 嵌入帖子，作者 @zack_overflow。

<!-- block:p074 type:paragraph -->
You may never write a compiler at work. You will still read error messages differently, and the next time you need to handle a config file or a search query, you will recognize it as the same problem in a smaller size.
> 你在工作中也许永远不会写编译器。但你仍会以不同的方式阅读错误信息，而下一次你需要处理配置文件或搜索查询时，你会认出那是同一个问题的较小版本。

<!-- block:h075 type:heading -->
## The Modern Layer
> 现代层

<!-- block:p076 type:paragraph -->
This is where many people want to begin, and I understand why. AI is the loudest thing in the room.
> 许多人想从这里开始，我理解原因。AI 是房间里最响的东西。

<!-- block:p077 type:paragraph -->
Underneath the noise, the core idea is plain. In ordinary programming you write the rules. In machine learning you supply examples and a way of measuring how wrong the answer is, and the computer adjusts a very large pile of numbers until it is less wrong.
> 在喧闹之下，核心想法很朴素。在普通编程中，你写下规则。在机器学习中，你提供例子，以及一种衡量答案错得有多离谱的方法，计算机则调整一大堆数字，直到它错得少一些。

<!-- block:p078 type:paragraph -->
Do that at enormous scale, with the task of predicting the next chunk of text, and you have the foundation of a large language model.
> 如果以巨大规模这样做，并把任务设为预测下一段文本，你就得到了大语言模型（large language model）的基础。

<!-- block:i079 type:image -->
![[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e_fig_006.png]]
*Training, minus the mystery.*
> 训练，去掉神秘感。

<!-- block:p080 type:paragraph -->
Everything earlier in this essay is in there. The numbers sit in matrices, which is your linear algebra. The nudging is calculus. The predictions are probabilities. Training on thousands of machines is an operating systems and networking problem wearing a more expensive jacket.
> 这篇文章前面的一切都在其中。那些数字存放在矩阵里，这是你的线性代数。那种微调是微积分。那些预测是概率。在成千上万台机器上训练，则是穿着更昂贵外套的操作系统和网络问题。

<!-- block:p081 type:paragraph -->
Karpathy's Neural Networks: Zero to Hero is the course I would choose. It is free, it expects decent Python and some basic math, and it starts by building the learning machinery by hand before working up to a small GPT. If you would rather train something useful first and open the hood later, fast.ai's Practical Deep Learning goes in the opposite direction and is also free.
> Karpathy 的 Neural Networks: Zero to Hero 是我会选择的课程。它免费，要求不错的 Python 和一些基础数学，并且从手工构建学习机制开始，再逐步做到一个小型 GPT。如果你更愿意先训练一个有用的东西、稍后再打开引擎盖，fast.ai 的 Practical Deep Learning 走的是相反方向，而且同样免费。

<!-- block:p082 type:paragraph -->
The one lecture I would not skip is the one where Karpathy builds a GPT from an empty file in just under two hours.
> 有一堂课我不会跳过：Karpathy 在不到两小时里，从一个空文件构建出一个 GPT。

<!-- block:q083 type:quote -->
*Embedded post by @karpathy.*
> 嵌入帖子，作者 @karpathy。

<!-- block:p084 type:paragraph -->
You won't follow all of it the first time. Watch it anyway, then come back after the math.
> 第一次你不会全部听懂。还是看吧，等数学学完后再回来。

<!-- block:p085 type:paragraph -->
As for the AI tools themselves, use them. Just be careful about the order. Try the problem first, get properly stuck, and then ask the model to explain what you missed. If you ask before you are stuck, you get an answer to a question you haven't understood yet.
> 至于 AI 工具本身，尽管用。只是要注意顺序。先自己尝试这个问题，真正卡住之后，再请模型解释你漏掉了什么。如果你在卡住之前就去问，你得到的是一个你尚未理解的问题的答案。

<!-- block:p086 type:paragraph -->
Tech With Tim makes the same case in a full article on learning to program in the age of AI: struggle with it first, then use the model for explanations, hints and review.
> Tech With Tim 在一篇关于 AI 时代如何学习编程的完整文章里提出了同样的主张：先自己挣扎，再把模型用于解释、提示和复习。

<!-- block:q087 type:quote -->
*Embedded post by @TechWithTimm.*
> 嵌入帖子，作者 @TechWithTimm。

<!-- block:p088 type:paragraph -->
Addy Osmani made a point about this that I keep returning to. Every system involves tradeoffs, and a coding agent will happily pick one for you. Your expertise is knowing what the options were and which one your system needs.
> Addy Osmani 对此提出过一个我反复想起的观点。每个系统都涉及权衡，而编码智能体会很乐意替你选一个。你的专业能力，在于知道有哪些选项，以及你的系统需要哪一个。

<!-- block:q089 type:quote -->
*Embedded post by @addyosmani.*
> 嵌入帖子，作者 @addyosmani。

<!-- block:p090 type:paragraph -->
You can't catch a bad choice you didn't know was a choice.
> 如果你不知道某件事曾经是一个选择，你就无法发现它选错了。

<!-- block:h091 type:heading -->
## The Toolkit
> 工具箱

<!-- block:p092 type:paragraph -->
I have put this section late, but the habits in it belong in your first month. Few courses teach them properly. MIT students noticed the gap and made a free course called The Missing Semester, which was refreshed in 2026 and is worth every hour.
> 我把这一节放得比较靠后，但其中的习惯应该出现在你的第一个月。很少有课程把它们教好。MIT 的学生注意到了这个缺口，做了一门免费课程 The Missing Semester，它在 2026 年更新过，值得投入每一个小时。

<!-- block:h093 type:heading -->
### The Shell
> Shell

<!-- block:p094 type:paragraph -->
The command line looks like a step backward until the first time you need to rename four hundred files.
> 命令行看起来像是倒退，直到你第一次需要重命名四百个文件。

<!-- block:p095 type:paragraph -->
It doesn't help that people use terminal, shell, prompt and command line as if they were one thing. Linux Handbook untangles the four in a single post.
> 人们把 terminal、shell、prompt 和 command line 当作同一个东西来用，这一点也没有帮助。Linux Handbook 用一篇帖子把这四个概念理清了。

<!-- block:q096 type:quote -->
*Embedded post by @LinuxHandbook.*
> 嵌入帖子，作者 @LinuxHandbook。

<!-- block:p097 type:paragraph -->
Its trick is that small programs can be connected. One lists, the next filters, the next sorts, the next counts, and you have built a tool nobody had to ship you. Learn it on Linux if you can, because the servers you eventually deploy to will very likely be running it. A virtual machine is fine, and so is WSL on Windows.
> 它的诀窍在于小程序可以连接起来。一个负责列出，下一个负责过滤，再下一个负责排序，再下一个负责计数，于是你就做出了一个没有人必须交付给你的工具。如果可以，就在 Linux 上学习它，因为你最终部署到的服务器很可能运行着它。虚拟机可以，Windows 上的 WSL 也可以。

<!-- block:p098 type:paragraph -->
William Shotts wrote The Linux Command Line for people who have never opened a terminal, and the PDF is free. Read a chapter, then spend the week refusing to use the mouse for whatever it covered.
> William Shotts 为从未打开过终端的人写了 The Linux Command Line，PDF 是免费的。读一章，然后在那一周里，凡是这一章讲过的事情，都拒绝使用鼠标。

<!-- block:h099 type:heading -->
### Git, And Then GitHub
> Git，然后是 GitHub

<!-- block:p100 type:paragraph -->
Most people learn Git as five memorized commands and a prayer.
> 大多数人把 Git 学成五条背下来的命令，外加一点祈祷。

<!-- block:p101 type:paragraph -->
It gets much easier once you have the picture. A commit is a snapshot of your whole project that remembers which snapshot came before it. A branch is a movable label stuck to one of those snapshots. Nearly every confusing command is just moving labels around or adding a new snapshot.
> 一旦你有了那幅图景，它就会容易得多。一次提交（commit）是整个项目的一张快照，并且记得它之前是哪一张快照。一个分支（branch）是贴在其中一张快照上的可移动标签。几乎每一条令人困惑的命令，都只是在移动标签，或者添加一张新快照。

<!-- block:p102 type:paragraph -->
Julia Evans drew this in 2018, and I still haven't seen it done better. Click through for the follow-ups on commits and HEAD.
> Julia Evans 在 2018 年画出了这一点，我至今没有见过更好的画法。点进去可以看关于提交和 HEAD 的后续内容。

<!-- block:q103 type:quote -->
*Embedded post by @b0rk.*
> 嵌入帖子，作者 @b0rk。

<!-- block:i104 type:image -->
![[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e_fig_007.png]]
*Branches are sticky notes.*
> 分支就像便利贴。

<!-- block:p105 type:paragraph -->
Spend an evening with Learn Git Branching, which lets you watch that picture move, and keep Pro Git around as the free reference.
> 花一个晚上使用 Learn Git Branching，它让你看着那幅图景动起来，并把 Pro Git 留在手边作为免费参考。

<!-- block:p106 type:paragraph -->
GitHub is a separate thing, a place to host those snapshots and work on them with other people. Its Hello World guide doesn't need the command line. Put your projects there from the first week, including the ugly ones. Then read other people's code. Reading good code is the most neglected exercise in this field.
> GitHub 是另一回事，它是托管这些快照并与他人一起处理它们的地方。它的 Hello World 指南不需要命令行。从第一周起就把你的项目放上去，包括那些难看的。然后去读别人的代码。阅读好代码，是这个领域最被忽视的练习。

<!-- block:h107 type:heading -->
### Testing
> 测试

<!-- block:p108 type:paragraph -->
A program you ran once and liked has been tested once.
> 一个你运行过一次并且觉得不错的程序，只被测试过一次。

<!-- block:p109 type:paragraph -->
Software testing means writing down what you believe your code does, in a form the computer can check every time you change something. Start with one function and three inputs: an ordinary one, an empty one, and one that is a bit rude. When you find a bug, write the test that fails because of it, and only then fix it.
> 软件测试意味着把你认为代码会做什么写下来，写成计算机在你每次修改时都能检查的形式。从一个函数和三个输入开始：一个普通的，一个空的，以及一个有点不讲理的。当你发现一个 bug 时，先写出那个会因此失败的测试，然后再修复它。

<!-- block:p110 type:paragraph -->
In Python, pytest makes this almost pleasant.
> 在 Python 中，pytest 让这件事几乎变得愉快。

<!-- block:p111 type:paragraph -->
Writing the test before the code feels backward to nearly everyone at first. Kent Beck, who made test-driven development popular, has an exercise for exactly that: change your code, write a test that needs the change, undo everything, then do it again with the test first.
> 先写测试再写代码，一开始几乎让所有人都觉得反了。让测试驱动开发（test-driven development）流行起来的 Kent Beck，正好为此准备了一个练习：修改你的代码，写一个需要这项修改的测试，撤销全部改动，然后再以测试先行的方式重做一遍。

<!-- block:q112 type:quote -->
*Embedded post by @KentBeck.*
> 嵌入帖子，作者 @KentBeck。

<!-- block:p113 type:paragraph -->
Google has published an account of its own conversion. Around 2005, the team behind its search web server was in trouble, and at one point more than 80 percent of its releases had bugs bad enough to be rolled back. They made tests mandatory for new code. Within a year, emergency releases fell by half, even as the number of changes hit new highs.
> Google 发布过它自己转变过程的记录。大约在 2005 年，负责其搜索 Web 服务器的团队陷入困境，一度超过 80% 的发布带有严重到必须回滚的 bug。他们规定新代码必须有测试。一年之内，紧急发布减少了一半，尽管变更数量创下新高。

<!-- block:p114 type:paragraph -->
That chapter is free online and is the best introduction to the subject I can point you to. It matters more now than when it was written, because a growing share of the code you are responsible for will be code you didn't type.
> 那一章可以在线免费阅读，也是我能指出的关于这个主题的最佳入门。它现在比写成之时更重要，因为你所负责的代码中，越来越大的一部分将不是你亲手输入的。

<!-- block:p115 type:paragraph -->
The pieces also start to talk to each other here. Suppose a test fails today that passed a thousand commits ago. Git has a command, bisect, that jumps to the middle commit, checks it, and throws away half the history. About ten checks later it has found the commit that broke things.
> 这些部分也在这里开始彼此呼应。假设今天有一个测试失败了，而它在一千次提交之前是通过的。Git 有一条命令 bisect，它跳到中间那次提交，检查它，并丢掉一半历史。大约十次检查之后，它就找到了把事情弄坏的那次提交。

<!-- block:p116 type:paragraph -->
That is the list of a million names again.
> 这又是那一百万个名字的列表。

<!-- block:h117 type:heading -->
## The Order I Would Follow
> 我会遵循的顺序

<!-- block:p118 type:paragraph -->
If you are starting from zero, take CS50x and learn the shell and Git alongside it. Then do Nand to Tetris, with a little discrete math every week. After that, operating systems, then networking, then Crafting Interpreters, and then machine learning with the math you now have a reason to want. Write tests from the moment your programs are longer than a page.
> 如果你从零开始，学习 CS50x，并同时学习 shell 和 Git。然后做 Nand to Tetris，每周配一点离散数学。之后是操作系统，然后是网络，然后是 Crafting Interpreters，然后是机器学习，那时你已经有理由想要那些数学。从你的程序超过一页开始，就写测试。

<!-- block:p119 type:paragraph -->
If you are already working, skip to whichever layer embarrasses you most. For most developers that is operating systems or networking. Computer Systems: A Programmer's Perspective is a good place to land, and Teach Yourself Computer Science names it as one of the two books to read if you will only read two. The other is Martin Kleppmann's Designing Data-Intensive Applications.
> 如果你已经在工作，就跳到最让你难堪的那一层。对大多数开发者来说，那是操作系统或网络。Computer Systems: A Programmer's Perspective 是一个很好的落点，Teach Yourself Computer Science 把它列为如果你只读两本书就该读的两本之一。另一本是 Martin Kleppmann 的 Designing Data-Intensive Applications。

<!-- block:p120 type:paragraph -->
One subject at a time. One main resource for each. One thing you built at the end of it.
> 一次一个科目。每个科目一个主要资源。结束时做出一个东西。

<!-- block:p121 type:paragraph -->
You will forget a lot, and that is fine. The second time you meet an idea, it takes an afternoon.
> 你会忘记很多，这没关系。第二次遇到一个想法时，只需要一个下午。

<!-- block:h122 type:heading -->
## The Full Shelf
> 完整书架

<!-- block:p123 type:paragraph -->
Everything I have mentioned, plus a few extras, in the order you will need it. Take one from each row and leave the rest alone until you finish it. The StackDecode links are mine. Its roadmaps are six-month plans with something to build each month.
> 我提到过的一切，再加上一些额外材料，按你会需要它们的顺序排列。每一行取一个，其余的先放着，直到你完成它。StackDecode 的链接是我自己的。它的路线图是六个月计划，每个月都有要做出来的东西。

<!-- block:p124 type:paragraph -->
The whole map. Teach Yourself Computer Science for the reading list, OSSU for a complete free curriculum, and StackDecode's roadmaps for week-by-week plans.
> 整张地图。阅读清单用 Teach Yourself Computer Science，完整免费课程用 OSSU，按周计划用 StackDecode 的路线图。

<!-- block:p125 type:paragraph -->
Programming. CS50x to start, then StackDecode's free software courses when you want more video.
> 编程。从 CS50x 开始，想要更多视频时再用 StackDecode 的免费软件课程。

<!-- block:p126 type:paragraph -->
Math and algorithms. MIT Mathematics for Computer Science, 3Blue1Brown on linear algebra, Gilbert Strang's MIT linear algebra, The Algorithm Design Manual, and StackDecode's Maths for CS and animated Algorithm Atlas.
> 数学与算法。MIT Mathematics for Computer Science、3Blue1Brown 的线性代数、Gilbert Strang 的 MIT 线性代数、The Algorithm Design Manual，以及 StackDecode 的 Maths for CS 和动画版 Algorithm Atlas。

<!-- block:p127 type:paragraph -->
How a computer works. Nand to Tetris, then Computer Systems: A Programmer's Perspective.
> 计算机如何工作。先 Nand to Tetris，再 Computer Systems: A Programmer's Perspective。

<!-- block:p128 type:paragraph -->
Operating systems. Operating Systems: Three Easy Pieces, with the StackDecode operating systems roadmap and shell project.
> 操作系统。Operating Systems: Three Easy Pieces，以及 StackDecode 的操作系统路线图和 shell 项目。

<!-- block:p129 type:paragraph -->
Networking. Computer Networking: A Top-Down Approach, Beej's Guide, Julia Evans's zines, Wireshark, and StackDecode's networks roadmap and animated TCP and DNS pages.
> 网络。Computer Networking: A Top-Down Approach、Beej's Guide、Julia Evans 的小册子、Wireshark，以及 StackDecode 的网络路线图和动画版 TCP 与 DNS 页面。

<!-- block:p130 type:paragraph -->
Compilers. Crafting Interpreters, the StackDecode compiler roadmap, and its guide to building your own language.
> 编译器。Crafting Interpreters、StackDecode 的编译器路线图，以及它关于构建自己的语言的指南。

<!-- block:p131 type:paragraph -->
AI and machine learning. Neural Networks: Zero to Hero, Karpathy's microgpt, fast.ai, 3Blue1Brown on neural networks, and StackDecode's LLM Library, backpropagation by hand and must-read papers.
> AI 与机器学习。Neural Networks: Zero to Hero、Karpathy 的 microgpt、fast.ai、3Blue1Brown 的神经网络，以及 StackDecode 的 LLM Library、手算反向传播和必读论文。

<!-- block:p132 type:paragraph -->
Linux and the shell. The Missing Semester, The Linux Command Line, and the StackDecode Linux roadmap.
> Linux 与 shell。The Missing Semester、The Linux Command Line，以及 StackDecode 的 Linux 路线图。

<!-- block:p133 type:paragraph -->
Git and GitHub. Learn Git Branching, Pro Git, GitHub's Hello World, and the StackDecode Git roadmap.
> Git 与 GitHub。Learn Git Branching、Pro Git、GitHub 的 Hello World，以及 StackDecode 的 Git 路线图。

<!-- block:p134 type:paragraph -->
Testing. Google's testing chapter, pytest, and the StackDecode software engineering roadmap.
> 测试。Google 的测试章节、pytest，以及 StackDecode 的软件工程路线图。

<!-- block:p135 type:paragraph -->
When you want the next step. Designing Data-Intensive Applications.
> 当你想要下一步时。Designing Data-Intensive Applications。

<!-- block:h136 type:heading -->
## Conclusion
> 结语

<!-- block:p137 type:paragraph -->
I'll leave you with a story about a terminal.
> 最后，我想讲一个关于终端的故事。

<!-- block:p138 type:paragraph -->
In July 2026, Mitchell Hashimoto, who created the terminal app Ghostty, explained on X why it uses less memory than Alacritty, another well-regarded terminal. Both do the same humble job of drawing letters in a grid. By Hashimoto's account, Alacritty spends 24 bytes on every cell of that grid, and Ghostty spends 8.
> 2026 年 7 月，终端应用 Ghostty 的作者 Mitchell Hashimoto 在 X 上解释，为什么它比另一个评价不错的终端 Alacritty 占用更少内存。两者做的是同一件朴素的事：在网格里绘制字母。按 Hashimoto 的说法，Alacritty 为这个网格的每个单元格花费 24 字节，而 Ghostty 花费 8 字节。

<!-- block:p139 type:paragraph -->
Sixteen bytes is nothing. But picture a window 200 characters wide with 10,000 lines of history. That is two million cells, and by my arithmetic the difference comes to 32 megabytes, for the same letters.
> 十六字节算不了什么。但想象一个宽 200 个字符、有 10,000 行历史的窗口。那是两百万个单元格，按我的计算，差异达到 32 兆字节，而显示的是同样的字母。

<!-- block:p140 type:paragraph -->
Much of the saving comes from noticing that most cells look alike. Ghostty stores each style once, in a hash table, and gives the cell a tiny ID that points to it. Rare characters go in a separate table. The grid itself lives in chunks of memory joined in a linked list.
> 节省的很大一部分，来自注意到大多数单元格看起来相似。Ghostty 把每种样式只存一次，放在哈希表（hash table）里，并给单元格一个指向它的很小的 ID。罕见字符放在另一张表里。网格本身存放在由链表（linked list）连接起来的内存块中。

<!-- block:p141 type:paragraph -->
Hash tables, pointers, linked lists. It is the stuff people swear they will never use after the exam.
> 哈希表、指针、链表。这些正是人们发誓考试之后再也不会用到的东西。

<!-- block:p142 type:paragraph -->
A little later Hashimoto added that this is why computer science matters. You can teach it to yourself, the post said, while admitting that college had been the better push in Hashimoto's own case. However you learn it, you end up using it every day.
> 稍后 Hashimoto 补充说，这就是计算机科学重要的原因。那篇帖子说，你可以自学它，同时承认就 Hashimoto 自己而言，大学曾是更好的推动力。无论你如何学习它，你最终每天都会用到它。

<!-- block:q143 type:quote -->
*Embedded post by @mitchellh.*
> 嵌入帖子，作者 @mitchellh。

<!-- block:p144 type:paragraph -->
So open a terminal, type a command, and press Enter. The window you are typing into is somebody's answer to the question.
> 所以，打开终端，输入一条命令，按下回车。你正在输入的这个窗口，就是某人对那个问题给出的答案。

<!-- block:p145 type:paragraph -->
Now go and find out what just happened.
> 现在去弄清楚刚才发生了什么。

## 核心术语与高价值英文表达

- **virtual memory**（虚拟内存）：操作系统给程序的虚构地址空间，幕后再映射到真实内存，使程序以为自己独占内存。 — *"still change the subject when someone says "virtual memory.""*
- **binary search**（二分查找）：在已排序列表中每次丢掉一半不可能的范围，从而用很少的步骤找到目标。 — *"Its binary search page lets you type in your own sorted list"*
- **virtualization**（虚拟化）：操作系统制造的有用假象：每个进程仿佛独占处理器和私有内存。 — *"Virtualization is the lie I just described."*
- **concurrency**（并发）：多个执行过程同时推进时出现的协调问题，例如两个线程同时修改同一个计数器。 — *"Concurrency is what goes wrong when two things happen at once"*
- **bytecode**（字节码）：比源码更接近机器、但仍需由另一个程序执行的中间指令。 — *"Python is compiled to a simpler set of instructions, called bytecode"*
- **test-driven development**（测试驱动开发）：先写出会失败的测试，再写刚好能让测试通过的代码。 — *"Kent Beck, who made test-driven development popular"*
