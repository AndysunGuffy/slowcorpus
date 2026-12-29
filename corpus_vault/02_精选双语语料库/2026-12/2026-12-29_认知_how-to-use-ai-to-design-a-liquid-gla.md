---
type: bilingual_article
article_id: 20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1
edition_date: '2026-12-29'
track: cogsci
title: 如何用 AI 设计出不像 AI 劣质品的液态玻璃 UI
title_orig: How to Use AI to Design a Liquid Glass UI That Doesn’t Look Like AI Slop
source_platform: X Article (via X)
author: Douasa
author_handle: '@double_asa'
original_url: https://x.com/double_asa/status/2137569493551296690
canonical_url: https://x.com/double_asa/status/2137569493551296690
published_at: '2026-12-28'
source_lang: en
word_count: 3104
reading_minutes: 14
tags:
- bilingual-corpus
- track/cogsci
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 如何用 AI 设计出不像 AI 劣质品的液态玻璃 UI
#### How to Use AI to Design a Liquid Glass UI That Doesn’t Look Like AI Slop

> [!info] 语料元数据
> - **赛道领域**：认知科学 · 教育科技 · 硬件交互
> - **来源平台**：X Article (via X) ｜ **作者**：Douasa (@double_asa)
> - **发布时间**：2026-12-28 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~3104 词（约 14 分钟）
> - **原文链接**：[阅读原文](https://x.com/double_asa/status/2137569493551296690)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-29_认知_how-to-use-ai-to-design-a-liquid-gla_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1-a4.pdf]]

## 今日入选理由

过去24小时内书签最高的交互设计长文之一：约 3,000 词，用桌面玻璃、水滴和冰块等日常意象讲清液态玻璃界面的布局、层级、圆角与动效，562 书签、239 赞，不是教程盘点。

## 核心洞察 (TL;DR)

- 液态玻璃是一种拟物化：玻璃对应透镜效应带来的厚度与通透，液态对应交互时像水滴一样的形变；单个组件好看，不等于整体协调。
- 有深度感的界面先要变平：内容放在同一平面，靠网格、对齐、字号和间距分组；独立移动或可点击的元素才需要自己的一块玻璃，浮层上的文字和图标要考虑视觉重量与着色以保证易读。
- 圆角宜接近超椭圆和同心圆角；动效借鉴水滴的按压反馈、拖动拉伸、流动性与表面张力，让界面过渡时仍像同一块玻璃。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
There are plenty of good open-source Liquid Glass libraries out there. A single prompt is usually enough to get AI to pull one into your project. So why does each component look pretty convincing on its own, while the whole thing still looks like AI Slop?
> 市面上有不少优秀的开源液态玻璃（Liquid Glass）库。通常只要一条提示词，就足以让 AI 把其中一个引入你的项目。那么，为什么每个组件单独看都相当有说服力，整体却仍然像 AI 劣质品（AI Slop）？

<!-- block:p002 type:paragraph -->
I’ve seen plenty of tutorials on making a Liquid Glass button. I’ve seen far fewer on how to put those buttons, cards and panels together on a screen.
> 我见过很多制作液态玻璃按钮的教程，却很少见到讲解如何把这些按钮、卡片和面板组合到一个屏幕上的内容。

<!-- block:p003 type:paragraph -->
I’ve designed quite a few Liquid Glass interfaces since last year. Most of what I’ve learned along the way went into QuotaView, the Mac app I’m working on. I’ll use a few everyday examples to walk you through it. I’ve also included my Liquid Glass Design Spec at the end, so you can give it to AI along with a description of the UI you have in mind.
> 从去年起，我设计了不少液态玻璃界面。一路上学到的大部分东西，都融入了我正在开发的 Mac 应用 QuotaView。我会用几个日常例子带你走一遍。文末还附上了我整理的液态玻璃设计规范（Liquid Glass Design Spec），你可以把它和你心中 UI 的描述一起交给 AI。

<!-- block:i004 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_001.png]]

<!-- block:p005 type:paragraph -->
The same grid appears to bend in different ways through glass controls of different shapes.  Apple · WWDC25
> 同一网格透过不同形状的玻璃控件时，看起来会以不同方式弯曲。  Apple · WWDC25

<!-- block:h006 type:heading -->
### 01 Where I start with Liquid Glass
> 01 我从哪里开始理解液态玻璃

<!-- block:p007 type:paragraph -->
When I’m working on a Liquid Glass UI, I keep coming back to one idea. Look at how things work in the real world.
> 做液态玻璃 UI 时，我总会回到一个想法：看看现实世界中的事物是如何运作的。

<!-- block:p008 type:paragraph -->
I think of Liquid Glass as a form of skeuomorphism. Early versions of iOS mimicked leather, wood grain, paper, even a whole bookshelf. So what exactly does Liquid Glass mimic?
> 我把液态玻璃看作拟物化（skeuomorphism）的一种形式。早期版本的 iOS 模仿皮革、木纹、纸张，甚至整个书架。那么，液态玻璃到底在模仿什么？

