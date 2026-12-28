---
type: bilingual_article
article_id: 20261228-ai-endings-and-beginnings-eff5df
edition_date: '2026-12-28'
track: ai
title: 终结与开端
title_orig: Endings and Beginnings
source_platform: Blog (via X)
author: Armin Ronacher
author_handle: '@mitsuhiko'
original_url: https://x.com/mitsuhiko/status/2137142424019615982
canonical_url: https://lucumr.pocoo.org/2026/12/27/endings-and-beginnings
published_at: '2026-12-27'
source_lang: en
word_count: 2459
reading_minutes: 11
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 终结与开端
#### Endings and Beginnings

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：Blog (via X) ｜ **作者**：Armin Ronacher (@mitsuhiko)
> - **发布时间**：2026-12-27 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~2459 词（约 11 分钟）
> - **原文链接**：[阅读原文](https://lucumr.pocoo.org/2026/12/27/endings-and-beginnings) ｜ [X 原帖](https://x.com/mitsuhiko/status/2137142424019615982)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-28_AI_endings-and-beginnings_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261228-ai-endings-and-beginnings-eff5df-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261228-ai-endings-and-beginnings-eff5df-a4.pdf]]

## 今日入选理由

过去24小时内书签最高的达标AI长文：Armin Ronacher年终长文约2,500词，1,453书签、1,506赞，讨论智能体工程如何改变软件、开源与人的位置，不是新闻或发布稿。

## 核心洞察 (TL;DR)

- 瓶颈已经从“人类写得慢”转到验证系统和迭代环境太慢。面向智能体的语言和工具正在变得人类难读，并会把不愿使用智能体的人排除在外。
- 软件可以被智能体快速克隆并做得更好，作品数量暴增后，单件作品很难再靠投入的人力来衡量价值。与其哀悼旧方法，不如承认变化并参与引导。
- 开源社区若只退出讨论，就会失去塑造未来的机会。模型的权力不应只由少数私营公司决定，下一代已经在这项技术中长大，需要有经验的人参与对话。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261228-ai-endings-and-beginnings-eff5df` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
Looking back at this year, I was very wrong. In January I was convinced that models had peaked and that we had already seen most of the change they would bring to software engineering.
> 回望这一年，我错得很厉害。一月时，我确信模型已经见顶，它们给软件工程带来的变化，我们已经看到了大半。

<!-- block:p002 type:paragraph -->
It felt this way because the way we wrote software throughout most of 2026 was more or less the same and the code we produced looked similar too. But the shift in capabilities of the models has fundamentally changed my view of the world. If I look at what models do today versus what they did a year ago, it’s clear that profound changes are happening to our industry.
> 之所以会有这种感觉，是因为 2026 年大部分时间里，我们写软件的方式大体没变，产出的代码看起来也差不多。但模型能力的跃迁，已经从根本上改变了我看待世界的方式。如果把模型今天能做的事和一年前相比，很清楚，我们这个行业正在发生深刻的变化。

<!-- block:h003 type:heading -->
### New Bottlenecks
> 新的瓶颈

<!-- block:p004 type:paragraph -->
At the beginning of the year I wrote about how humans are now the bottleneck. I’m ending the year realizing that’s no longer true, because we are increasingly leaving the loop. What holds us back now are our inefficient systems. I cannot tell you how many times I entered a room in the last two months and heard MacBooks with their fans spinning. And compared to some of my peers we’re living in the past here, because more and more software engineers are moving off their local machines towards doing development in ephemeral boxes in the cloud where you can’t hear the fan. But the problem is the same there: it takes us minutes to verify instead of milliseconds where we want to land.
> 年初我写过，人类如今成了瓶颈（bottleneck）。到年底我意识到，这已经不再成立，因为我们正越来越多地离开回路（loop）。现在拖住我们的，是效率低下的系统。过去两个月，我走进房间时听到 MacBook 风扇狂转的次数，已经数不清了。和一些同行相比，我们在这里还活在过去，因为越来越多软件工程师正离开本地机器，转到云端那些临时的开发环境里，在那里听不到风扇声。但问题是一样的：我们想落到以毫秒计的验证，实际却要花上几分钟。

<!-- block:p005 type:paragraph -->
There is now a push to not just make languages that are more efficient for agents, but also to create programming environments that are just fundamentally faster to iterate on.
> 现在有一股推动力，不只是要做出对智能体（agent）更高效的语言，还要创造从根本上就能更快迭代的编程环境。

<!-- block:p006 type:paragraph -->
And yes, those languages themselves are built at such speeds that it challenges human comprehension. Blood is 1.5 million lines of code and was written in two months. And yet it makes no sense to dismiss it as slop. It’s shockingly impressive for something produced this quickly, and it won’t be the last programming language shipped this way.
> 而且，这些语言本身的构建速度，已经超出了人类的理解。Blood 有 150 万行代码，两个月就写完了。但把它斥为粗制滥造的废料（slop）并不成立。对一个如此迅速产出的东西来说，它惊人地令人印象深刻，而且它不会是最后一个以这种方式发布的编程语言。

<!-- block:h007 type:heading -->
### Looking At Code
> 还要看代码吗

<!-- block:p008 type:paragraph -->
More and more I’m skipping the last pieces that remind me of traditional software engineering. Why are we still looking at code? The path we’re on will ask very different questions, and very soon. The entire concept of a programming language that is to be consumed by a human programmer already looks archaic. We’re testing the waters of formal verification right in our runtimes and languages that do away with syntax and source code entirely.
> 我越来越多地跳过那些仍让我想起传统软件工程的最后环节。我们为什么还要看代码？我们正在走的这条路，很快就会提出非常不同的问题。那种供人类程序员阅读和消费的编程语言，整个概念已经显得过时。我们正在运行时里试探形式化验证（formal verification），也在试探那些彻底抛弃语法和源代码的语言。

<!-- block:p009 type:paragraph -->
We are looking for ways to do the least amount of work as we iterate with the highest amount of compile time verification. On that path, we’re going to throw all the things overboard that we once held dear and important. It’s not just that languages will release without documentation for humans, we will also ship them with tooling that is just made for agents. You can already see quite a bit of this with the new agentic languages that people are working on. Their compiler output is minimal and largely human unreadable but perfect for an agent to work with.
> 我们在寻找这样的办法：迭代时做最少的工作，同时获得尽可能多的编译期验证（compile time verification）。沿着这条路，我们会把曾经珍视、认为重要的东西统统抛掉。不只是语言发布时不再附带给人看的文档，我们还会给它们配上专为智能体制作的工具。在人们正在做的新型智能体语言里，已经能看到不少这样的迹象。它们的编译器输出极少，而且大多人类难以阅读，却非常适合智能体处理。

<!-- block:p010 type:paragraph -->
What follows from this is uncomfortable. None of this recent development was intentionally made to exclude anyone, but it will by necessity. These languages are no longer meant for us humans. The documentation, to the degree that it exists, is now frequently hill climbed to be efficient for agents rather than people, with exactly the results that you expect: terse and unreadable. And with that, they shut out anyone not willing or able to use agents.
> 由此而来的结果令人不安。最近这些发展并不是有意要把谁排除在外，但它必然会如此。这些语言已经不再是为我们人类准备的。文档即便存在，如今也常常被优化成对智能体高效，而不是对人高效，结果正如你所料：简短而难读。这样一来，它们就把不愿或不能使用智能体的人关在了门外。

<!-- block:h011 type:heading -->
### Bringing My Friends Along
> 带上我的朋友们

<!-- block:p012 type:paragraph -->
As engineering moves in this direction, some people will not come along. For most of the people I know, that is not a question of ability or even of money. It’s a choice, and often a principled one.
> 当工程朝这个方向走时，有些人不会跟上来。对我认识的大多数人来说，这不是能力问题，甚至也不是钱的问题。这是一种选择，而且往往是出于原则的选择。

<!-- block:p013 type:paragraph -->
Some of them that haven’t made the move yet will leave the industry rather than adopt these tools, and I understand why. The argument about whether this technology works is settled as the evidence is overwhelming. The conversation even by skeptics has moved on to whether we should be using it for moral or ethical reasons or what it does to their communities or their sanity. Those concerns are all real, and there are many of them.
> 其中一些还没有迈出这一步的人，宁可离开这个行业，也不愿采用这些工具，我理解原因。关于这项技术是否有效的争论已经结束，因为证据已经压倒性地充分。即便是怀疑者，讨论也已经转向：出于道德或伦理理由，我们是否应该使用它，以及它会对他们的社群或精神状态造成什么影响。这些担忧都是真实的，而且为数不少。

<!-- block:p014 type:paragraph -->
The moral and societal challenges bother me too and I think we need to take them seriously. Yet the world will not pause until we have them figured out.
> 道德和社会层面的挑战也困扰着我，我认为我们必须认真对待。但世界不会停下来，等我们把这些问题想清楚。

<!-- block:p015 type:paragraph -->
Which is another reason why this moment is the hardest part of the transition. We’re crossing an event horizon. There are now projects that are entirely made with agents and are impenetrable to people who do not use those tools. In some cases the developers that created those projects don’t even know how to contribute to their own code bases without the help of agents, as script runners, makefiles and build setups are no longer maintained or might not even exist.
> 这也是为什么此刻是这场转变中最艰难的一段。我们正在越过事件视界（event horizon）。现在已经有完全由智能体制作的项目，对不使用这些工具的人来说无法进入。有些情况下，创建这些项目的开发者，如果没有智能体帮忙，甚至不知道如何为自己的代码库做贡献，因为脚本运行器、makefile 和构建配置已经不再维护，甚至可能根本不存在。

<!-- block:p016 type:paragraph -->
Many of the people I worked with, learned from and spent time with have made the opposite choice. To many of my former colleagues I have lost the plot, and some of what I’m writing will look silly to them. I’m writing it anyway, because this technology is about to have a painful impact on the communities I call my home. It does not matter if it’s Python, Rust or JavaScript, all of them will be affected.
> 许多曾与我共事、我曾向其学习、也曾一起相处的人，做出了相反的选择。在许多从前的同事看来，我已经迷失了方向，我正在写的一些东西在他们眼里会显得可笑。我还是要写，因为这项技术即将给我视为家园的那些社群带来痛苦的冲击。无论是 Python、Rust 还是 JavaScript，它们都会受到影响。

<!-- block:p017 type:paragraph -->
Take Rust. People, including myself, have complained about the performance of rustc since the very beginning. I know for a fact that today most of that could be fixed in very little time with agents alone. I know it, because people do it. But the Rust project cannot and does not want to be run the way Blood is run. It is built on extensive code review, consensus building through the RFC process and the people working on the language feel a level of responsibility for the code they maintain that would be hard to do with agents at speed. Neither the project nor its community is ready to make that switch. It’s understandable, but it also puts the project into a tricky situation and it won’t be able to avoid dealing with what’s happening to it forever.
> 以 Rust 为例。包括我自己在内，人们从一开始就抱怨 rustc 的性能。我确切知道，今天其中大部分问题，单靠智能体就能在很短时间内修好。我知道这一点，因为已经有人在这么做。但 Rust 项目不能、也不想按 Blood 的方式来运作。它建立在大量代码审查、通过 RFC 流程形成共识之上，而参与这门语言的人对自己维护的代码怀有一种责任感，很难在借助智能体高速推进的同时保持这种责任感。这个项目和它的社区都还没有准备好做这种切换。这可以理解，但也让项目陷入棘手处境，而且它不可能永远回避正在发生在它身上的变化。

<!-- block:h018 type:heading -->
### No Going Back
> 没有回头路

<!-- block:p019 type:paragraph -->
Today you can take a pre-existing project and have an agent clone it. And you won’t just end up with a copy, but with a better version of it. It can be made faster, it can be made to be exactly what you want and it can be made in a way that sidesteps some of the legacy cruft that the original software project had to deal with.
> 今天，你可以拿一个已有的项目，让智能体把它克隆出来。而且你得到的不只是一份副本，而是一个更好的版本。它可以变得更快，可以正好做成你想要的样子，也可以绕开原软件项目不得不面对的一些历史包袱（legacy cruft）。

<!-- block:p020 type:paragraph -->
What is going to unfold is both exciting and deeply disturbing because it will question our very existence not just as programmers, but also as humans. Just in the last three months, while doing other work for Earendil, I built a new implementation of both Python and JavaScript. I designed several programming languages. I replaced the firmware of my router with a custom one. I made a handful of 3D games with my kids and a platform independent implementation of AirPlay for Jackbox-style games, and a whole collection of games for it. I got Linux running on an old iPhone and wrote my own operating system. I made an agent deployed to a hacked up CarPlay adapter I bought from China. I am now seriously playing with agentic programming languages over Rust, I am routinely using “vibecoded” replacement software for other things I used to pay a lot of money for including Photoshop and Premiere.
> 即将展开的局面既令人兴奋，又令人深深不安，因为它会质疑我们的存在本身，不只是作为程序员，也是作为人。就在过去三个月，我一边为 Earendil 做其他工作，一边重新实现了 Python 和 JavaScript。我设计了几种编程语言。我把路由器的固件换成了自己定制的版本。我和孩子们做了几个 3D 游戏，还为 Jackbox 风格的游戏做了一个跨平台的 AirPlay 实现，以及一整套配套游戏。我让 Linux 在一部旧 iPhone 上跑了起来，并写了自己的操作系统。我做了一个智能体，部署到从中国买来的一个改装 CarPlay 适配器上。我现在正认真尝试智能体编程语言，而不再只围绕 Rust；我也经常使用“氛围编程”（vibecoded）出来的替代软件，去做那些我过去要花很多钱的事，包括 Photoshop 和 Premiere。

<!-- block:p021 type:paragraph -->
And yet, if you ask me what I have accomplished this year that has really moved the needle, it’s the time I put into Pi and Roam. Not because I’m not proud of the other things I created, but because there is not much of an audience for them. We can now all create software that is better than anything else we have built before, in record time, but since everyone can do it, it hardly impresses. Most of what I made I did not even put on GitHub anymore.
> 然而，如果你问我今年做成了什么真正推动局面的事，那是我投入 Pi 和 Roam 的时间。不是因为我不为其他作品自豪，而是因为它们并没有多少受众。我们现在都能以创纪录的速度，做出比以往任何作品都更好的软件；但既然人人都能做到，它就很难再让人惊叹。我做的大部分东西，甚至已经不再放到 GitHub 上。

<!-- block:p022 type:paragraph -->
I’m in countless chats where friends and colleagues send me their latest vibecoded things. Individually they are remarkable, but I rarely care about them. That’s where we are.
> 我在无数个聊天里，看着朋友和同事发来他们最新用氛围编程做出来的东西。单独看，它们都很了不起，但我很少真正在意。我们就是处在这样的位置。

<!-- block:p023 type:paragraph -->
When it takes you a weekend to build an impressive 3D game, then there is very little impressive about it. Knowing that someone might have produced the same thing in two years of work by hand also loses its weight, because it looks just the same as some vibecoded project. When Tiny Glade came out I was blown away by it. I have since seen so many clones, many of which look way better, scroll past my feed. It’s impossible to judge these things by the human creative energy that went into them, because you cannot tell any more.
> 如果一个周末就能做出一款令人印象深刻的 3D 游戏，那它就没什么可令人印象深刻的了。即便知道有人可能花了两年手工做出同样的东西，这一点也失去了分量，因为它看起来和某个氛围编程项目一模一样。Tiny Glade 刚出来时，我被它震撼了。此后我在信息流里刷到过许多克隆，其中不少看起来好得多。已经不可能再用投入其中的人类创造能量来评判这些东西，因为你再也分辨不出来。

<!-- block:p024 type:paragraph -->
Once you accept that conundrum, the questions change. What happens to human collaboration, what happens to quality: those questions don’t go away, but the people who have gone all in are working out their own answers from their own experience. And because they are no longer debating whether, they are exploring genuinely new terrain. And they are having fun!
> 一旦接受这个难题，问题就变了。人类协作会怎样，质量会怎样：这些问题并没有消失，但那些已经全力投入的人，正在根据自己的经验摸索自己的答案。而且因为他们不再争论要不要这样做，他们正在探索真正的新领域。并且他们乐在其中！

<!-- block:h025 type:heading -->
### The Music Has Stopped
> 音乐已经停了

<!-- block:p026 type:paragraph -->
In a way I like thinking about the scene in Margin Call in which Jeremy Irons says “So, now that we know the music has stopped, what can we do about it?” There is a lot of power in recognizing the reality of a situation and working with it. Mourning how we used to do things is natural, but it will not change where we are going.
> 某种程度上，我喜欢回想《商海通牒》（Margin Call）里的一幕，杰里米·艾恩斯说：“那么，既然我们知道音乐已经停了，我们能做些什么？”承认现实并据此行动，有很大的力量。哀悼我们过去做事的方式是自然的，但这改变不了我们正在前往的方向。

<!-- block:p027 type:paragraph -->
We’re living in times of dramatic and quick change and it has major consequences everywhere. This affects us all and instead of trying to resist it, we need to find ways to be an agent of change and steer it in the right direction. There is a version of the future where Open Source will die a sorry death, destroyed by this newfound abundance of generated code. A future in which mortal wounds were inflicted on communities by avalanches of low quality code.
> 我们生活在剧烈而迅速变化的时代，这种变化到处都有重大后果。它影响我们所有人。与其试图抗拒，我们需要找到办法，成为变革的推动者，并把它引向正确的方向。存在这样一种未来：开源（Open Source）会凄惨地死去，被这种新出现的生成代码的丰裕所摧毁。在那个未来里，低质量代码的雪崩会给社区造成致命伤害。

<!-- block:p028 type:paragraph -->
But there is also a path to even better creations. Far more ambitious projects than we ever attempted because we were just not able to. If we push the right way we end up using better operating systems. Open Source drivers for even the most obscure hardware. More secure and more user friendly software. It’s a future we can have! But it’s one that will again require human collaboration and people being open to the idea of doing things together and not alone. Software might no longer be just for the western world with most of it untranslated and made accessible to others. Software might finally also be enjoyable for people working in niche professions.
> 但也有一条通往更好作品的路。那些我们从未尝试、只因为当时做不到的、远更有野心的项目。如果我们朝正确的方向推动，最终会用上更好的操作系统，会有面向哪怕最冷门硬件的开源驱动，会有更安全、更易用的软件。这是我们可以拥有的未来！但它仍然需要人类协作，需要人们愿意一起做事，而不是单打独斗。软件也许不再只属于西方世界，其中大部分不再无人翻译、不再难以被其他人使用。软件也许终于也能让从事小众职业的人用得愉快。

<!-- block:p029 type:paragraph -->
Now this does not move us past the moral problems, and it does not move us past the fundamental challenges of access. This technology is sadly heavily skewed towards rich westerners who can dish out 200 USD a month to get access to this token millionaire game. But those of us who have the means should be working hard towards building out a future that truly democratizes that through a combination of Open Weight models, pushing down the token prices quickly and by ensuring that laws and regulations are put in place to protect the commons and not to destroy them.
> 当然，这并没有让我们越过道德问题，也没有让我们越过获取机会上的根本挑战。遗憾的是，这项技术严重偏向那些每月能拿出 200 美元、参与这场 token 百万富翁游戏的富裕西方人。但我们当中有条件的人，应当努力建设一个真正让它普及的未来：结合开放权重（Open Weight）模型，尽快压低 token 价格，并确保法律法规是为了保护公共资源（commons），而不是摧毁它们。

<!-- block:p030 type:paragraph -->
The fight of the Open Source and Free Software communities for freely available software under liberal licenses was an important one. And we won it. Now our view has to shift to a dramatically different environment where large language models are trained on information in the open, but the doors are being closed behind the companies that came first.
> 开源和自由软件社区为在宽松许可证下提供可自由获取的软件而进行的斗争，是一场重要的斗争。而且我们赢了。现在，我们的视角必须转向一个截然不同的环境：大语言模型（large language models）是在公开信息上训练出来的，但先行的公司正在身后把门关上。

<!-- block:p031 type:paragraph -->
Many of our communities see this change as a threat to their existence, and they are not wrong about the risks. But much of what is happening is also aligned with the values we fought for in the first place.
> 我们的许多社区把这种变化视为对其存续的威胁，他们对风险的判断并没有错。但正在发生的许多事情，也与我们当初为之奋斗的价值相一致。

<!-- block:p032 type:paragraph -->
And precisely because there are moral challenges and because we might see a complete reconfiguration of labor I wish many of the people who are currently opting out of that conversation were part of it.
> 正因为存在道德挑战，也因为我们可能会看到劳动的彻底重构，我希望许多目前选择退出这场对话的人能够参与进来。

<!-- block:h033 type:heading -->
### Machines of Power
> 权力的机器

<!-- block:p034 type:paragraph -->
The people training these models believe they are going to be so powerful that you and I cannot be trusted with them. That they need to be guarded and protected and that, in the hands of the wrong people, they are weapons to be compared with nukes. I do not see what they see, but if that is the way they think of that technology, then I don’t believe for a second that the right approach is to have private corporations, domiciled in two countries, be the ones that make those decisions of right and wrong.
> 训练这些模型的人相信，它们将会强大到不能托付给你我。他们认为这些模型需要被看守和保护，一旦落入坏人之手，就是堪比核武器的武器。我看不到他们所看到的东西；但如果他们就是这样看待这项技术的，那么我一刻也不相信，正确的做法是让注册在两个国家的私营公司，来做这些关于对错的决定。

<!-- block:p035 type:paragraph -->
That push has to come from society and for society to be able to decide well, it requires open minded people who are technical who can help be the mediators in that conversation that is not taking place. So I’m asking my friends who reject my position to spend the holidays considering whether this technology deserves genuine engagement. One that takes the venture money, the politics and the moral quandaries seriously, without letting them be the end of the conversation, and that looks for a path forward.
> 这种推动必须来自社会；而要让社会能够做出好的决定，就需要思想开放、懂技术的人，在那场尚未发生的对话中充当调解者。所以，我请那些不认同我立场的朋友，利用假期想一想，这项技术是否值得真正的投入。这种投入要认真对待风险资本、政治和道德困境，但不让它们成为对话的终点，并且去寻找一条向前的路。

<!-- block:h036 type:heading -->
### The Next Generation
> 下一代

<!-- block:p037 type:paragraph -->
And if for no other reason than that our next generation is growing up with the normality of this technology. My kids are growing up with a search engine that programs for them. A chat bot that creates them learning material for school. Surrounded by incredibly capable machines that are given to them. That just show up in their lives. We have already badly messed this up with social media and just having them walk into this without the adults in the room having found a reasonable relationship would be very wrong.
> 即便没有别的理由，也因为我们的下一代正在把这项技术当作常态来长大。我的孩子们成长在一个会替他们编程的搜索引擎旁边，一个会为他们生成学校学习材料的聊天机器人旁边。他们被给予的、能力极强的机器包围着，这些机器就这样出现在他们的生活里。社交媒体这件事我们已经搞砸得很厉害；如果让他们走进这一切，而房间里的成年人还没有找到一种合理的相处方式，那就大错特错了。

<!-- block:p038 type:paragraph -->
Too many times have I heard some of my colleagues either jokingly or seriously express that they will become farmers or just live in a cottage. Closing a door to the life they once had, because they are not sure how to exist in this changing world. If they don’t know how to deal with it, with all the experiences that they accumulated, how should our children?
> 我太多次听到一些同事或开玩笑或认真地说，他们要去当农民，或者干脆住进小木屋。他们关上通往从前生活的门，因为不确定该如何在这个变化的世界里存在。如果他们积累了这么多经验，尚且不知道如何应对，我们的孩子又该怎么办？

<!-- block:p039 type:paragraph -->
In a way I am an optimist. I just know that the next generation will find their way, because humans always do. But whether they find it in a world we helped shape is still up to us. I would much rather our Open Source communities be part of shaping that future than wither into irrelevance. And the folks with decades of experience in those communities, the ones that are longing for the old ways back, are exactly the voices that are missing the most for what comes next.
> 某种意义上，我是乐观的。我只是知道，下一代会找到自己的路，因为人类总是如此。但他们是否是在一个我们参与塑造的世界里找到这条路，仍然取决于我们。我更希望我们的开源社区参与塑造那个未来，而不是萎缩到无关紧要。而那些在这些社区里有数十年经验、怀念旧日方式的人，恰恰是接下来最缺失的声音。

## 核心术语与高价值英文表达

- **bottleneck**（瓶颈）：限制整体速度的环节。作者认为现在拖慢开发的是验证和系统效率，而不再是人写代码的速度。 — *"What holds us back now are our inefficient systems."*
- **leaving the loop**（离开回路）：人不再逐步介入每一次实现和检查，越来越多工作由智能体连续完成。 — *"we are increasingly leaving the loop"*
- **formal verification**（形式化验证）：用可机器检查的方式证明程序满足规定性质，以减少依赖人工阅读代码。 — *"We’re testing the waters of formal verification right in our runtimes"*
- **slop**（粗制滥造的废料）：对低质量生成内容的贬称。作者认为不能仅因生成速度快，就把 Blood 这类成果一概斥为 slop。 — *"it makes no sense to dismiss it as slop"*
- **event horizon**（事件视界）：越过之后难以回头的临界点。作者用它形容智能体生成的项目开始变得无法被不用这些工具的人理解。 — *"We’re crossing an event horizon."*
- **vibecoded**（氛围编程生成的）：主要靠向模型描述意图、由模型生成代码而做成的软件。 — *"I am routinely using “vibecoded” replacement software"*
- **Open Weight models**（开放权重模型）：公开模型权重、便于他人运行和改造的模型，作者把它视为降低使用门槛的途径之一。 — *"through a combination of Open Weight models"*
- **commons**（公共资源）：可由公众共同使用的知识与软件资源。作者希望法规保护它们，而不是摧毁它们。 — *"laws and regulations are put in place to protect the commons"*
