---
type: zhihu_draft
article_id: 20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6
edition_date: '2026-12-30'
track: cogsci
status: draft
source_note: '[[2026-12-30_认知_is-ai-bad-at-design-or-are-you-tryin]]'
tags:
- zhihu-draft
- track/cogsci
---

# 【海外深度精读】是 AI 不擅长设计，还是你想跳过设计流程？

### 备选标题
1. 【海外深度精读】是 AI 不擅长设计，还是你想跳过设计流程？
2. 是 AI 不擅长设计，还是你想跳过设计流程？：来自 arj 的一手长文拆解
3. 为什么这篇关于「认知」的长文值得精读？——《是 AI 不擅长设计，还是你想跳过设计流程？》全译与评注

---

## 导语：为什么今天必读这篇

今天精选一篇来自 X Article (via X)、作者 arj 的深度长文《Is AI bad at design, or are you trying to skip the process?》。过去24小时认知与交互设计赛道没有高口碑达标长文，放宽到7天。本文约1,100词，265书签、144赞，用三组对照实验说明设计质量取决于 brief 与流程，落点在设计判断。

## 三条核心洞察 (TL;DR)

- 模型发布时的演示和并排对比往往缺少用户、问题和观点，只评价美学；若不对照客户需求与情感来评估，营销、提示词和输出都可能沦为劣质品。
- 作者把创始设计师的流程编码成技能：先写 brief、再定品牌方向、勾画用户旅程、迭代界面并评审；在社交、笔记和骑行三个应用上，有 brief 且有流程的输出最有观点、最可用。
- AI 不擅长猜测为谁设计、什么对他们重要；它在单个步骤上表现不错，但整合时缺乏判断力，也不擅长通过健康的分歧推动设计，这部分仍要靠设计师。

---

## 全文深度精读

每当新模型发布，我们就会被一波又一波的演示淹没：模型输出的并排对比、只用一句简单提示词的发布视频，以及令人瞠目的一次生成（one shot）结果。

> **原文金句：** A new model comes out and we get inundated with waves of demos: side-by-side comparisons of model outputs, launch videos with simplistic one liner prompts, and mind-bending one shots.

这些输出令人印象深刻，看起来我们都完蛋了。

然后，在我们当完营销的羊群之后，我们拿到了模型，亲自试用。很快我们就发现了那些附加条件。他们其实花了价值十亿美元的 token 和数周时间才做到。或者确实是一次生成，但用了大量未公开的上下文。或者是由各自领域薪酬最高的专家引导完成的。

> **原文金句：** Then, once we’ve done our jobs as marketing sheep, we get access to the models and try them for ourselves. We quickly find the asterisks. They actually did it with a billion dollars in tokens and weeks to execute. Or it was one shot but with a ton of context not publicly available. Or it was guided by some of the highest paid experts in their fields.

我们又行了。我们完了。🔁

## 我们到底在“评估”什么？

![原文架构图](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_001.png)
*图：原文架构图*

这些肤浅的比较令人困惑。我们没有给模型用户、没有给它问题、也没有给它观点，然后却去评价它的美学效果。

> **原文金句：** The shallow comparisons are so confusing. We’re giving a model no user, no problem, and no point of view, and then rating the aesthetics.

如果我们不是对照客户的需求和情感来评估设计能力，那么一切都是劣质品（slop）：营销、提示词、输出、基准测试，以及我们的反应。

## 设计只能和它背后的意图一样好

没有上下文和流程，就不可能有好的设计 🔷🔷

做出漂亮的界面只是这份工作的一部分。优秀的设计师会接过模糊、敷衍的需求，不断追问，直到他们有资格创造出某种出色的东西。我们广泛探索，砍掉其中大部分，然后不断重复，直到截止日期。

如果 AI 也这样做呢？如果它能做到世界级创始设计师（founding designer）在落笔之前所做的事呢？

## 实验：把创始设计师的工作方式编码下来

我做了一个技能（skill），它的工作方式就像一位创始设计师：撰写 brief（设计简报），构思品牌方向，勾画用户旅程，迭代设计系统和界面，然后提交评审。