<!-- block:p009 type:paragraph -->
Put a drop of water on a sheet of glass with a newspaper underneath. Look through the drop and the letters appear a little larger. Near the edge, the strokes bend and shift. You can see the same effect, known as lensing, in this image from Apple’s demo.
> 在一张下面垫着报纸的玻璃板上放一滴水。透过水滴看，字母显得稍大一些。靠近边缘处，笔画会弯曲、移位。在这张来自 Apple 演示的图片中，你可以看到同样的效果，即透镜效应（lensing）。

<!-- block:i010 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_002.png]]

<!-- block:p011 type:paragraph -->
Follow the edge of the yellow petal upward and notice where it appears as it passes behind the toolbar.  Apple · WWDC25
> 沿着黄色花瓣的边缘向上看，注意它经过工具栏后方时出现的位置。  Apple · WWDC25

<!-- block:p012 type:paragraph -->
You can still see the yellow flower clearly through the toolbar. The slight shift in the outline of the petal at the edge, along with that fine highlight, gives the glass a sense of thickness without losing its clarity.
> 透过工具栏，你仍然能清楚地看到那朵黄花。花瓣轮廓在边缘处的轻微偏移，加上那道细细的高光，让玻璃有了厚度感，却不失通透。

<!-- block:p013 type:paragraph -->
What about the “liquid” part? Lift one end of the glass a little. As the drop starts to slide, it stretches out. When it comes to rest, it rounds up again. Watch the letters through the drop and you’ll see them distort as the drop changes shape.
> 那“液态”的部分呢？把玻璃的一端稍微抬起。水滴开始滑动时，会拉伸开来。停下来时，又会重新变圆。观察透过水滴看到的字母，你会发现它们随着水滴形状的变化而扭曲。

<!-- block:p014 type:paragraph -->
Now imagine that drop is the thumb of a slider. How would its shape change as you press, drag, and let go? What would happen to the part of the track you can see through it? When I design motion for Liquid Glass, I think about those two things together.
> 现在想象这滴水是滑块的滑钮。当你按下、拖动、松开时，它的形状会如何变化？透过它看到的那部分轨道又会发生什么？我设计液态玻璃的动效时，会把这两件事放在一起考虑。

<!-- block:p015 type:paragraph -->
Notice something else about that toolbar? Apple used just one piece of glass for all three buttons. Once you add text, numbers and charts, what needs a piece of glass of its own, and what can you lay out on a single plane like the contents of a newspaper?
> 你注意到那个工具栏的另一点了吗？Apple 为三个按钮只用了一块玻璃。一旦加入文字、数字和图表，什么需要单独一块玻璃，什么又可以像报纸上的内容一样排布在同一个平面上？

<!-- block:h016 type:heading -->
### 02 A few basic principles
> 02 几条基本原则

<!-- block:h017 type:heading -->
#### 1. Flattening the layout
> 1. 让布局变平

<!-- block:p018 type:paragraph -->
The funny thing about designing an interface with a real sense of depth is that the first thing we do is make it flatter.
> 设计一个真正有深度感的界面，有趣之处在于，我们做的第一件事是让它变得更平。

<!-- block:p019 type:paragraph -->
In China in the 1990s, it was common to cover a wooden desk with a thick sheet of glass. People tucked family photos, newspapers, school timetables and scraps of paper with phone numbers under it. The glass held them all flat on the same plane. The pen, enamel mug and coin sitting on top formed another layer.
> 20 世纪 90 年代的中国，人们常在木桌上盖一块厚玻璃。人们把家庭照片、报纸、课程表和写着电话号码的纸片塞在玻璃下面。玻璃把它们都压平在同一个平面上。放在玻璃上面的钢笔、搪瓷杯和硬币则构成了另一层。

<!-- block:i020 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_003.png]]

<!-- block:p021 type:paragraph -->
I take much the same approach to Liquid Glass. I keep content that belongs together on one plane. Text, numbers, charts and images can all sit on the page as they would in print, with navigation and controls floating just above them.
> 我对液态玻璃采取大致相同的做法。我把属于同一组的内容放在同一个平面上。文字、数字、图表和图像都可以像印刷品那样放在页面上，而导航和控件则浮在它们上方一点的位置。

<!-- block:i022 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_004.png]]

<!-- block:p023 type:paragraph -->
Viewed from the side, the sidebar and toolbar look like two pieces of glass resting on paper.  Apple · WWDC25
> 从侧面看，侧边栏和工具栏就像放在纸上的两块玻璃。  Apple · WWDC25

<!-- block:p024 type:paragraph -->
Take the usage screen for an individual agent in QuotaView. I started with a fairly typical bento layout. Remaining quota, token usage, estimated cost, account details and the activity heatmap each had its own card. The groups were easy to tell apart and everything lined up nicely. Then I put the whole page inside a Liquid Glass panel and realized I’d put a bunch of little pieces of glass inside a bigger piece of glass.
> 以 QuotaView 中单个智能体（agent）的用量界面为例。一开始，我用的是相当典型的便当盒式布局（bento layout）。剩余额度、token 用量、预估费用、账户详情和活动热力图，各自有一张卡片。各组很容易区分，所有东西也排列得很整齐。后来我把整个页面放进一个液态玻璃面板，才意识到自己是在一块更大的玻璃里放了一堆小玻璃片。

