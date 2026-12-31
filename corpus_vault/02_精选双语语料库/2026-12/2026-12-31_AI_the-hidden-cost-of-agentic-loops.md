---
type: bilingual_article
article_id: 20261231-ai-the-hidden-cost-of-agentic-loops-544dc1
edition_date: '2026-12-31'
track: ai
title: 智能体循环的隐性成本
title_orig: The hidden cost of agentic loops
source_platform: X Article (via X)
author: Steve (Builder.io)
author_handle: '@Steve8708'
original_url: https://x.com/Steve8708/status/2138372693275922875
canonical_url: https://x.com/Steve8708/status/2138372693275922875
published_at: '2026-12-30'
source_lang: en
word_count: 2202
reading_minutes: 10
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 智能体循环的隐性成本
#### The hidden cost of agentic loops

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：X Article (via X) ｜ **作者**：Steve (Builder.io) (@Steve8708)
> - **发布时间**：2026-12-30 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~2202 词（约 10 分钟）
> - **原文链接**：[阅读原文](https://x.com/Steve8708/status/2138372693275922875)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-31_AI_the-hidden-cost-of-agentic-loops_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1-a4.pdf]]

## 今日入选理由

过去 24 小时内的 X 长文，约 2,200 词，94 个书签、49 个赞，书签高于点赞。文章用实测拆解长时间运行的智能体循环为何被缓存写入、压缩和重复启动拖高成本，并给出可执行的交接文件方案，贴合 Agent 工程实战。

## 核心洞察 (TL;DR)

- 长时间运行的智能体循环里，真正昂贵的常常不是输出，而是缓存写入，以及反复重读仍留在对话中的旧日志。
- 降低频率、自动压缩或每次新开对话，都可能因为缓存失效或重新检索而让费用上升。
- 更稳妥的做法是每次启动新会话，并用固定说明文件加一份很短的状态交接，只带走下一次真正需要的内容。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261231-ai-the-hidden-cost-of-agentic-loops-544dc1` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
I recently noticed that one of our engineers was on track to cost us nearly $1 million a year in tokens.
> 我最近注意到，我们有一位工程师按目前的速度，一年的 token 费用将接近 100 万美元。

<!-- block:p002 type:paragraph -->
They had no clue how that was possible. They didn’t feel like their agents were outputting that much.
> 他们完全不知道这怎么可能。他们并不觉得自己的智能体（agent）输出了那么多内容。

<!-- block:p003 type:paragraph -->
Then I looked at mine.
> 然后我看了看自己的用量。

<!-- block:p004 type:paragraph -->
At the rate I was going that week, I was using the equivalent of over $3 million a year in tokens across a bunch of monthly plans.
> 按我那一周的速度，我在好几个月度套餐上的 token 用量，折合一年超过 300 万美元。

<!-- block:p005 type:paragraph -->
I didn’t feel like I was doing that much more than usual. But I was draining my subscriptions faster than ever and I couldn’t figure out why.
> 我并不觉得自己比平时多做了多少事。但我消耗订阅额度的速度前所未有，却搞不清原因。

<!-- block:h006 type:heading -->
### The surprise line item
> 意外的费用项

<!-- block:p007 type:paragraph -->
I love agent loops. I use them to automatically fix bugs people report, review PRs, reply to people on Slack, you name it.
> 我喜欢智能体循环（agent loops）。我用它们自动修复别人报告的 bug、审查 PR、在 Slack 上回复别人，诸如此类。

<!-- block:p008 type:paragraph -->
If you’re running loops or you’ve built yourself a “software factory,” you’re probably hitting the same issues.
> 如果你正在运行这类循环，或者给自己搭了一座“软件工厂”（software factory），你很可能也遇到了同样的问题。

<!-- block:p009 type:paragraph -->
When I looked at the breakdown for one of my Claude loops, input and output tokens, including all the cache reads, were only 10% of the cost.
> 我查看其中一个 Claude 循环的费用明细时发现，输入和输出 token，连同所有缓存读取（cache reads），只占总成本的 10%。

<!-- block:p010 type:paragraph -->
The other 90% went to cache writes.
> 另外 90% 花在了缓存写入（cache writes）上。

<!-- block:p011 type:paragraph -->
Cache writes?!
> 缓存写入？！

<!-- block:p012 type:paragraph -->
We checked that engineer’s Claude usage for the month, and it was the same for him too.
> 我们查了那位工程师当月的 Claude 用量，他也是一样。

<!-- block:h013 type:heading -->
### The cache write problem
> 缓存写入问题

<!-- block:p014 type:paragraph -->
Say Claude reads a giant build log, changes a line of code and runs the tests.
> 假设 Claude 读了一份巨大的构建日志，改了一行代码，然后运行测试。

<!-- block:p015 type:paragraph -->
When the tests finish, Claude gets the conversation all over again. Including that giant build log.
> 测试结束后，Claude 会再次收到整段对话。包括那份巨大的构建日志。

<!-- block:p016 type:paragraph -->
The first time around, Claude processes the log and saves that work. Those input tokens get billed at the cache write rate instead of the regular input rate.
> 第一次，Claude 处理这份日志并保存这项工作。这些输入 token 按缓存写入费率计费，而不是按普通输入费率。

<!-- block:p017 type:paragraph -->
Next time, Claude can reuse that work for a fraction of the price. That’s a cache read.
> 下一次，Claude 可以用很低的价格复用这项工作。这就是缓存读取。

<!-- block:i018 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_001.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p019 type:paragraph -->
On Opus 5.6, a one-hour cache write costs 40 times as much per token as a read. An hour is the default in Claude Code on a plan.
> 在 Opus 5.6 上，一小时缓存写入的每 token 成本是读取的 40 倍。在套餐版 Claude Code 中，一小时是默认时长。

<!-- block:p020 type:paragraph -->
That loop that spent 90% on writes? Its job was to check if any of my other agents were stuck. Every 10 minutes it would pull up lists of what they were working on.
> 那个把 90% 花在写入上的循环，任务是检查我的其他智能体有没有卡住。它每 10 分钟拉取一次它们正在处理的工作列表。

<!-- block:p021 type:paragraph -->
Across 88 runs, Claude read three times as many tokens from cache as it wrote. The writes still cost 13 times as much.
> 在 88 次运行中，Claude 从缓存读取的 token 是写入的三倍。写入的费用仍然是读取的 13 倍。

<!-- block:p022 type:paragraph -->
Using API prices as a rough guide to what’s eating through my weekly limits, I found over 40% of my Claude cost that week went to cache writes.
> 我用 API 价格粗略估算是什么在消耗我的每周额度，发现那一周我超过 40% 的 Claude 成本花在了缓存写入上。

<!-- block:p023 type:paragraph -->
Then I found another conversation where over 60% of the cost was cache reads.
> 后来我又发现另一段对话，超过 60% 的成本花在了缓存读取上。

<!-- block:p024 type:paragraph -->
How do you spend that much on the “cheap” tokens?
> 怎么会在这些“便宜”的 token 上花掉这么多？

<!-- block:h025 type:heading -->
### How the cost adds up
> 成本是如何累积的

<!-- block:p026 type:paragraph -->
Say you’ve got an agent watching all your PRs. At 8 a.m. it finds a broken build, reads the log and pushes a fix.
> 假设你有一个智能体在盯着所有 PR。早上 8 点，它发现构建失败，读取日志并推送了一个修复。

<!-- block:p027 type:paragraph -->
At 8:30 a.m. everything’s green. At 9 a.m. it’s still green.
> 早上 8:30，一切正常。早上 9 点，仍然正常。

<!-- block:p028 type:paragraph -->
Guess what’s still in the conversation.
> 猜猜对话里还留着什么。

<!-- block:i029 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_002.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p030 type:paragraph -->
This is what Claude Code is optimized for. Give it one big job and let it grind through it. It can keep referring back to that log, dirt cheap, until it figures out the problem.
> 这正是 Claude Code 所优化的场景：交给它一件大事，让它一路做下去。它可以一直非常便宜地回看那份日志，直到把问题弄清楚。

<!-- block:p031 type:paragraph -->
But my loop keeps running long after the bug is fixed.
> 但我的循环在 bug 修好之后仍会继续运行很久。

<!-- block:p032 type:paragraph -->
I’m paying for that log on the next check. And on every tool call it takes to do that check. And now there’s a second build log. And a third.
> 下一次检查时，我还在为那份日志付费。这次检查中的每一次工具调用也是如此。然后又出现了第二份构建日志。接着是第三份。

<!-- block:h033 type:heading -->
### The timing paradox
> 时间悖论

<!-- block:p034 type:paragraph -->
You’d think if you ran your loop less often, it’d cost you less, right?
> 你可能会想，如果降低循环频率，成本就会下降，对吧？

<!-- block:p035 type:paragraph -->
I looked at over 280k requests in long Opus conversations. I checked how long Claude sat idle between requests and how much the next one cost.
> 我查看了长时间 Opus 对话中的 28 万多次请求。我检查了 Claude 在两次请求之间空闲了多久，以及下一次请求花了多少钱。

<!-- block:i036 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_003.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p037 type:paragraph -->
When the gap was an hour or more, the median cost of the next request was 21 times as high.
> 当间隔达到一小时或更长时，下一次请求的成本中位数高出 21 倍。

<!-- block:p038 type:paragraph -->
Why? In Claude Code, every cache hit restarts the clock.
> 为什么？在 Claude Code 中，每次缓存命中都会重新开始计时。

<!-- block:p039 type:paragraph -->
Come back in half an hour and Claude can read the old conversation from cache and just write the new stuff. Come back in two hours and it may have to write the whole thing again.
> 半小时后回来，Claude 可以从缓存读取旧对话，只写入新增内容。两小时后回来，它可能不得不把整段对话重新写入一遍。

<!-- block:p040 type:paragraph -->
With an API key, the default is five minutes. You can set promptCacheTtl to 1h if you want an hour.
> 使用 API key 时，默认是五分钟。如果你想要一小时，可以把 promptCacheTtl 设为 1h。

<!-- block:h041 type:heading -->
### Should my loops run every 30 minutes?
> 我的循环应该每 30 分钟运行一次吗？

<!-- block:p042 type:paragraph -->
I wouldn’t wake an agent up just to keep the cache warm.
> 我不会只为了让缓存保持温热而叫醒一个智能体。

<!-- block:p043 type:paragraph -->
Remember that build log from the PR my agent already fixed?
> 还记得我的智能体已经修好的那个 PR 的构建日志吗？

<!-- block:p044 type:paragraph -->
Say it stays in the conversation. If my agent checks every half hour and reads that log just once per check, that’s 48 reads a day.
> 假设它留在对话里。如果我的智能体每半小时检查一次，并且每次检查只读一遍那份日志，一天就是 48 次读取。

<!-- block:p045 type:paragraph -->
On Opus, 40 reads cost as much as the original one-hour cache write. The last eight put you 20% over.
> 在 Opus 上，40 次读取的成本就等于最初那次一小时缓存写入。最后 8 次会让你超出 20%。

<!-- block:i046 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_004.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p047 type:paragraph -->
That’s just one log. Every time the agent checks another PR, there’s more to read next time.
> 这还只是一份日志。智能体每多检查一个 PR，下一次就要多读一些内容。

<!-- block:p048 type:paragraph -->
That conversation where reads were over 60% of the cost? It made over 9k requests in 52 hours.
> 那段读取成本超过 60% 的对话？它在 52 小时里发出了 9,000 多次请求。

<!-- block:p049 type:paragraph -->
And good luck timing this perfectly across models.
> 而且，想在不同模型之间把这个时机卡准，祝你好运。

<!-- block:p050 type:paragraph -->
OpenAI lists a 30-minute default for its newer API models. In Codex I regularly saw cache hits after an hour. On one half-hour loop in Antigravity, Gemini started 19 of 26 quiet runs with mostly uncached input.
> OpenAI 为其较新的 API 模型列出的默认时长是 30 分钟。在 Codex 中，我经常在一小时后仍看到缓存命中。在 Antigravity 的一个半小时循环里，Gemini 在 26 次安静运行中，有 19 次一开始几乎都是未缓存的输入。

<!-- block:h051 type:heading -->
### Can’t you just compact it?
> 难道不能直接压缩吗？

<!-- block:p052 type:paragraph -->
I suggested this to my agent every time we looked into it.
> 每次我们排查这个问题时，我都会向我的智能体提出这个建议。

<!-- block:p053 type:paragraph -->
Auto-compact gets the model to summarize the conversation when you’re running out of room. Across 417 of my Claude compactions, the median went from 365k input tokens to 87k on the next request.
> 自动压缩（auto-compact）会在空间快用完时，让模型总结这段对话。在我的 417 次 Claude 压缩中，下一次请求的输入 token 中位数从 365k 降到了 87k。

<!-- block:p054 type:paragraph -->
87k is still a lot.
> 87k 仍然很多。

<!-- block:p055 type:paragraph -->
What if I set the auto-compact limit really low?
> 如果我把自动压缩的上限设得很低呢？

<!-- block:p056 type:paragraph -->
We told Codex to compact at 75k tokens. It kept 153 of the messages from our side of the conversation. The next request was still 115k tokens.
> 我们让 Codex 在 75k token 时压缩。它保留了我们这边对话中的 153 条消息。下一次请求仍然有 115k token。

<!-- block:p057 type:paragraph -->
The limit tells it when to compact. It doesn’t tell it how much to throw away.
> 这个上限告诉它何时压缩，并不告诉它该丢掉多少。

<!-- block:p058 type:paragraph -->
So it compacted again. And again.
> 于是它又压缩了一次。然后再一次。

<!-- block:p059 type:paragraph -->
We’d created a compaction loop of death. Ten compactions in seven minutes. We spent 24 times as many output tokens summarizing as we did on the calls right after.
> 我们制造了一个压缩的死亡循环。七分钟内压缩了十次。我们花在总结上的输出 token，是紧随其后那些调用的 24 倍。

<!-- block:p060 type:paragraph -->
You do not want to turn that on globally.
> 你绝对不想全局打开这个设置。

<!-- block:i061 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_005.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p062 type:paragraph -->
Can’t I tell it to compact down to just the stuff I need?
> 我能不能让它只压缩到我需要的内容？

<!-- block:p063 type:paragraph -->
I tried this in Claude Code and Codex with the same debugging problem.
> 我在 Claude Code 和 Codex 里，用同一个调试问题试了这个办法。

<!-- block:p064 type:paragraph -->
When I asked Claude in plain English to compact the conversation down to a tiny note, it wrote me a lovely little note.
> 当我用平常的英语让 Claude 把对话压缩成一张很小的笔记时，它给我写了一张漂亮的小笔记。

<!-- block:p065 type:paragraph -->
The next request still had 104k tokens. It had just added the note to the conversation.
> 下一次请求仍然有 104k token。它只是把那张笔记加进了对话。

<!-- block:p066 type:paragraph -->
Using /compact actually shrank it to about 30k. I tried again with very specific instructions about what to keep. About 29k.
> 使用 /compact 确实把它缩到了大约 30k。我又试了一次，并非常具体地说明要保留什么。大约 29k。

<!-- block:p067 type:paragraph -->
You can steer the summary. You don’t get to choose everything that stays in the conversation. Codex even kept the logs I’d pasted in.
> 你可以引导摘要的写法。但你无法决定对话里留下的全部内容。Codex 甚至保留了我粘贴进去的日志。

<!-- block:p068 type:paragraph -->
Why not compact every turn?
> 为什么不每一轮都压缩？

<!-- block:p069 type:paragraph -->
Besides keeping way more than you might want, you’re paying to summarize the conversation every time.
> 除了它保留的内容可能远多于你想要的，你每次都在为总结对话付费。

<!-- block:p070 type:paragraph -->
And when you replace the history, a lot of what was cached no longer matches. Claude had to write almost 25k tokens back to cache on the very next request.
> 而且当你替换历史记录时，许多原先缓存的内容就对不上了。Claude 在紧接着的下一次请求中，不得不把将近 25k token 重新写回缓存。

<!-- block:i071 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_006.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p072 type:paragraph -->
Compaction’s great when I’m halfway through debugging something and need room to finish.
> 当我调试到一半、需要腾出空间才能做完时，压缩非常有用。

<!-- block:p073 type:paragraph -->
But take my loop that cleans up old worktrees when my agents fill up my hard drive.
> 但看看我那个在智能体把硬盘塞满时清理旧 worktree 的循环。

<!-- block:p074 type:paragraph -->
Why would I want a summary of yesterday’s disk space?
> 我为什么会想要一份昨天磁盘空间的摘要？

<!-- block:h075 type:heading -->
### Should I start a new chat every time?
> 我应该每次都开一个新对话吗？

<!-- block:p076 type:paragraph -->
I switched three loops from keeping the conversation to starting fresh each run.
> 我把三个循环从保留对话，改成每次运行都重新开始。

<!-- block:p077 type:paragraph -->
The median cost per run went up on all three.
> 这三个循环每次运行的成本中位数都上升了。

<!-- block:p078 type:paragraph -->
One of my agents charts how fast we’re merging PRs so I can see when we’re slowing down. It runs every hour and takes about a minute and a half.
> 我有一个智能体会绘制我们合并 PR 的速度，好让我看到我们什么时候变慢了。它每小时运行一次，大约需要一分半钟。

<!-- block:p079 type:paragraph -->
That leaves 58 and a half minutes between runs. Just inside that one-hour cache.
> 两次运行之间剩下 58 分半钟。刚好还在那一小时缓存之内。

<!-- block:p080 type:paragraph -->
I compared 35 charts Claude made in the same conversation with 80 it made starting fresh each hour.
> 我比较了 Claude 在同一段对话里做的 35 张图，以及它每小时重新开始后做的 80 张图。

<!-- block:i081 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_007.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p082 type:paragraph -->
58% fewer tokens. 33% more expensive.
> token 少了 58%。费用却贵了 33%。

<!-- block:p083 type:paragraph -->
We’d gotten rid of a ton of cheap reads. But now Claude had to go dig up the information it needed all over again. It went from writing about 10k tokens to cache per chart to 46k.
> 我们去掉了大量便宜的读取。但现在 Claude 不得不重新去找它需要的信息。每张图写入缓存的 token，从大约 10k 变成了 46k。

<!-- block:p084 type:paragraph -->
And that agent checking if my other agents were stuck? The one spending 90% on cache writes?
> 还有那个检查我其他智能体是否卡住的智能体呢？就是那个把 90% 花在缓存写入上的？

<!-- block:p085 type:paragraph -->
It already started fresh every time.
> 它本来就是每次都重新开始。

<!-- block:p086 type:paragraph -->
Every ten minutes it had to go fetch those lists again.
> 它每十分钟都得重新去拉取那些列表。

<!-- block:p087 type:paragraph -->
Starting fresh is only half of it. You have to control what it starts with.
> 重新开始只是一半。你还必须控制它一开始带着什么。

<!-- block:h088 type:heading -->
### How I saved 68% on thread startup
> 我如何把线程启动成本降低 68%

<!-- block:p089 type:paragraph -->
One of my favorite loops picks up bug reports in Slack. It gets the bug fixed or asks for more info, then follows up in the original thread when the fix is live.
> 我最喜欢的循环之一会接手 Slack 里的 bug 报告。它会修好 bug，或者询问更多信息，然后在修复上线后回到原来的帖子里跟进。

<!-- block:p090 type:paragraph -->
The first thing a fresh thread has to figure out is which conversations still need a reply. That’s the startup cost I measured.
> 一个全新线程首先要弄清楚的，是哪些对话还需要回复。这就是我测量的启动成本。

<!-- block:p091 type:paragraph -->
I watched it dig through a giant Markdown file to figure out which 49 conversations to check for replies.
> 我看着它翻一份巨大的 Markdown 文件，以确定要检查哪 49 个对话是否有回复。

<!-- block:p092 type:paragraph -->
On the next run it did the whole thing again. Same 49 conversations.
> 下一次运行，它又把整件事做了一遍。还是那 49 个对话。

<!-- block:p093 type:paragraph -->
Why didn’t I just give it the list?
> 我为什么不直接把列表给它？

<!-- block:p094 type:paragraph -->
I tried it both ways in fresh Opus sessions. Claude got either every version of the list or just the latest one.
> 我在全新的 Opus 会话里两种方式都试了。Claude 拿到的要么是这份列表的所有版本，要么只是最新的一份。

<!-- block:i095 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_008.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p096 type:paragraph -->
Claude picked the right conversations all 42 times. With the snapshot, figuring out where to look cost 68% less.
> Claude 在全部 42 次里都选对了对话。使用快照后，弄清该看哪里的成本降低了 68%。

<!-- block:p097 type:paragraph -->
That’s work this agent does every hour, all day, every day.
> 这是这个智能体每小时、整天、每天都要做的工作。

<!-- block:h098 type:heading -->
### Control exactly what your agent hands off
> 精确控制你的智能体交接什么

<!-- block:p099 type:paragraph -->
Here’s how I set up my long-running loops now.
> 下面是我现在设置长时间运行循环的方式。

<!-- block:p100 type:paragraph -->
I set the scheduled task to start a fresh session every time and point it at a folder with two files.
> 我把定时任务设为每次都开启一个全新会话，并让它指向一个放着两个文件的文件夹。

<!-- block:p101 type:paragraph -->
1. thread-instructions.md — Write this once. What’s the job, how do you do it and when should you stop?
> 1. thread-instructions.md —— 这个文件只写一次。任务是什么，怎么做，以及何时停止？

<!-- block:p102 type:paragraph -->
For a Sentry bug fixer, I’d use something like this.
> 对于一个修复 Sentry bug 的智能体，我会用类似这样的内容。

<!-- block:c103 type:code -->
```
```
Check for new Sentry errors and replies on open bugs. 
Reproduce each new bug before opening a PR. 
If there’s already a PR, update it. 
If nothing’s changed, stop.

```
```
> ```
Check for new Sentry errors and replies on open bugs. 
Reproduce each new bug before opening a PR. 
If there’s already a PR, update it. 
If nothing’s changed, stop.

```

<!-- block:p104 type:paragraph -->
2. thread-state.md — This is the part the agent updates. What’s still open? What did it learn that’ll save the next run a bunch of work?
> 2. thread-state.md —— 这是智能体要更新的部分。还有什么没完成？它学到了什么，能让下一次运行省下大量工作？

<!-- block:c105 type:code -->
```
```
Checked through 9 a.m. Checkout timeout has a fix in PR #42. Waiting for CI. If it fails again, run the test with two tabs open.
```
```
> ```
Checked through 9 a.m. Checkout timeout has a fix in PR #42. Waiting for CI. If it fails again, run the test with two tabs open.
```

<!-- block:i106 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_009.png]]

<!-- block:p107 type:paragraph -->
Here’s the prompt for the scheduled task.
> 下面是定时任务的提示词。

<!-- block:c108 type:code -->
```
```markdown
Read thread-instructions.md and thread-state.md. 
Do the job. After a successful check, replace thread-state.md with the latest checkpoint, open work and anything you learned that the next run needs. 
Keep it under 10 lines. Fetch older details only if you need them.

```
```
> ```markdown
Read thread-instructions.md and thread-state.md. 
Do the job. After a successful check, replace thread-state.md with the latest checkpoint, open work and anything you learned that the next run needs. 
Keep it under 10 lines. Fetch older details only if you need them.

```

<!-- block:p109 type:paragraph -->
The trick is being specific about what to carry over.
> 诀窍在于明确要带走什么。

<!-- block:p110 type:paragraph -->
In that debugging test, “give me a short summary” lost important details. Asking for the exact cause, fixes we’d ruled out and the test that would prove it was fixed kept everything I checked.
> 在那次调试测试中，“给我一个简短摘要”丢掉了重要细节。要求写明确切原因、我们已经排除的修复，以及能证明问题已修好的测试，则保留了我检查过的全部内容。

<!-- block:p111 type:paragraph -->
In Claude Code, writing that handoff and doing the next two turns cost 65% less than using focused compaction. In Codex the first request used 79% fewer input tokens.
> 在 Claude Code 中，写出这份交接并完成接下来两轮，比使用聚焦压缩便宜 65%。在 Codex 中，第一次请求使用的输入 token 少了 79%。

<!-- block:h112 type:heading -->
### Which setup for which task?
> 哪种任务用哪种设置？

<!-- block:l113 type:list_item -->
- Everyday coding. Leave the defaults alone.
> 日常编码。保持默认设置。

<!-- block:l114 type:list_item -->
- Short-running loops. Watching one PR until CI passes? Keep the conversation. While it’s cached, that can be the cheapest option. Try /loop 30m check CI on this PR until it passes in Claude Code.
> 短时循环。盯着一个 PR 直到 CI 通过？保留这段对话。在它仍被缓存时，这可能是最便宜的选项。可以在 Claude Code 里试试 /loop 30m check CI on this PR until it passes。

<!-- block:l115 type:list_item -->
- Long-running loops and factories. Use a scheduled task with a fresh session and a short handoff.
> 长时间运行的循环和工厂。使用定时任务，每次开启全新会话，并带上一份简短交接。

<!-- block:i116 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_010.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:h117 type:heading -->
### How to set up long-running loops
> 如何设置长时间运行的循环

<!-- block:p118 type:paragraph -->
Here’s the part I found confusing. Where you see the runs and what the agent remembers are two separate things.
> 我觉得容易混淆的是这一点：你在哪里看到这些运行，和智能体记住了什么，是两件分开的事。

<!-- block:p119 type:paragraph -->
Claude Code Desktop. Go to Code → Scheduled → New task and choose Local. Pick the folder with your two files and paste in the prompt. Each run starts fresh. You can show one row per task in the sidebar and click into History for past runs. /loop keeps the current conversation.
> Claude Code Desktop。进入 Code → Scheduled → New task，并选择 Local。选中放着你那两个文件的文件夹，粘贴提示词。每次运行都会重新开始。你可以在侧边栏里让每个任务只显示一行，并点进 History 查看过去的运行。/loop 会保留当前对话。

<!-- block:p120 type:paragraph -->
Codex. In the desktop app, ask “Schedule this every 30 minutes in this project. Start a new chat each run.” Add the prompt above. You’ll find the runs under Scheduled. If you ask it to come back to this chat, it keeps the history.
> Codex。在桌面应用中说：“Schedule this every 30 minutes in this project. Start a new chat each run.” 再加上面的提示词。你可以在 Scheduled 下找到这些运行。如果你让它回到这个对话，它会保留历史。

<!-- block:p121 type:paragraph -->
Antigravity. In Automations, choose “New conversation each run.” The local default is to reuse the conversation. Weirdly, if you type /automation instead, a fresh conversation is already the default. Turn it on in Automations.
> Antigravity。在 Automations 中选择 “New conversation each run.” 本地默认是复用对话。奇怪的是，如果你改输入 /automation，全新对话反而是默认设置。请在 Automations 里打开它。

<!-- block:h122 type:heading -->
### Solving the exploding threads problem
> 解决线程爆炸问题

<!-- block:p123 type:paragraph -->
Depending on your setup, you can wind up with 48 chats a day for one loop. Or the whole thing gets buried in a separate tab.
> 取决于你的设置，一个循环一天可能产生 48 个对话。或者整件事被埋进一个单独的标签页。

<!-- block:i124 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_011.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p125 type:paragraph -->
I want one pinned thread per loop. I want to scroll back and see everything it’s been doing. I just don’t want my agent loading that entire history every time it wakes up.
> 我想让每个循环只有一个置顶线程。我想往回滚动，看到它一直在做什么。我只是不想让智能体每次醒来都加载全部历史。

<!-- block:p126 type:paragraph -->
I use T3 Code to run my Claude, Codex and Antigravity threads side by side.
> 我用 T3 Code 并排运行我的 Claude、Codex 和 Antigravity 线程。

<!-- block:p127 type:paragraph -->
I wanted different compaction settings for different threads. So I modded T3 Code to let me right-click any thread and pick one.
> 我想给不同线程设置不同的压缩方式。于是我改了 T3 Code，让我可以右键任意线程并选择一种。

<!-- block:i128 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_012.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p129 type:paragraph -->
Standard leaves the defaults alone. Eager compacts earlier. Stateless starts each turn fresh.
> Standard 保持默认设置。Eager 会更早压缩。Stateless 每一轮都重新开始。

<!-- block:p130 type:paragraph -->
Loop automates the handoff I described above. Each run starts fresh with my instructions and a little editable note. I tell the agent to replace the note after each run.
> Loop 会自动完成我上面描述的交接。每次运行都重新开始，带着我的说明和一张可编辑的小笔记。我让智能体在每次运行后替换这张笔记。

<!-- block:p131 type:paragraph -->
If either of us needs to look something up, the full history’s right there. I can even ask my agent to change the setting for me.
> 如果我或它需要查什么，完整历史就在那里。我甚至可以让智能体替我更改这个设置。

<!-- block:p132 type:paragraph -->
I’ve been building Agent Native to make it easy to share stuff like this. It’s kind of like a package manager for modding open source software.
> 我一直在做 Agent Native，让分享这类东西变得容易。它有点像一个用于改造开源软件的包管理器。

<!-- block:p133 type:paragraph -->
You can install my setup with this command.
> 你可以用这条命令安装我的设置。

<!-- block:p134 type:paragraph -->
npx an-mod@latest t3 thread-compaction
> npx an-mod@latest t3 thread-compaction

<!-- block:p135 type:paragraph -->
Or open Agent Native Desktop, search for “thread compaction” and click Get. If it doesn’t show up, use the command above.
> 或者打开 Agent Native Desktop，搜索 “thread compaction”，然后点击 Get。如果没有出现，就用上面的命令。

<!-- block:p136 type:paragraph -->
Either way, you get a custom build of T3 Code with the mod applied.
> 无论哪种方式，你都会得到一个应用了该改造的 T3 Code 定制构建。

<!-- block:i137 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_013.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

<!-- block:p138 type:paragraph -->
Check out the mod and let me know what you think.
> 看看这个改造，并告诉我你的想法。

<!-- block:p139 type:paragraph -->
There are a bunch of other mods you can try, too.
> 还有很多其他改造可以试试。

<!-- block:p140 type:paragraph -->
I use Simple Sidebar to keep my T3 threads in order.
> 我用 Simple Sidebar 整理我的 T3 线程。

<!-- block:p141 type:paragraph -->
And with Live Component in VS Code, you can drag a number in your React code and watch the component update right between the lines.
> 而用 VS Code 里的 Live Component，你可以拖动 React 代码中的一个数字，看着组件就在行间更新。

<!-- block:i142 type:image -->
![[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1_fig_014.png]]
*Video embedded in the article (poster frame).*
> 文章中嵌入的视频（封面帧）。

## 核心术语与高价值英文表达

- **cache write**（缓存写入）：模型第一次处理并保存一段输入时所产生的计费，单价远高于之后的缓存读取。 — *"The other 90% went to cache writes."*
- **cache read**（缓存读取）：复用先前已写入缓存的内容，单价较低，但在长循环里反复读取仍会累积成本。 — *"That’s a cache read."*
- **agent loop**（智能体循环）：按时间或事件反复唤醒智能体去检查、修复或跟进任务的自动化流程。 — *"I love agent loops."*
- **compaction**（上下文压缩）：在上下文接近上限时让模型总结历史；它能缩小输入，但不保证只留下真正需要的内容。 — *"Can’t you just compact it?"*
- **handoff**（交接）：下一次运行开始前交给智能体的简短状态说明，用来替代整段旧对话。 — *"Control exactly what your agent hands off"*
- **software factory**（软件工厂）：由多个自动循环持续处理缺陷、审查和回复的工程自动化系统。 — *"you’ve built yourself a “software factory,”"*