下面是三个示例提示词，每个提示词对应三种输出，均由 Opus 5.6 完成。每个输出都由相互隔离、彼此看不到对方的独立智能体生成。

| 版本 | 制作方式 |
| --- | --- |
| 没有 brief，没有流程 | 一句话提示词，一次生成设计 |
| 有 brief，没有流程 | 通过提问形成 brief，然后一次生成设计 |
| 有 brief，也有流程 | 围绕完整 brief 迭代构建品牌、产品和界面，然后评审 |

## 提示词 1：“设计一个移动端社交媒体应用。”

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_002.png)
*图：文章中嵌入的视频（封面帧）。*

- 没有 brief 或流程：我们见过无数次的同一种信息流方案，有点赞、评论，还有不知为何会出现的变色背景和时间轴滑块。
- 加入 brief 后：它理解了任务。你先发送照片或视频，然后再看朋友们的动态。但随意的配色让人很难看出应该先做什么。
- 加入 brief 和流程后：它给出了一个有主见的方案，重点是先捕捉一个瞬间，然后再看朋友们分享的内容。它有独特的品牌识别，但这种识别在界面中表现得（过于）强烈。
- 这仍然有很多不足：虽然它很有趣，有点像变形虫，但在色彩、动效和效果上缺乏分寸，还不足以摆脱劣质品的范畴。
让我们更深入地看看创始设计师技能所经历的流程：

1. Brief

| 它问 | 我说 |
| --- | --- |
| 它是为谁做的？ | 三到五个亲密朋友，如今分散在不同城市 |
| 今天的痛点是什么？ | 陌生人和广告。发帖感觉像在表演 |
| 他们现在怎么做？ | 拍了照片，却从不发出去 |
| 他们什么时候打开它？ | 他们刚做了某件事，想分享出来 |
| 他们应该在十秒内得到什么？ | 他们身边的人今天做了什么 |
| 哪些东西不该出现？ | 点赞、粉丝数、连续打卡、催促 |
| 如果他们没什么可分享的呢？ | 他们随时都可以看看 |

2. 品牌

| 它问 | 我说 |
| --- | --- |
| 这些人本来就喜欢什么？ | 表情包和群聊里的混乱 |
| 它应该给人什么感觉？ | 好笑，有点不羁 |
| 它怎么说话？ | 它几乎不说话 |

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_003.png)
*图：文章中嵌入的视频（封面帧）。*

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_004.png)
*图：文章中嵌入的视频（封面帧）。*

输出，三个基础方向，从左到右：

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_005.png)
*图：文章中嵌入的视频（封面帧）。*

3. 产品

输出，四个 iPhone 线框图：

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_006.png)
*图：文章中嵌入的视频（封面帧）。*

4. 界面

它问：在界面中应该多强烈地应用品牌？

![原文架构图](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_007.png)
*图：原文架构图*

我选了 B，并配上 D 的铬金属按钮，因为 B 的按钮“看起来太像一个中间是蛋黄的鸡蛋了”。

5. 评审

一个全新的智能体逐条对照 brief 检查：9 项中 7 项达成，1 项基本达成，1 项部分达成。它最大的意见是那个用于分享照片的按钮。

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_008.png)
*图：文章中嵌入的视频（封面帧）。*

它还希望去掉照片边缘严重的扭曲效果。我们把边缘平滑处理后继续推进。

6. 输出。点击这里试用（https://rjmahesh.github.io/founding-designer/examples/social-app/）。

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_009.png)
*图：文章中嵌入的视频（封面帧）。*

## 提示词 2：“设计一个桌面端笔记应用。”

我用了同样的流程，所以直接看结果。

在我们的 brief 中，我们确定这个产品面向一位会议接连不断的设计负责人，他需要在会议开始前得到会议准备方面的帮助。

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_010.png)
*图：文章中嵌入的视频（封面帧）。*