<!-- block:p025 type:paragraph -->
I removed most of the card backgrounds and borders, along with the text shadows and a few dividers. Once the figures and charts shared a single surface, the whole screen looked a lot cleaner.
> 我去掉了大部分卡片背景和边框，以及文字阴影和几条分隔线。当数字和图表共享同一个表面后，整个屏幕看起来干净了许多。

<!-- block:i026 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_005.png]]

<!-- block:p027 type:paragraph -->
The usage screen before and after the redesign.  QuotaView
> 重新设计前后的用量界面。  QuotaView

<!-- block:h028 type:heading -->
#### 2. Layout
> 2. 布局

<!-- block:p029 type:paragraph -->
Now that we’ve taken away the cards and flattened everything out, how do we make it clear at a glance what belongs together and what matters most on the screen?
> 既然我们已经去掉卡片、把一切压平，怎样才能让人一眼看出哪些内容属于一组，以及屏幕上什么最重要？

<!-- block:p030 type:paragraph -->
Even if you can’t read Chinese, you can probably pick out the lead story in the newspaper under the glass and tell which columns go with it.
> 即使你看不懂中文，大概也能找出玻璃下报纸的头条，并分辨哪些栏目与它相关。

<!-- block:p031 type:paragraph -->
This is where I like to borrow from print design, particularly the use of grids in Swiss Style posters. (https://posterhouse.org/exhibition/the-swiss-grid/)
> 在这里，我喜欢借鉴平面印刷设计，尤其是瑞士风格海报中网格的用法。(https://posterhouse.org/exhibition/the-swiss-grid/)

<!-- block:p032 type:paragraph -->
Take a simple three-column grid. The text flows from column to column, a photo might span two columns and a headline might stretch across all three. Trace the edges of the columns up the page and you’ll see how the photos and headlines line up with them.
> 以一个简单的三栏网格为例。文字从一栏流到下一栏，一张照片可能横跨两栏，一个标题可能横贯三栏。沿着各栏的边缘向上追溯，你会看到照片和标题是如何与它们对齐的。

<!-- block:p033 type:paragraph -->
Ever noticed how much space there is above and below a subheading? A subheading usually sits a little closer to the paragraph below it than to the one above. The spacing alone tells you which paragraph it belongs with. (https://www.w3.org/WAI/tips/designing/#use-headings-and-spacing-to-group-related-content)
> 你有没有注意过小标题上下留有多少空间？小标题通常离下面的段落比离上面的段落稍近一些。仅凭间距，就能知道它属于哪个段落。(https://www.w3.org/WAI/tips/designing/#use-headings-and-spacing-to-group-related-content)

<!-- block:i034 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_006.png]]

<!-- block:p035 type:paragraph -->
The same three-column grid in QuotaView. The progress bar spans all three columns, and each figure below gets one column. The dashed lines mark the shared left edge and the baseline of the numbers.
> QuotaView 中同样的三栏网格。进度条横跨三栏，下面的每个数字各占一栏。虚线标出了共同的左边缘和数字的基线。

<!-- block:p036 type:paragraph -->
Try hiding the card backgrounds, borders, shadows and dividers in your own UI. Can you still tell what’s most important and what goes together? If a few groups run together, try adjusting the alignment, type size, weight and spacing first. On a dense screen with little room to spare, a well-placed divider still works just fine.
> 试着在你自己的 UI 中隐藏卡片背景、边框、阴影和分隔线。你还能分辨什么最重要、什么属于一组吗？如果有几组内容混在一起，先试着调整对齐、字号、字重和间距。在空间所剩无几的密集屏幕上，一条位置得当的分隔线仍然完全可行。

<!-- block:h037 type:heading -->
#### 3. Layers
> 3. 层级

<!-- block:p038 type:paragraph -->
So the text, images and charts are all under the glass. Where does that leave the buttons, sliders and floating panels you need to interact with?
> 那么，文字、图像和图表都在玻璃下面。那些你需要与之交互的按钮、滑块和浮动面板，又该放在哪里？

<!-- block:p039 type:paragraph -->
Suppose a newspaper clipping under the glass shows a video player with a big play button in the middle. You recognize it instantly, but it probably wouldn’t occur to you to press it. It’s part of the clipping, just like the words and photos around it.
> 假设玻璃下面的一张报纸剪报上有一个视频播放器，中间有一个大大的播放按钮。你一眼就能认出它，但大概不会想到去按它。它是剪报的一部分，就像周围的文字和照片一样。

<!-- block:p040 type:paragraph -->
Now put a coin on the glass. You know you can pick it up and slip it in your pocket. Put that same coin under the glass and the first thing you’ll do is lift the glass. It’s the same coin. Just moving it changes what you reach for.
> 现在把一枚硬币放在玻璃上。你知道可以把它拿起来放进口袋。把同一枚硬币放到玻璃下面，你首先会做的就是掀起玻璃。这是同一枚硬币，只是移动了位置，就改变了你会伸手去拿什么。

<!-- block:p041 type:paragraph -->
Take another look at the before-and-after image. I kept the account and quota reset card on the right for a reason. Hover over it and the whole card lifts slightly, so you can tell you can click anywhere on it to open the quota reset screen.
> 再看看那张重新设计前后的对比图。我把账户与额度重置卡片留在右侧是有原因的。鼠标悬停在上面时，整张卡片会稍微抬起，这样你就知道可以点击卡片上的任何位置来打开额度重置界面。

<!-- block:p042 type:paragraph -->
In this recording, all the cards start out on the same plane. As I drag Antigravity over Codex, you can tell at a glance which card I’ve picked up and which one is still sitting on the desk.
> 在这段录屏中，所有卡片一开始都在同一个平面上。当我把 Antigravity 拖到 Codex 上方时，你一眼就能看出哪张卡片被我拿了起来，哪张仍然放在桌面上。

<!-- block:i043 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_007.png]]

<!-- block:p044 type:paragraph -->
Watch what happens to the green ring at the edge of the glass as the cards overlap.  QuotaView screen recording, dragged slowly for clarity
> 注意卡片重叠时，玻璃边缘的绿色圆环发生了什么变化。  QuotaView 屏幕录制，为便于看清而放慢了拖动速度

<!-- block:p045 type:paragraph -->
So when does an element need its own piece of glass?
> 那么，一个元素什么时候需要自己的一块玻璃？

<!-- block:p046 type:paragraph -->
Remember the three buttons in Apple’s demo? Each does something different, but together they form a single toolbar, so it makes sense for them to share one piece of glass. The reset card flips over when you click it, and you can drag any of the cards on the overview screen to change their order. Each card moves independently, so it makes sense to give each one its own piece of glass.
> 还记得 Apple 演示中的三个按钮吗？它们各自做不同的事，但合在一起构成一个工具栏，所以让它们共用一块玻璃是合理的。重置卡片在点击时会翻转，概览界面上的任何卡片都可以拖动以改变顺序。每张卡片都独立移动，所以给每张卡片各自一块玻璃是合理的。

<!-- block:h047 type:heading -->
#### 4. The visual weight of text and icons
> 4. 文字与图标的视觉重量

<!-- block:p048 type:paragraph -->
So far we’ve been talking about what goes on top of the glass and what goes underneath it. We’ve taken one thing for granted, though. There’s a solid wooden desk under the glass. What if we took the desk away?
> 到目前为止，我们讨论的是什么放在玻璃上面、什么放在玻璃下面。不过，有一件事我们一直视为理所当然：玻璃下面有一张实心木桌。如果把桌子拿走呢？

<!-- block:p049 type:paragraph -->
I ran into this when I was designing QuotaView. The information in the floating panel moves with the glass. I have no way of knowing whether your wallpaper, a web page or a screen full of code will be behind it.
> 我在设计 QuotaView 时遇到了这个问题。浮动面板中的信息会随玻璃一起移动。我无法知道它背后是你的壁纸、一个网页，还是满屏代码。

<!-- block:p050 type:paragraph -->
Remember the phone number on that scrap of paper? You could read it just fine with the newspaper underneath. Copy it onto a sheet of clear film and put it back in the same spot, and the digits get lost in the newsprint.
> 还记得那张纸片上的电话号码吗？下面垫着报纸时，你可以看得很清楚。把它抄到一张透明胶片上，再放回原来的位置，数字就会淹没在报纸的印刷字里。

<!-- block:p051 type:paragraph -->
That’s when I’ll make the type a little larger and heavier. As for icons, try drawing three stars of the same size on the film. Outline the first with a fine pen, use a thicker pen for the second and fill in the third. Lay the film back on the newspaper.
> 这时，我会把字体做得稍大、稍粗一些。至于图标，试着在胶片上画三个同样大小的星形。第一个用细笔勾勒轮廓，第二个用粗一些的笔，第三个则填满。再把胶片放回报纸上。

<!-- block:i052 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_008.png]]

<!-- block:p053 type:paragraph -->
All three stars take up the same amount of space in the layout, yet each has a different visual weight. If the first is hard to make out and the third draws too much attention, the second might be just right. You don’t have to use filled icons. With outline icons, I usually try increasing the stroke width a little first.
> 三个星形在布局中占据相同的空间，但各自的视觉重量不同。如果第一个难以辨认，而第三个又太抢眼，那么第二个可能刚刚好。你不一定要用填充图标。对于描边图标，我通常会先试着把描边稍微加粗一点。

<!-- block:h054 type:heading -->
#### 5. Clarity and legibility
> 5. 通透与易读