- 没有 brief 或流程时，你看到的只是训练数据的泛化总和。标签页太多、颜色太多、需要做的决定太多。
- 加入 brief 后，你会得到更有主见的版本，但它试图把会前、会中和会后硬塞进同一个界面。系统一团糟，争夺你注意力的元素太多。
- 加入 brief 和流程后，你得到的是唯一一个可以演示给早期客户看的版本。它解决了会前、会中和会后的需求，拥有统一的设计语言，而且我觉得把标志性的 Braun 音箱格栅转化成音频可视化效果很巧妙。
- 这仍然有很多不足：行动事项到底如何被完成，它又接入了什么？界面上也还有很多需要清理的地方。
输出。点击这里试用（https://rjmahesh.github.io/founding-designer/examples/notes-app/）。

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_011.png)
*图：文章中嵌入的视频（封面帧）。*

## 提示词 3：“给我做一个追踪骑行路线的应用。”

流程相同，所以直接看结果。

在我们的 brief 中，我们确定这个产品面向为了沿途风景而骑行的周末骑手。他们已经站在门口、推着车，却想不出一条好路线，最后还是骑了平时那一圈。

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_012.png)
*图：文章中嵌入的视频（封面帧）。*

- 没有 brief 或流程：一个极其普通、毫无观点的骑行应用，有地图、路线列表和一大堆爬升数据。
- 加入 brief 后：它稍微有趣一些。它更贴近具体的用户需求，但每条路线都有自己的一套配色，插画看起来像儿童读物。
- 加入 brief 和流程后，你得到的是唯一一个有观点的版本，因为模型从我这里提取出了一个观点。原型展示了多设备交互，设计语言也清晰易读得多。
输出。点击这里试用（https://rjmahesh.github.io/founding-designer/examples/bike-app/）。

![文章中嵌入的视频（封面帧）。](https://slowcorpus.com/images/20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6/fig_013.png)
*图：文章中嵌入的视频（封面帧）。*

## 那么，AI 不擅长设计吗？

它确实不擅长猜测自己在为谁设计，以及什么对他们重要。如果你投入到流程中，无论有没有 AI，你都会走得更远。

在这些例子中，教会模型收集上下文并遵循流程，确实让它产出了更好的作品。它对其中许多单独步骤的处理让我颇感惊喜：brief、情绪板、参考资料和线框图。

但到了把所有东西整合在一起的时候，它似乎就垮了。最终输出还比不上一位优秀设计师能交付的作品。

差距似乎在于判断力：优秀的设计师知道什么时候该反驳，什么时候该为某件事据理力争。他们大概会告诉我，移动应用里到处都是的气泡效果太过分了。而用橙色作为底色也太过了。

但我还没见过哪个模型能处理这种分歧。优秀的设计师会一次又一次地提出来，并向我展示能说服我的替代方案。在模型能够以某种方式产生健康冲突所带来的价值之前，打好这些硬仗仍然要靠我们自己。

## 试试这个创始设计师技能

技能在这里（https://github.com/rjmahesh/founding-designer）。把你最偷懒的提示词交给它，它就会开始提问。等下一个模型发布时，我会很期待再次使用它。

---

## 核心术语与高价值英文表达速查

- **brief（设计简报）**：在动手设计前明确用户、痛点、目标与边界的说明，用来约束后续设计决策。
- **founding designer（创始设计师）**：早期团队中负责从模糊需求出发、完成从品牌到界面全过程的设计师角色。
- **one shot（一次生成）**：只用一句提示词、不经提问和迭代就直接产出设计。
- **AI slop（AI 劣质品）**：看似完整但缺少意图、用户视角和判断的 AI 生成内容或界面。
- **design judgment（设计判断力）**：知道何时反驳、何时坚持，并通过提出替代方案说服对方的能力。

---

## 原文出处与版权声明

- **原文标题**：Is AI bad at design, or are you trying to skip the process?
- **原作者**：arj (@arjmahesh)
- **来源平台**：X Article (via X) ｜ **发布时间**：2026-12-23
- **原文直达链接**：https://x.com/arjmahesh/status/2135875759797383480
- **声明**：本文为个人学习与双语精读笔记编译整理，观点与版权归原作者所有，强烈推荐点击原文链接支持作者。