<!-- block:p055 type:paragraph -->
Of course, you can make white type as bold as you like and you’ll still have a hard time reading it on white paper. Try dragging a floating window with white text halfway across the boundary between a dark terminal and a white web page. The left half of a line is perfectly clear, while the right half has all but disappeared. The clearer the glass, the more obvious the problem.
> 当然，白色字体无论加粗到什么程度，放在白纸上仍然很难阅读。试着把一个带白色文字的浮动窗口拖到深色终端和白色网页的交界处，让它一半在这边、一半在那边。一行字的左半边非常清晰，右半边却几乎消失了。玻璃越通透，这个问题就越明显。

<!-- block:i056 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_009.png]]

<!-- block:p057 type:paragraph -->
Apple added a Tinted option for Liquid Glass in iOS 26.1 and made it a slider in iOS 27. The farther I drag it to the right, the easier the text is to read. Past a certain point, though, I start to lose the very quality I like about the glass.
> Apple 在 iOS 26.1 中为液态玻璃加入了“着色”（Tinted）选项，并在 iOS 27 中把它做成了滑块。我把它越往右拖，文字就越容易阅读。但超过某个点之后，我开始失去玻璃身上我最喜欢的那种特质。

<!-- block:p058 type:paragraph -->
How do you keep the text legible without losing that clarity? That got me thinking about tinted windows and sunglasses.
> 怎样才能在保持文字易读的同时不失去那种通透感？这让我想到了有色车窗和太阳镜。

<!-- block:p059 type:paragraph -->
Take a pair of sunglasses with a white logo on one lens. Lay them on the newspaper, then move them onto the dark wood of the desk. You can still see the print and the wood grain through the lens, and the white logo stands out against both.
> 拿一副一边镜片上有白色标志的太阳镜。把它放在报纸上，再移到桌子的深色木面上。透过镜片，你仍然能看到印刷字和木纹，而白色标志在两种背景上都清晰突出。

<!-- block:p060 type:paragraph -->
I noticed something similar in Apple’s demo of the new Siri. A pebble-shaped piece of Liquid Glass floats at the top of the screen. At the top, pure black blends into the Dynamic Island. Farther down, the black fades to a light tint and the colors underneath show through. The white text has a dark backing whether the screen behind it is light or dark.
> 我在 Apple 对新版 Siri 的演示中注意到了类似的东西。一块鹅卵石形状的液态玻璃浮在屏幕顶部。在最上方，纯黑与灵动岛（Dynamic Island）融为一体。再往下，黑色逐渐淡成浅浅的色调，下面的颜色透了出来。无论背后的屏幕是浅是深，白色文字都有深色衬底。

<!-- block:i061 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_010.png]]

<!-- block:p062 type:paragraph -->
Through the same dark tint, you can see the streets on the map on the left and the colors of the photo on the right.  Apple · WWDC26
> 透过同样的深色着色，你可以看到左边地图上的街道，以及右边照片的色彩。  Apple · WWDC26

<!-- block:p063 type:paragraph -->
If you use SwiftUI, put this button over a photo. Move the photo around underneath it and see where the play icon gets hard to read. Try it with both .clear and .regular.
> 如果你使用 SwiftUI，把这个按钮放在一张照片上。在它下面移动照片，看看播放图标在哪里变得难以辨认。分别用 .clear 和 .regular 试一试。

<!-- block:c064 type:code -->
```
Button(action: { /* Play */ }) {
    Image(systemName: "play.fill")
        .frame(width: 64, height: 64)
        .contentShape(Circle())
}
.buttonStyle(.plain)
.glassEffect(
    .clear.interactive(), in: Circle()
)
```
> Button(action: { /* Play */ }) {
    Image(systemName: "play.fill")
        .frame(width: 64, height: 64)
        .contentShape(Circle())
}
.buttonStyle(.plain)
.glassEffect(
    .clear.interactive(), in: Circle()
)

<!-- block:p065 type:paragraph -->
Here, .clear selects the clear material, .interactive() makes the glass respond to a press, and in: sets the shape. With the native Liquid Glass API, the system handles refraction. There’s no separate setting for the refractive index.
> 这里，.clear 选择透明材质，.interactive() 让玻璃对按压作出响应，in: 设置形状。使用原生液态玻璃 API 时，折射由系统处理，没有单独设置折射率的选项。

<!-- block:h066 type:heading -->
### 03 Rounded corners
> 03 圆角

<!-- block:p067 type:paragraph -->
I made the play button in that last example round. What if we wanted a square button? For Liquid Glass, I particularly like the way the corners of a superellipse curve.
> 在上一个例子中，我把播放按钮做成了圆形。如果我们想要一个方形按钮呢？对于液态玻璃，我特别喜欢超椭圆（superellipse）拐角的那种曲线。

<!-- block:p068 type:paragraph -->
Liquid Glass takes its cues from the natural world. So what looks like a piece of Liquid Glass in real life? An ice cube.
> 液态玻璃从自然界汲取灵感。那么，现实生活中什么东西看起来像一块液态玻璃？一块冰。

<!-- block:p069 type:paragraph -->
Take a clear ice cube out of the freezer and set it on the glass covering the newspaper on that writing desk. Let it melt a little, then look straight down. The ice cube is still square, but all four corners have already started to round off.
> 从冰箱里拿出一块透明的冰块，放在那张写字台上盖着报纸的玻璃上。让它融化一会儿，然后垂直向下看。冰块仍然是方形的，但四个角已经开始变圆。

<!-- block:p070 type:paragraph -->
On an ordinary rounded rectangle, you can point to the exact spots where the four straight edges meet the four circular arcs. Try tracing the outline of the ice cube and it’s hard to say where a corner begins. What looks like a straight edge has already started to curve, ever so slightly. The closer you get to the corner, the more it bends. It looks like a naturally occurring superellipse.
> 在普通的圆角矩形上，你可以指出四条直边与四段圆弧相接的确切位置。试着描摹冰块的轮廓，却很难说清一个角从哪里开始。看起来笔直的边，其实已经开始极其轻微地弯曲。越靠近角，弯曲得越厉害。它看起来就像一个天然形成的超椭圆。

<!-- block:i071 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_011.png]]

<!-- block:p072 type:paragraph -->
The first two shapes use the same corner radius. The one on the right was drawn using the superellipse equation. Notice where each top edge starts to pull away from the dotted line.  Drawn in SwiftUI
> 前两个形状使用相同的圆角半径。右边那个是用超椭圆方程绘制的。注意每条顶边从哪里开始偏离虚线。  用 SwiftUI 绘制

<!-- block:p073 type:paragraph -->
Slide the ice cube slowly along a line of print. You can almost trace its outline just by watching where the letters start to bend and in which direction.
> 让冰块沿着一行印刷字慢慢滑动。只要观察字母从哪里开始弯曲、朝哪个方向弯曲，你几乎就能描出它的轮廓。

<!-- block:p074 type:paragraph -->
Put a white play icon in the middle of the ice cube. Looks a lot like a Liquid Glass button, doesn’t it?
> 在冰块中间放一个白色播放图标。看起来很像一个液态玻璃按钮，不是吗？

<!-- block:p075 type:paragraph -->
For a shape like that ice cube, try changing the outline of the play button to RoundedRectangle(cornerRadius: 18, style: .continuous). That uses the system’s built-in continuous corners. To draw the superellipse on the far right of the comparison, you can use the function below to calculate points along its outline. Try changing the exponent n from 2 to 4 and see how the shape changes.
> 对于冰块那样的形状，试着把播放按钮的轮廓改成 RoundedRectangle(cornerRadius: 18, style: .continuous)。这会使用系统内置的连续圆角（continuous corners）。要绘制对比图最右侧的超椭圆，可以用下面的函数计算其轮廓上的点。试着把指数 n 从 2 改到 4，看看形状如何变化。

<!-- block:c076 type:code -->
```
// t is in radians. Returns a point on the unit superellipse.
func point(
    _ t: Double, n: Double = 4
) -> CGPoint {
    let x = cos(t), y = sin(t)
    let sum = pow(abs(x), n)
            + pow(abs(y), n)
    let r = pow(sum, -1 / n)
    return CGPoint(
        x: r * x, y: r * y
    )
}
```
> // t is in radians. Returns a point on the unit superellipse.
func point(
    _ t: Double, n: Double = 4
) -> CGPoint {
    let x = cos(t), y = sin(t)
    let sum = pow(abs(x), n)
            + pow(abs(y), n)
    let r = pow(sum, -1 / n)
    return CGPoint(
        x: r * x, y: r * y
    )
}

<!-- block:p077 type:paragraph -->
There’s something oddly satisfying about two things fitting together just right. I get a bit of that feeling with concentric corners.
> 两样东西严丝合缝地契合在一起，有一种奇妙的满足感。同心圆角（concentric corners）就给我一点这样的感觉。

<!-- block:p078 type:paragraph -->
In the photo of the desk, follow the narrow strip of wood around the front right corner of the glass. It stays about the same width all the way around. Now try giving a button tucked into the corner of a window the same corner radius as the window itself. The gap actually widens at the bend.
> 在那张桌子的照片中，沿着玻璃右前角周围那条窄窄的木边看。它绕过去的宽度始终大致相同。现在试着给一个嵌在窗口角落里的按钮设置与窗口本身相同的圆角半径。在转弯处，间隙实际上会变宽。

<!-- block:i079 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_012.png]]

<!-- block:p080 type:paragraph -->
Follow the gap between the button and the window as it rounds the bottom-right corner.  Apple · WWDC25
> 沿着按钮与窗口之间的间隙，看它如何绕过右下角。  Apple · WWDC25

<!-- block:h081 type:heading -->
### 04 Motion
> 04 动效

<!-- block:p082 type:paragraph -->
We’ve talked quite a bit about what gives the glass its look. Now for the “liquid” part. How do we make these elements move naturally?
> 我们已经谈了不少是什么赋予了玻璃这样的外观。现在来看“液态”的部分。怎样让这些元素自然地运动？

<!-- block:p083 type:paragraph -->
By now the ice cube on the desk has probably melted, leaving a small puddle on the glass and a few drops scattered around it.
> 这时，桌上的冰块大概已经融化，在玻璃上留下一小摊水，周围还散落着几滴水珠。

<!-- block:h084 type:heading -->
#### 1. Feedback
> 1. 反馈

<!-- block:p085 type:paragraph -->
Press gently on one of the drops. It spreads out around your fingertip before you even lift your finger. It’s easy to overlook this when designing a button. What we call a tap is actually two actions, pressing down and letting go.
> 轻轻按一下其中一滴水。在你抬起手指之前，它就已经在指尖周围摊开。设计按钮时，这一点很容易被忽略。我们所说的轻点，实际上是两个动作：按下和松开。

<!-- block:p086 type:paragraph -->
Watch the Share button in the clip below. The moment the finger touches it, the glass lights up and expands a little. Look closely and you’ll see the button stretch to the left or right with the finger, then spring back as the finger lifts.
> 观察下面片段中的“分享”按钮。手指一碰到它，玻璃就会亮起并稍微扩大。仔细看，你会发现按钮随着手指向左或向右拉伸，然后在手指抬起时弹回。

<!-- block:i087 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_013.png]]

<!-- block:p088 type:paragraph -->
Apple · WWDC25 · Meet Liquid Glass · 3:53 (https://developer.apple.com/videos/play/wwdc2025/219/?time=233)
> Apple · WWDC25 · Meet Liquid Glass · 3:53 (https://developer.apple.com/videos/play/wwdc2025/219/?time=233)

<!-- block:h089 type:heading -->
#### 2. How a slider stretches as you drag it
> 2. 拖动时滑块如何拉伸

<!-- block:p090 type:paragraph -->
What if you slide your finger to one side while it’s still pressed down? Watch the drop as you drag it. The front moves with your finger while the back clings to the glass for a moment, stretching the drop out.
> 如果手指仍然按着，同时向一侧滑动呢？观察拖动时的水滴。前端跟着你的手指移动，后端则有一瞬间黏在玻璃上，于是水滴被拉长了。

<!-- block:p091 type:paragraph -->
Try watching the clip below twice. Follow the end of the blue track the first time and the outline of the glass thumb the second time. Say you’re using this slider to adjust the volume. The moment your finger stops, the volume should stay put. The glass around it can carry a little momentum and take a moment to settle.
> 试着把下面的片段看两遍。第一遍跟随蓝色轨道的末端，第二遍跟随玻璃滑钮的轮廓。假设你用这个滑块调节音量。手指一停，音量就应该保持不变。而它周围的玻璃可以带着一点惯性，稍过片刻再稳定下来。

<!-- block:i092 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_014.png]]

<!-- block:p093 type:paragraph -->
Apple · WWDC25 · Meet Liquid Glass · 4:24 (https://developer.apple.com/videos/play/wwdc2025/219/?time=264)
> Apple · WWDC25 · Meet Liquid Glass · 4:24 (https://developer.apple.com/videos/play/wwdc2025/219/?time=264)

<!-- block:h094 type:heading -->
#### 3. Fluidity and surface tension
> 3. 流动性与表面张力

<!-- block:p095 type:paragraph -->
Move your fingers over to the little puddle. Spread the water out, then slowly draw it back together. The two shapes might look completely different, yet you’d recognize them as the same puddle.
> 把手指移到那小摊水上。把水摊开，再慢慢把它拢回来。两个形状可能看起来完全不同，但你仍会认出它们是同一摊水。

<!-- block:p096 type:paragraph -->
I borrow that fluidity when I design transitions between screens. Even when the two screens have different sizes, proportions and corner radii, I can imagine the glass turning to water for a moment, drawing in or spreading out as the content changes.
> 设计界面之间的过渡时，我会借用这种流动性。即使两个界面的尺寸、比例和圆角半径都不同，我也可以想象玻璃在一瞬间变成水，随着内容的变化而收缩或铺开。

<!-- block:i097 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_015.png]]

<!-- block:p098 type:paragraph -->
Switching between the usage and quota reset screens.  QuotaView screen recording
> 在用量界面和额度重置界面之间切换。  QuotaView 屏幕录制

<!-- block:p099 type:paragraph -->
Keep an eye on the reset card on the right. The size, layout and corner radii all change from one screen to the next. But your eye follows the same card as it flips over, so the glass around it still feels like the same piece.
> 留意右侧的重置卡片。从一个界面到下一个界面，尺寸、布局和圆角半径都发生了变化。但你的目光会跟随同一张卡片翻转，因此它周围的玻璃仍然感觉是同一块。

<!-- block:p100 type:paragraph -->
What happens when two pieces of glass come together or pull apart? For QuotaView’s island, I pictured the top edge of the screen as the puddle and the island as a drop beside it. As soon as the drop touches the puddle, the narrow bridge between them widens and the two merge. Pull the drop away and a thin thread of water stretches between them. When it breaks, both ends recoil. Surface tension is at work in both cases, drawing the water into a shape that exposes less of it to the air.
> 当两块玻璃合到一起或分开时，会发生什么？对于 QuotaView 的灵动岛式控件（island），我把屏幕顶边想象成那摊水，把这个控件想象成旁边的一滴水。水滴一碰到水摊，它们之间狭窄的连接处就会变宽，两者融为一体。把水滴拉开时，它们之间会拉出一条细细的水线。水线断开时，两端都会回缩。这两种情况下都是表面张力（surface tension）在起作用，把水拉成一个暴露在空气中的面积更小的形状。

<!-- block:i101 type:image -->
![[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1_fig_016.png]]

<!-- block:h102 type:heading -->
### 05 A final thought
> 05 最后一点想法

<!-- block:p103 type:paragraph -->
Back to the question I started with. If each component looks good on its own, why does the whole thing still look like AI Slop?
> 回到我一开始提出的问题。如果每个组件单独看都不错，为什么整体仍然像 AI 劣质品？

<!-- block:p104 type:paragraph -->
To put it simply, “glass” is how the material looks, and “liquid” is how it responds when you interact with it. Often the glass looks convincing on each individual component. It’s the way the pieces sit and move in relation to one another that feels off.
> 简单来说，“玻璃”是这种材质的外观，“液态”则是它在你与之交互时的响应方式。每个组件单独看，玻璃效果往往都很有说服力。问题出在各个部分彼此之间的摆放和运动方式上。

<!-- block:p105 type:paragraph -->
Think back to the writing desk. Slipping a report under the glass seems perfectly natural. Covering each group of numbers with its own little piece of glass and then laying a big sheet over the whole thing sounds odd even as I write it.
> 回想那张写字台。把一份报告塞到玻璃下面，显得十分自然。给每组数字各盖一块小玻璃，再在整体上面铺一大张玻璃，我写到这里都觉得奇怪。

<!-- block:p106 type:paragraph -->
Think back to the usage screen. Now you know what to ask the AI to change. Lay the figures out on a single plane, remove the extra card backgrounds and borders, and use spacing to group the numbers. Keep the reset card on the right. When I click it, have the glass panel draw in around the card as it flips over.
> 回想那个用量界面。现在你知道该让 AI 改什么了。把数字排布在同一个平面上，去掉多余的卡片背景和边框，用间距来分组这些数字。把重置卡片保留在右侧。当我点击它时，让玻璃面板在卡片翻转时向内收拢，包住这张卡片。

<!-- block:p107 type:paragraph -->
You’ll notice the result already looks a lot less like AI Slop, even though you never mentioned it once.
> 你会注意到，结果看起来已经不那么像 AI 劣质品了，尽管你一次都没有提到它。

<!-- block:p108 type:paragraph -->
I’ve included the Liquid Glass Design Spec I put together, with some of the settings I use for materials, corner radii, spacing and motion in native macOS apps. If you’d like to give it a try, start with a familiar scene from your own life. Describe what you have in mind and send it to the AI along with the spec. (https://github.com/Duoasa/Liquid-Glass-Design-Spec)
> 我附上了自己整理的液态玻璃设计规范，其中包含我在原生 macOS 应用中用于材质、圆角半径、间距和动效的一些设置。如果你想试一试，可以从你自己生活中熟悉的一个场景开始。描述你心中的样子，并把它和这份规范一起发给 AI。(https://github.com/Duoasa/Liquid-Glass-Design-Spec)

## 核心术语与高价值英文表达

- **Liquid Glass**（液态玻璃）：Apple 推出的界面材质，外观像有厚度的透明玻璃，交互时会像液体一样形变。 — *"I think of Liquid Glass as a form of skeuomorphism."*
- **AI Slop**（AI 劣质品）：由 AI 批量生成、单个元素看似合格但整体缺乏设计和一致性的界面或内容。 — *"the whole thing still looks like AI Slop"*
- **skeuomorphism**（拟物化）：让数字界面模仿现实物体的外观或物理特性，例如早期 iOS 模仿皮革和纸张。 — *"Liquid Glass as a form of skeuomorphism"*
- **lensing**（透镜效应）：透过水滴或玻璃看物体时，图像被放大、边缘处弯曲移位的光学效果。 — *"the same effect, known as lensing"*
- **superellipse**（超椭圆）：介于椭圆与矩形之间的曲线形状，拐角从直边逐渐过渡，作者认为它接近冰块融化后的自然圆角。 — *"the way the corners of a superellipse curve"*
- **concentric corners**（同心圆角）：嵌套元素的圆角共享同一圆心，使两者之间的间隙在转弯处保持均匀。 — *"I get a bit of that feeling with concentric corners."*
- **surface tension**（表面张力）：使液体趋向暴露更小表面积的力，作者借它解释两块玻璃合并与分离时的动效。 — *"Surface tension is at work in both cases"*
