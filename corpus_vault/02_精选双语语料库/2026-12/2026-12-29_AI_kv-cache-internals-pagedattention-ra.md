---
type: bilingual_article
article_id: 20261229-ai-kv-cache-internals-pagedattentio-d4e2c6
edition_date: '2026-12-29'
track: ai
title: KV 缓存内幕：PagedAttention、RadixAttention 与推测解码
title_orig: 'KV cache internals: PagedAttention, RadixAttention, speculative decoding'
source_platform: Blog (via X)
author: Xuewen Yang
author_handle: ''
original_url: https://x.com/adityachawla700/status/2137570682435416559
canonical_url: https://xuewyang.github.io/posts/kv
published_at: '2026-11-09'
source_lang: en
word_count: 5090
reading_minutes: 23
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# KV 缓存内幕：PagedAttention、RadixAttention 与推测解码
#### KV cache internals: PagedAttention, RadixAttention, speculative decoding

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：Blog (via X) ｜ **作者**：Xuewen Yang
> - **发布时间**：2026-11-09 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~5090 词（约 23 分钟）
> - **原文链接**：[阅读原文](https://xuewyang.github.io/posts/kv) ｜ [X 原帖](https://x.com/adityachawla700/status/2137570682435416559)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-29_AI_kv-cache-internals-pagedattention-ra_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261229-ai-kv-cache-internals-pagedattentio-d4e2c6-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261229-ai-kv-cache-internals-pagedattentio-d4e2c6-a4.pdf]]

## 今日入选理由

过去24小时内在 X 上获高收藏的推理工程长文：约 8,000 词，从 KV 缓存讲到 PagedAttention 与推测解码，分享帖 490 书签、340 赞，非新闻或盘点。

## 核心洞察 (TL;DR)

- 解码受内存带宽限制：每一步都要读取全部权重和整个 KV 缓存，因此推理引擎的核心工作是管理 KV 缓存的大小、归属与浪费。
- 连续批处理让完成的序列立即离开、等待的请求随时加入；PagedAttention 用固定大小的块和块表消除碎片并支持共享，SGLang 的 RadixAttention 则把已完成请求的 KV 保留在前缀树中跨请求复用。
- 推测解码不节省计算，而是节省读取权重的次数：廉价草稿模型猜 k 个 token，目标模型一次传播验证，在小批量、草稿便宜且常与目标一致时提速，输出分布与目标模型相同。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261229-ai-kv-cache-internals-pagedattentio-d4e2c6` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
Training a language model and generating text with it run the same layers, but they are different workloads. Training sees the whole sequence at once. Generation produces one token at a time, and without a trick it would redo almost all of its work at every step. The trick is the KV cache, and once you have it, most of what an inference engine like vLLM does is managing it: how big it is, who gets to use it, and how to avoid wasting it.
> 训练语言模型和用它生成文本，运行的是同样的层，但它们是不同的工作负载。训练一次看到整个序列。生成则一次产生一个 token，如果不借助一个技巧，它在每一步都会重做几乎全部工作。这个技巧就是 KV 缓存（KV cache）。一旦有了它，像 vLLM 这样的推理引擎所做的大部分事情就是管理它：它有多大、谁可以使用它，以及如何避免浪费它。

<!-- block:p002 type:paragraph -->
This post builds it up from one attention layer to continuous batching and PagedAttention, with PyTorch code that runs on a CPU and numbers you can check by hand.
> 本文从一个注意力层讲起，逐步构建到连续批处理（continuous batching）和 PagedAttention，所用的 PyTorch 代码可以在 CPU 上运行，其中的数字也可以手工核对。

<!-- block:h003 type:heading -->
### Training doesn’t need a KV cache
> 训练不需要 KV 缓存

<!-- block:p004 type:paragraph -->
Training uses teacher forcing: the whole sequence is known, so all T tokens go through the model in one forward pass, with a causal mask so that token i only attends to tokens ≤ i. Every token’s keys and values are computed exactly once in that pass, and nothing comes later that could reuse them. (They are kept for the backward pass, but as ordinary activations, not as a cache.)
> 训练使用教师强制（teacher forcing）：整个序列是已知的，因此全部 T 个 token 在一次前向传播中通过模型，并使用因果掩码（causal mask），使 token i 只关注 token ≤ i。每个 token 的键和值在这次传播中都只计算一次，之后也没有什么会复用它们。（它们会为反向传播保留下来，但只是作为普通的激活值，而不是缓存。）

<!-- block:p005 type:paragraph -->
Generation is different. To produce token 101, the model needs attention over tokens 1–100; for token 102, over 1–101. Without a cache, every step recomputes the keys and values of every earlier token. With a cache, each token’s keys and values are computed once and stored.
> 生成则不同。要产生 token 101，模型需要对 token 1–100 做注意力计算；要产生 token 102，则需要对 1–101。没有缓存时，每一步都会重新计算所有先前 token 的键和值。有了缓存，每个 token 的键和值只计算一次并存储起来。

<!-- block:p006 type:paragraph -->
One exception on the training side: RL post-training (PPO, GRPO) generates rollouts inside the training loop, and that generation is inference, KV cache included.
> 训练一侧有一个例外：强化学习后训练（RL post-training，如 PPO、GRPO）会在训练循环内部生成采样轨迹（rollout），而这种生成就是推理，也包括 KV 缓存。

<!-- block:h007 type:heading -->
### Queries, keys and values: who is who
> 查询、键和值：谁是谁

<!-- block:p008 type:paragraph -->
Every token produces all three vectors in every attention layer:
> 在每个注意力层中，每个 token 都会产生全部三种向量：

<!-- block:l009 type:list_item -->
- the query: what this token is looking for,
> 查询（query）：这个 token 在寻找什么；

<!-- block:l010 type:list_item -->
- the key: what this token offers to be matched against,
> 键（key）：这个 token 提供什么来供匹配；

<!-- block:l011 type:list_item -->
- the value: what this token passes on if it is matched.
> 值（value）：如果被匹配，这个 token 传递出去什么。

<!-- block:p012 type:paragraph -->
What changes between phases is which tokens’ queries you need:
> 各阶段之间变化的是：你需要哪些 token 的查询：

<!-- block:c013 type:code -->
```
| Phase | Queries | Keys and values |
|---|---|---|
| Training | every token | every token (causal mask) |
| Prefill | every prompt token | every prompt token (causal mask); written to the cache |
| Decode | only the newest token | every earlier token, read from the cache, plus the newest token’s own |
```
> | 阶段 | 查询 | 键和值 |
|---|---|---|
| 训练 | 每个 token | 每个 token（因果掩码） |
| 预填充 | 每个提示词 token | 每个提示词 token（因果掩码）；写入缓存 |
| 解码 | 只有最新的 token | 每个先前的 token（从缓存读取），加上最新 token 自身的 |

<!-- block:p014 type:paragraph -->
So “the query is the new token” is true in decode. In training and prefill, every token is a query and a key and a value at the same time.
> 因此，“查询就是新 token”在解码阶段是成立的。在训练和预填充阶段，每个 token 同时是查询、键和值。

<!-- block:h015 type:heading -->
### Prefill and decode
> 预填充与解码

<!-- block:p016 type:paragraph -->
Generating text is exactly two phases: inference = prefill + decode. Prefill runs once per request; decode runs once per generated token. (Around them sit tokenization, sampling and detokenization, which are cheap. A request that only scores text, such as computing log-probabilities of a fixed answer, is prefill alone.)
> 生成文本恰好分为两个阶段：推理 = 预填充（prefill）+ 解码（decode）。预填充每个请求运行一次；解码每生成一个 token 运行一次。（它们周围还有分词、采样和去分词，这些都很便宜。只对文本打分的请求，例如计算某个固定答案的对数概率，只做预填充。）

<!-- block:p017 type:paragraph -->
Prefill processes the prompt. It is known in advance, so all its tokens go through in parallel, exactly like a training forward pass. The key idea: prefill is one large matrix multiplication per layer, [prompt tokens × hidden] × [hidden × hidden], which computes the keys and values of every prompt token at once and writes them into the KV cache. Large matrix multiplies are what GPUs do best, so prefill is limited by compute, not memory. It is efficient but not free: attention grows with the square of the prompt length, so a 100K-token prompt can take seconds. Prefill produces two things: the KV cache for the whole prompt and the first generated token.
> 预填充处理提示词。提示词事先已知，因此它的所有 token 并行通过，和训练时的前向传播完全一样。关键思想是：预填充在每一层是一次大型矩阵乘法，[提示词 token 数 × 隐藏维度] × [隐藏维度 × 隐藏维度]，它一次算出每个提示词 token 的键和值，并写入 KV 缓存。大型矩阵乘法正是 GPU 最擅长的，所以预填充受限于计算，而不是内存。它高效，但并非免费：注意力的计算量随提示词长度的平方增长，因此一个 10 万 token 的提示词可能需要几秒钟。预填充产生两样东西：整个提示词的 KV 缓存，以及第一个生成的 token。

<!-- block:p018 type:paragraph -->
Decode produces every later token, one per step:
> 解码产生之后的每一个 token，每步一个：

<!-- block:c019 type:code -->
```
query  = the token generated last step          shape [batch, heads, 1, head_dim]
keys   = cached K of all earlier tokens + this token's own K (appended first)
values = cached V of all earlier tokens + this token's own V
attention → MLP → LM head → next token, which becomes the next step's query
```
> query  = the token generated last step          shape [batch, heads, 1, head_dim]
keys   = cached K of all earlier tokens + this token's own K (appended first)
values = cached V of all earlier tokens + this token's own V
attention → MLP → LM head → next token, which becomes the next step's query

<!-- block:p020 type:paragraph -->
Each decode step does very little arithmetic but has to read every weight of the model and the sequence’s whole KV cache. Decode is limited by memory bandwidth, not compute. That fact drives everything below.
> 每个解码步骤的算术运算很少，却必须读取模型的每一个权重，以及该序列的整个 KV 缓存。解码受限于内存带宽，而不是计算。这一事实决定了下文的一切。

<!-- block:h021 type:heading -->
### A KV cache in PyTorch
> 用 PyTorch 实现一个 KV 缓存

<!-- block:p022 type:paragraph -->
One attention layer. It runs a prefill of 6 tokens, then decodes 4 tokens one at a time, and checks the result against plain causal attention over all 10 tokens:
> 一个注意力层。它先对 6 个 token 做预填充，然后逐个解码 4 个 token，并把结果与对全部 10 个 token 做普通因果注意力的结果进行对照：

<!-- block:c023 type:code -->
```
import torch, torch.nn as nn, torch.nn.functional as F
torch.manual_seed(0)
d, H = 64, 4                      # hidden size, heads
hd = d // H                       # head dim
Wq, Wk, Wv, Wo = (nn.Linear(d, d, bias=False) for _ in range(4))

def heads(x):                     # [B, T, d] -> [B, H, T, hd]
    B, T, _ = x.shape
    return x.view(B, T, H, hd).transpose(1, 2)

def merge(o):                     # [B, H, T, hd] -> [B, T, d]
    B, _, T, _ = o.shape
    return o.transpose(1, 2).reshape(B, T, d)

# Training / no cache: every token is a query at once, the causal mask hides the future.
def attn_full(x):
    q, k, v = heads(Wq(x)), heads(Wk(x)), heads(Wv(x))
    return Wo(merge(F.scaled_dot_product_attention(q, k, v, is_causal=True)))

# Inference with a cache: only the NEW tokens are computed; old K/V are reused.
class KVCache:
    def __init__(self):
        self.k = self.v = None    # [B, H, T_so_far, hd]
    def append(self, k, v):
        self.k = k if self.k is None else torch.cat([self.k, k], dim=2)
        self.v = v if self.v is None else torch.cat([self.v, v], dim=2)
        return self.k, self.v

def attn_cached(x_new, cache):    # x_new: [B, t, d], the t newest tokens only
    q = heads(Wq(x_new))                                       # queries: new tokens
    k, v = cache.append(heads(Wk(x_new)), heads(Wv(x_new)))    # keys/values: old + new
    t, T = q.shape[2], k.shape[2]
    mask = torch.ones(t, T, dtype=torch.bool).tril(diagonal=T - t)  # new token i sees the cache + new tokens ≤ i
    return Wo(merge(F.scaled_dot_product_attention(q, k, v, attn_mask=mask)))

x = torch.randn(1, 10, d)         # 10 token embeddings: 6 "prompt" + 4 "generated"
with torch.no_grad():
    ref = attn_full(x)
    cache = KVCache()
    outs = [attn_cached(x[:, :6], cache)]          # PREFILL: 6 queries, writes 6 K/V
    for i in range(6, 10):                         # DECODE: 1 query per step
        outs.append(attn_cached(x[:, i:i + 1], cache))
    out = torch.cat(outs, dim=1)
print("max |cached - full| =", (out - ref).abs().max().item())
```
> import torch, torch.nn as nn, torch.nn.functional as F
torch.manual_seed(0)
d, H = 64, 4                      # hidden size, heads
hd = d // H                       # head dim
Wq, Wk, Wv, Wo = (nn.Linear(d, d, bias=False) for _ in range(4))

def heads(x):                     # [B, T, d] -> [B, H, T, hd]
    B, T, _ = x.shape
    return x.view(B, T, H, hd).transpose(1, 2)

def merge(o):                     # [B, H, T, hd] -> [B, T, d]
    B, _, T, _ = o.shape
    return o.transpose(1, 2).reshape(B, T, d)

# Training / no cache: every token is a query at once, the causal mask hides the future.
def attn_full(x):
    q, k, v = heads(Wq(x)), heads(Wk(x)), heads(Wv(x))
    return Wo(merge(F.scaled_dot_product_attention(q, k, v, is_causal=True)))

# Inference with a cache: only the NEW tokens are computed; old K/V are reused.
class KVCache:
    def __init__(self):
        self.k = self.v = None    # [B, H, T_so_far, hd]
    def append(self, k, v):
        self.k = k if self.k is None else torch.cat([self.k, k], dim=2)
        self.v = v if self.v is None else torch.cat([self.v, v], dim=2)
        return self.k, self.v

def attn_cached(x_new, cache):    # x_new: [B, t, d], the t newest tokens only
    q = heads(Wq(x_new))                                       # queries: new tokens
    k, v = cache.append(heads(Wk(x_new)), heads(Wv(x_new)))    # keys/values: old + new
    t, T = q.shape[2], k.shape[2]
    mask = torch.ones(t, T, dtype=torch.bool).tril(diagonal=T - t)  # new token i sees the cache + new tokens ≤ i
    return Wo(merge(F.scaled_dot_product_attention(q, k, v, attn_mask=mask)))

x = torch.randn(1, 10, d)         # 10 token embeddings: 6 "prompt" + 4 "generated"
with torch.no_grad():
    ref = attn_full(x)
    cache = KVCache()
    outs = [attn_cached(x[:, :6], cache)]          # PREFILL: 6 queries, writes 6 K/V
    for i in range(6, 10):                         # DECODE: 1 query per step
        outs.append(attn_cached(x[:, i:i + 1], cache))
    out = torch.cat(outs, dim=1)
print("max |cached - full| =", (out - ref).abs().max().item())

<!-- block:c024 type:code -->
```
max |cached - full| = 7.5e-08
```
> max |cached - full| = 7.5e-08

<!-- block:p025 type:paragraph -->
The cached version gives the same answer while computing each token’s K and V once. A real model keeps one such cache per layer. (In real generation the decode input is the embedding of the token just sampled; feeding the known x here lets us compare against the full computation.)
> 带缓存的版本给出相同的答案，同时每个 token 的 K 和 V 只计算一次。真实模型每一层都保留一个这样的缓存。（在真实生成中，解码的输入是刚刚采样出的 token 的嵌入；这里输入已知的 x，是为了能与完整计算进行比较。）

<!-- block:h026 type:heading -->
### How big is the cache?
> 缓存有多大？

<!-- block:c027 type:code -->
```
bytes per token = 2 (K and V) × layers × kv_heads × head_dim × bytes per value
```
> bytes per token = 2 (K and V) × layers × kv_heads × head_dim × bytes per value

<!-- block:p028 type:paragraph -->
For Llama-3-8B (32 layers, 8 KV heads, head dimension 128, BF16): 2 × 32 × 8 × 128 × 2 = 131,072 bytes, 128 KB per token. A 4K-token sequence needs 0.5 GB; a 128K-token sequence needs 16 GB, more than the model’s own weights.
> 对于 Llama-3-8B（32 层，8 个 KV 头，头维度 128，BF16）：2 × 32 × 8 × 128 × 2 = 131,072 字节，即每个 token 128 KB。一个 4K token 的序列需要 0.5 GB；一个 128K token 的序列需要 16 GB，比模型自身的权重还多。

<!-- block:p029 type:paragraph -->
That is why model designs work hard to shrink it:
> 这就是为什么模型设计要花大力气缩小它：

<!-- block:l030 type:list_item -->
- Multi-query and grouped-query attention (MQA, GQA) share each key/value head across several query heads. Llama-3-8B’s 8 KV heads for 32 query heads make its cache 4× smaller.
> 多查询注意力和分组查询注意力（MQA、GQA）让多个查询头共享同一个键/值头。Llama-3-8B 用 8 个 KV 头对应 32 个查询头，使其缓存缩小到原来的 1/4。

<!-- block:l031 type:list_item -->
- Multi-head latent attention (MLA), from DeepSeek-V2, caches a small compressed vector per token instead of full keys and values; the paper reports a 93.3% smaller KV cache.
> 多头潜在注意力（MLA），来自 DeepSeek-V2，为每个 token 缓存一个小的压缩向量，而不是完整的键和值；论文报告 KV 缓存缩小了 93.3%。

<!-- block:l032 type:list_item -->
- Sliding-window, sparse and hybrid attention keep keys and values for only some tokens, or only in some layers.
> 滑动窗口注意力、稀疏注意力和混合注意力只为部分 token 保留键和值，或者只在部分层中保留。

<!-- block:l033 type:list_item -->
- FP8 KV cache halves the bytes for any model.
> FP8 KV 缓存能让任何模型的字节数减半。

<!-- block:h034 type:heading -->
#### MLA: how does decode get full-size keys and values back?
> MLA：解码时如何取回完整尺寸的键和值？

<!-- block:p035 type:paragraph -->
MLA caches one small latent vector per token, c = W_DKV · h, instead of full keys and values. The keys and values are linear functions of it: k_i = W_UK,i · c and v_i = W_UV,i · c for head i. There are two ways to use that in decode.
> MLA 为每个 token 缓存一个小的潜在向量 c = W_DKV · h，而不是完整的键和值。键和值是它的线性函数：对于头 i，k_i = W_UK,i · c，v_i = W_UV,i · c。在解码中利用这一点有两种方式。

<!-- block:p036 type:paragraph -->
Expand. Multiply every cached latent by W_UK and W_UV at every step to rebuild full K and V, then run normal attention. That works, but it rebuilds T full-size keys and values per step, which is the very memory and bandwidth the latent was meant to save.
> 展开（Expand）。每一步都把每个缓存的潜在向量乘以 W_UK 和 W_UV，重建完整的 K 和 V，然后运行普通注意力。这样做可行，但它每一步都要重建 T 个完整尺寸的键和值，而这恰恰是潜在向量本想节省的内存和带宽。

<!-- block:p037 type:paragraph -->
Absorb (what real engines do in decode). Because everything is linear, the up-projections can be moved off the cache:
> 吸收（Absorb，真实引擎在解码时的做法）。因为一切都是线性的，可以把上投影从缓存上移走：

<!-- block:c038 type:code -->
```
score  = q_i · k_t = q_i · (W_UK,i c_t) = (W_UK,iᵀ q_i) · c_t        → fold W_UK into the query
output = Σ_t p_t v_t = W_UV,i (Σ_t p_t c_t)                         → fold W_UV into the output projection
```
> score  = q_i · k_t = q_i · (W_UK,i c_t) = (W_UK,iᵀ q_i) · c_t        → fold W_UK into the query
output = Σ_t p_t v_t = W_UV,i (Σ_t p_t c_t)                         → fold W_UV into the output projection

<!-- block:p039 type:paragraph -->
So the new token’s query is projected into latent space once, attention is computed directly against the cached latents, and the weighted sum of latents is projected up once at the end. Full-size keys and values are never built. In effect, every head attends over one shared 512-dimensional “key = value” vector per token, like multi-query attention with a wide head. Prefill is compute-bound, so engines usually take the expand path there and the absorbed path in decode.
> 于是，新 token 的查询只被投影到潜在空间一次，注意力直接针对缓存的潜在向量计算，潜在向量的加权和在最后被上投影一次。完整尺寸的键和值从未被构建出来。实际上，每个头都在每个 token 的一个共享的 512 维“键 = 值”向量上做注意力，就像一个头很宽的多查询注意力。预填充受计算限制，因此引擎通常在预填充时走展开路径，在解码时走吸收路径。

<!-- block:p040 type:paragraph -->
One catch is rotary position embeddings (RoPE). They rotate the key by a position-dependent matrix that sits between q and W_UK, so W_UK can’t be folded into the query. DeepSeek-V2 therefore splits each key into two parts: a part with no position information, built from the latent, and a small extra RoPE key (64 dimensions) shared by all heads and cached next to the latent. Per token and per layer, DeepSeek-V2 caches 512 + 64 = 576 numbers, against 2 × 128 heads × 128 = 32,768 for standard multi-head attention.
> 有一个难点是旋转位置编码（RoPE）。它用一个依赖位置的矩阵旋转键，而这个矩阵位于 q 和 W_UK 之间，因此 W_UK 无法被吸收进查询。于是 DeepSeek-V2 把每个键拆成两部分：一部分不含位置信息，由潜在向量构建；另一部分是一个小的额外 RoPE 键（64 维），由所有头共享，并与潜在向量一起缓存。每个 token、每一层，DeepSeek-V2 缓存 512 + 64 = 576 个数，而标准多头注意力是 2 × 128 个头 × 128 = 32,768 个。

<!-- block:p041 type:paragraph -->
A check in PyTorch (RoPE part left out):
> 用 PyTorch 做一次检验（略去 RoPE 部分）：

<!-- block:c042 type:code -->
```
c = h_past @ W_DKV.T                                   # KV CACHE: [T, dc]
q = torch.einsum("hkd,d->hk", W_Q, h_new)              # new token's query, per head
# (a) expand: rebuild full K, V from the latent
K = torch.einsum("hkc,tc->htk", W_UK, c); V = torch.einsum("hkc,tc->htk", W_UV, c)
p = torch.softmax(torch.einsum("hk,htk->ht", q, K) / dh**0.5, -1)
out_a = torch.einsum("dhk,hk->d", W_O, torch.einsum("ht,htk->hk", p, V))
# (b) absorb: query into latent space, attend over the latents, project up once
q_lat = torch.einsum("hkc,hk->hc", W_UK, q)
p2 = torch.softmax(torch.einsum("hc,tc->ht", q_lat, c) / dh**0.5, -1)
out_b = torch.einsum("dhk,hk->d", W_O, torch.einsum("hkc,hc->hk", W_UV, p2 @ c))
# max |out_a - out_b| = 4.5e-07
```
> c = h_past @ W_DKV.T                                   # KV CACHE: [T, dc]
q = torch.einsum("hkd,d->hk", W_Q, h_new)              # new token's query, per head
# (a) expand: rebuild full K, V from the latent
K = torch.einsum("hkc,tc->htk", W_UK, c); V = torch.einsum("hkc,tc->htk", W_UV, c)
p = torch.softmax(torch.einsum("hk,htk->ht", q, K) / dh**0.5, -1)
out_a = torch.einsum("dhk,hk->d", W_O, torch.einsum("ht,htk->hk", p, V))
# (b) absorb: query into latent space, attend over the latents, project up once
q_lat = torch.einsum("hkc,hk->hc", W_UK, q)
p2 = torch.softmax(torch.einsum("hc,tc->ht", q_lat, c) / dh**0.5, -1)
out_b = torch.einsum("dhk,hk->d", W_O, torch.einsum("hkc,hc->hk", W_UV, p2 @ c))
# max |out_a - out_b| = 4.5e-07

<!-- block:h043 type:heading -->
### Why batching helps decode
> 为什么批处理有助于解码

<!-- block:p044 type:paragraph -->
A decode step reads all the weights once, whatever the batch size. Batch 256 sequences and the same weight read serves all of them. The KV cache does not share like this: each sequence reads its own.
> 无论批大小是多少，一个解码步骤都要把所有权重读取一次。把 256 个序列组成一批，同一次权重读取就能服务于所有这些序列。KV 缓存不能这样共享：每个序列读取自己的缓存。

<!-- block:p045 type:paragraph -->
Where the step times come from, for an 8B model in BF16 on one H200 with 1K-token contexts:
> 以下是步骤耗时的来源，针对在单张 H200 上以 BF16 运行的 8B 模型，上下文长度为 1K token：

<!-- block:c046 type:code -->
```
lower bound = bytes read ÷ memory bandwidth
weights: 8B params × 2 bytes = 16 GB;   16 GB ÷ 4.8 TB/s = 3.3 ms   ← no step can be faster than this

batch 1:   KV read 1K tokens × 128 KB = 0.13 GB (adds 0.03 ms);  compute 2 × 8B = 16 GFLOP (~0.02 ms)
           ideal 3.4 ms; real kernels reach ~80–90% of peak bandwidth, plus launch overhead → ~4 ms
batch 256: KV read 256 × 0.13 GB = 34 GB (now twice the weights);  16 + 34 = 50 GB → 10.5 ms ideal, ~13 ms real
           compute 2 × 8B × 256 = 4.1 TFLOP → ~4 ms at peak, ~7 ms real, partly overlapped with the reads
           plus attention and sampling overheads → ~15–20 ms
```
> lower bound = bytes read ÷ memory bandwidth
weights: 8B params × 2 bytes = 16 GB;   16 GB ÷ 4.8 TB/s = 3.3 ms   ← no step can be faster than this

batch 1:   KV read 1K tokens × 128 KB = 0.13 GB (adds 0.03 ms);  compute 2 × 8B = 16 GFLOP (~0.02 ms)
           ideal 3.4 ms; real kernels reach ~80–90% of peak bandwidth, plus launch overhead → ~4 ms
batch 256: KV read 256 × 0.13 GB = 34 GB (now twice the weights);  16 + 34 = 50 GB → 10.5 ms ideal, ~13 ms real
           compute 2 × 8B × 256 = 4.1 TFLOP → ~4 ms at peak, ~7 ms real, partly overlapped with the reads
           plus attention and sampling overheads → ~15–20 ms

<!-- block:p047 type:paragraph -->
So 3.3 ms is the floor set by physics (every weight must cross the memory bus once), and ~4 ms is what real kernels achieve at batch 1. Both are memory-bound: the arithmetic takes a few percent of the time. Roughly:
> 因此，3.3 ms 是物理规律设定的下限（每个权重都必须经过一次内存总线），而约 4 ms 是真实内核在批大小为 1 时达到的水平。两者都受内存限制：算术运算只占时间的百分之几。粗略地说：

<!-- block:c048 type:code -->
```
batch 1:    ~4 ms per step   →  250 tokens/s for that user,   250 tokens/s total
batch 256:  ~20 ms per step  →   50 tokens/s for each user, ~12,800 tokens/s total
```
> batch 1:    ~4 ms per step   →  250 tokens/s for that user,   250 tokens/s total
batch 256:  ~20 ms per step  →   50 tokens/s for each user, ~12,800 tokens/s total

<!-- block:p049 type:paragraph -->
At large batches the KV reads, not the weights, take most of the time, which is why the cache’s size matters so much.
> 在大批量下，占用大部分时间的是 KV 读取，而不是权重，这就是缓存大小如此重要的原因。

<!-- block:p050 type:paragraph -->
So the more sequences fit in memory at once, the higher the throughput, and what limits how many fit is the KV cache.
> 因此，内存中同时能容纳的序列越多，吞吐量就越高，而限制能容纳多少序列的，正是 KV 缓存。

<!-- block:h051 type:heading -->
### Static batching and its waste
> 静态批处理及其浪费

<!-- block:p052 type:paragraph -->
The simple approach: take a batch of prompts, pad them to the same length, and decode until every one is finished.
> 简单的做法是：取一批提示词，把它们填充到相同长度，然后一直解码，直到每一个都完成。

<!-- block:c053 type:code -->
```
request   prompt   tokens wanted
   0         5          3
   1         2          8
   2         7          2
   3         3          6
   4         4          4
static: pad all to 7, run 8 steps for all 5 → request 2 finished at step 2 but keeps its slot for 6 more
```
> request   prompt   tokens wanted
   0         5          3
   1         2          8
   2         7          2
   3         3          6
   4         4          4
static: pad all to 7, run 8 steps for all 5 → request 2 finished at step 2 but keeps its slot for 6 more

<!-- block:p054 type:paragraph -->
Two kinds of waste: padding, and finished sequences that hold their slot until the slowest one ends. Older servers also reserved KV memory for the maximum length up front, as one contiguous buffer per request, so most of the memory was reserved but never used. The vLLM paper measured existing systems using only 20–40% of their KV memory for actual tokens.
> 有两种浪费：填充，以及已完成的序列一直占着自己的槽位，直到最慢的那个结束。较老的服务器还会预先为最大长度预留 KV 内存，每个请求一块连续缓冲区，因此大部分内存被预留了却从未使用。vLLM 论文测得，现有系统只有 20–40% 的 KV 内存真正用于存放 token。

<!-- block:h055 type:heading -->
### Continuous batching
> 连续批处理

<!-- block:p056 type:paragraph -->
Orca (OSDI 2022) fixed the scheduling half: decide the batch at every step, not once per batch. A finished sequence leaves immediately; a waiting request joins at the next step. The GPU never runs a slot for a sequence that is done.
> Orca（OSDI 2022）解决了调度这一半：在每一步决定批次，而不是每个批次决定一次。已完成的序列立即离开；等待中的请求在下一步加入。GPU 永远不会为一个已经完成的序列运行槽位。

<!-- block:p057 type:paragraph -->
To make joining and leaving cheap, the memory has to be easy to hand out and take back. That is the job of PagedAttention.
> 要让加入和离开变得廉价，内存必须易于分配和收回。这就是 PagedAttention 的工作。

<!-- block:h058 type:heading -->
### PagedAttention: the KV cache in blocks
> PagedAttention：以块为单位的 KV 缓存

<!-- block:p059 type:paragraph -->
vLLM (Kwon et al., SOSP 2023) borrowed the idea of virtual memory. The KV cache is one big pool of fixed-size blocks (16 tokens by default), allocated once at startup. Each request has a block table that maps its logical blocks (block 0 = tokens 0–15, block 1 = tokens 16–31, …) to physical blocks anywhere in the pool.
> vLLM（Kwon 等人，SOSP 2023）借用了虚拟内存的思想。KV 缓存是一大池固定大小的块（默认 16 个 token），在启动时一次性分配。每个请求有一张块表（block table），把它的逻辑块（块 0 = token 0–15，块 1 = token 16–31，……）映射到池中任意位置的物理块。

<!-- block:i060 type:image -->
![[20261229-ai-kv-cache-internals-pagedattentio-d4e2c6_fig_001.png]]
*PagedAttention: two requests see contiguous logical blocks of 4 tokens; their block tables map them to physical blocks scattered across one preallocated GPU pool; free blocks are on a free list*
> PagedAttention：两个请求看到的是各自连续的逻辑块，每块 4 个 token；它们的块表把这些逻辑块映射到一个预先分配的 GPU 池中分散的物理块；空闲块放在空闲列表中

<!-- block:p061 type:paragraph -->
Block size 4 for readability. Request A has 9 tokens in three logical blocks, stored in physical blocks 7, 1 and 3. Request B has 6 tokens in blocks 5 and 2. When A decodes “and”, the attention kernel follows A’s table and reads all 9 keys and values from three scattered blocks.
> 为便于阅读，块大小取 4。请求 A 有 9 个 token，分布在三个逻辑块中，存放在物理块 7、1 和 3。请求 B 有 6 个 token，存放在块 5 和 2。当 A 解码 “and” 时，注意力内核沿着 A 的块表，从三个分散的块中读取全部 9 个键和值。

<!-- block:p062 type:paragraph -->
What this buys:
> 这样做带来的好处：

<!-- block:l063 type:list_item -->
- Allocate on demand. A sequence takes a new block only when its last one is full. The waste is at most one partly filled block per sequence.
> 按需分配。一个序列只有在最后一个块填满时才取一个新块。浪费最多是每个序列一个未填满的块。

<!-- block:l064 type:list_item -->
- Free immediately. A finished sequence returns its blocks to the free list, and a waiting request can use them at the next step.
> 立即释放。已完成的序列把它的块归还到空闲列表，等待中的请求在下一步就可以使用它们。

<!-- block:l065 type:list_item -->
- No fragmentation. Blocks don’t need to be contiguous, so any free block will do.
> 没有碎片。块不需要连续，因此任何空闲块都可以使用。

<!-- block:l066 type:list_item -->
- Sharing. Two block tables can point at the same physical block: a shared system prompt, or n samples of the same prompt. A block is copied only when the sequences diverge (copy-on-write).
> 共享。两张块表可以指向同一个物理块：共享的系统提示词，或同一提示词的 n 个采样。只有当序列出现分歧时，才会复制这个块（写时复制，copy-on-write）。

<!-- block:p067 type:paragraph -->
With little waste, more sequences fit, and the vLLM paper reports 2–4× the throughput of earlier systems at the same latency.
> 浪费很少，就能容纳更多序列；vLLM 论文报告，在相同延迟下，吞吐量是早期系统的 2–4 倍。

<!-- block:h068 type:heading -->
### A toy vLLM: continuous batching with a paged cache
> 一个玩具版 vLLM：带分页缓存的连续批处理

<!-- block:p069 type:paragraph -->
Here is the core of a toy engine: a toy model (embedding, one attention layer, LM head, greedy decoding), a paged KV pool, and a scheduler that admits, preempts and retires requests at every step. h and m reshape to and from heads, like heads and merge above.
> 下面是一个玩具引擎的核心：一个玩具模型（嵌入、一个注意力层、LM 头、贪心解码）、一个分页 KV 池，以及一个在每一步接纳、抢占和退出请求的调度器。h 和 m 负责变换到多头形状和从多头形状还原，类似上文的 heads 和 merge。

<!-- block:c070 type:code -->
```
BLOCK, NUM_BLOCKS = 4, 10                        # tiny pool: 10 blocks × 4 tokens
k_pool = torch.zeros(NUM_BLOCKS, H, BLOCK, hd)   # physical KV memory, allocated once
v_pool = torch.zeros(NUM_BLOCKS, H, BLOCK, hd)
free = list(range(NUM_BLOCKS))                   # free list

class Seq:
    def __init__(s, rid, prompt, n_new):
        s.rid, s.toks, s.n_prompt, s.n_new = rid, list(prompt), len(prompt), n_new
        s.blocks, s.n_cached = [], 0             # block table: logical j -> physical s.blocks[j]
    def done(s): return len(s.toks) - s.n_prompt >= s.n_new

def write_kv(s, k, v):                           # k, v: [H, t, hd] for positions n_cached, ...
    for j in range(k.shape[1]):
        pos = s.n_cached + j
        if pos // BLOCK == len(s.blocks): s.blocks.append(free.pop(0))   # allocate on demand
        b = s.blocks[pos // BLOCK]                                        # block table lookup
        k_pool[b, :, pos % BLOCK], v_pool[b, :, pos % BLOCK] = k[:, j], v[:, j]
    s.n_cached += k.shape[1]

def read_kv(s):                                  # gather this sequence's blocks via its table
    idx = torch.tensor(s.blocks)
    K = k_pool[idx].transpose(0, 1).reshape(H, -1, hd)[:, :s.n_cached]
    V = v_pool[idx].transpose(0, 1).reshape(H, -1, hd)[:, :s.n_cached]
    return K, V

def forward(s, new_toks):                        # run one sequence's new tokens, return next token
    x = emb(torch.tensor(new_toks)); q = h(Wq(x))
    write_kv(s, h(Wk(x)), h(Wv(x)))
    K, V = read_kv(s); t, T = q.shape[1], K.shape[1]
    mask = torch.ones(t, T, dtype=torch.bool).tril(T - t)
    return head(Wo(m(F.scaled_dot_product_attention(q, K, V, attn_mask=mask)))[-1]).argmax().item()

def blocks_needed(n): return -(-n // BLOCK)

def continuous_batch(requests, max_running=3):
    waiting, running, results = [Seq(*r) for r in requests], [], {}
    while waiting or running:
        # 1) admit while there is a batch slot AND enough free blocks for the prompt
        while waiting and len(running) < max_running and blocks_needed(len(waiting[0].toks) + 1) <= len(free):
            s = waiting.pop(0); running.append(s)
            s.toks.append(forward(s, s.toks))    # PREFILL: whole prompt at once, emits the 1st token
        # 2) out of blocks? preempt the newest sequence; it is recomputed when readmitted
        while running and sum(s.n_cached % BLOCK == 0 for s in running) > len(free):
            s = running.pop(); free.extend(s.blocks); s.blocks, s.n_cached = [], 0
            s.n_prompt, s.n_new = len(s.toks), s.n_new - (len(s.toks) - s.n_prompt)
            waiting.insert(0, s)
        # 3) DECODE one token for every running sequence
        for s in running:
            if not s.done(): s.toks.append(forward(s, [s.toks[-1]]))
        # 4) finished sequences leave now and give their blocks back
        for s in [s for s in running if s.done()]:
            running.remove(s); free.extend(s.blocks); results[s.rid] = s
    return results
```
> BLOCK, NUM_BLOCKS = 4, 10                        # tiny pool: 10 blocks × 4 tokens
k_pool = torch.zeros(NUM_BLOCKS, H, BLOCK, hd)   # physical KV memory, allocated once
v_pool = torch.zeros(NUM_BLOCKS, H, BLOCK, hd)
free = list(range(NUM_BLOCKS))                   # free list

class Seq:
    def __init__(s, rid, prompt, n_new):
        s.rid, s.toks, s.n_prompt, s.n_new = rid, list(prompt), len(prompt), n_new
        s.blocks, s.n_cached = [], 0             # block table: logical j -> physical s.blocks[j]
    def done(s): return len(s.toks) - s.n_prompt >= s.n_new

def write_kv(s, k, v):                           # k, v: [H, t, hd] for positions n_cached, ...
    for j in range(k.shape[1]):
        pos = s.n_cached + j
        if pos // BLOCK == len(s.blocks): s.blocks.append(free.pop(0))   # allocate on demand
        b = s.blocks[pos // BLOCK]                                        # block table lookup
        k_pool[b, :, pos % BLOCK], v_pool[b, :, pos % BLOCK] = k[:, j], v[:, j]
    s.n_cached += k.shape[1]

def read_kv(s):                                  # gather this sequence's blocks via its table
    idx = torch.tensor(s.blocks)
    K = k_pool[idx].transpose(0, 1).reshape(H, -1, hd)[:, :s.n_cached]
    V = v_pool[idx].transpose(0, 1).reshape(H, -1, hd)[:, :s.n_cached]
    return K, V

def forward(s, new_toks):                        # run one sequence's new tokens, return next token
    x = emb(torch.tensor(new_toks)); q = h(Wq(x))
    write_kv(s, h(Wk(x)), h(Wv(x)))
    K, V = read_kv(s); t, T = q.shape[1], K.shape[1]
    mask = torch.ones(t, T, dtype=torch.bool).tril(T - t)
    return head(Wo(m(F.scaled_dot_product_attention(q, K, V, attn_mask=mask)))[-1]).argmax().item()

def blocks_needed(n): return -(-n // BLOCK)

def continuous_batch(requests, max_running=3):
    waiting, running, results = [Seq(*r) for r in requests], [], {}
    while waiting or running:
        # 1) admit while there is a batch slot AND enough free blocks for the prompt
        while waiting and len(running) < max_running and blocks_needed(len(waiting[0].toks) + 1) <= len(free):
            s = waiting.pop(0); running.append(s)
            s.toks.append(forward(s, s.toks))    # PREFILL: whole prompt at once, emits the 1st token
        # 2) out of blocks? preempt the newest sequence; it is recomputed when readmitted
        while running and sum(s.n_cached % BLOCK == 0 for s in running) > len(free):
            s = running.pop(); free.extend(s.blocks); s.blocks, s.n_cached = [], 0
            s.n_prompt, s.n_new = len(s.toks), s.n_new - (len(s.toks) - s.n_prompt)
            waiting.insert(0, s)
        # 3) DECODE one token for every running sequence
        for s in running:
            if not s.done(): s.toks.append(forward(s, [s.toks[-1]]))
        # 4) finished sequences leave now and give their blocks back
        for s in [s for s in running if s.done()]:
            running.remove(s); free.extend(s.blocks); results[s.rid] = s
    return results

<!-- block:p071 type:paragraph -->
Run on the five requests above, printing the batch and block tables after each step:
> 用上面的五个请求运行，并在每一步之后打印批次和块表：

<!-- block:c072 type:code -->
```
step  1: batch=[0, 1, 2]  free blocks= 5  tables={0: [0, 1], 1: [2], 2: [3, 4]}
step  2: batch=[0, 1, 3]  free blocks= 6  tables={0: [0, 1], 1: [2], 3: [5]}           ← 2 left, 3 joined
step  3: batch=[1, 3, 4]  free blocks= 4  tables={1: [2, 7], 3: [5, 8], 4: [6, 9]}
step  4: batch=[1, 3, 4]  free blocks= 4  tables={1: [2, 7], 3: [5, 8], 4: [6, 9]}
step  5: batch=[1, 3, 4]  free blocks= 4  tables={1: [2, 7], 3: [5, 8], 4: [6, 9]}
step  6: batch=[1, 3]  free blocks= 6  tables={1: [2, 7], 3: [5, 8]}
step  7: batch=[1]  free blocks= 7  tables={1: [2, 7, 3]}
```
> step  1: batch=[0, 1, 2]  free blocks= 5  tables={0: [0, 1], 1: [2], 2: [3, 4]}
step  2: batch=[0, 1, 3]  free blocks= 6  tables={0: [0, 1], 1: [2], 3: [5]}           ← 2 left, 3 joined
step  3: batch=[1, 3, 4]  free blocks= 4  tables={1: [2, 7], 3: [5, 8], 4: [6, 9]}
step  4: batch=[1, 3, 4]  free blocks= 4  tables={1: [2, 7], 3: [5, 8], 4: [6, 9]}
step  5: batch=[1, 3, 4]  free blocks= 4  tables={1: [2, 7], 3: [5, 8], 4: [6, 9]}
step  6: batch=[1, 3]  free blocks= 6  tables={1: [2, 7], 3: [5, 8]}
step  7: batch=[1]  free blocks= 7  tables={1: [2, 7, 3]}

<!-- block:p073 type:paragraph -->
Every request’s output matches decoding it alone. Shrink the pool to 4 blocks and you can watch preemption: a request is evicted when the blocks run out, then recomputed later, and the outputs still match. To keep the code readable, decode calls forward once per sequence. A real engine runs the whole batch in one kernel that follows each sequence’s block table, and mixes prefill and decode tokens in the same step.
> 每个请求的输出都与单独解码它时一致。把池缩小到 4 个块，你就能观察到抢占：块用完时某个请求被逐出，之后再重新计算，而输出仍然一致。为了让代码易读，解码时对每个序列分别调用一次 forward。真实引擎会在一个内核中运行整个批次，该内核沿着每个序列的块表读取，并在同一步中混合预填充和解码的 token。

<!-- block:h074 type:heading -->
#### Reading the code: a warehouse of lockers
> 读懂代码：一个储物柜仓库

<!-- block:p075 type:paragraph -->
k_pool and v_pool are the GPU memory that holds the KV cache of every request, allocated once before any request arrives. k_pool[b, :, j] is the key of one token (all heads) stored in slot j of block b; v_pool[b, :, j] is that token’s value. The two pools always use the same address, and no block belongs to any request until the block table says so.
> k_pool 和 v_pool 是存放每个请求 KV 缓存的 GPU 内存，在任何请求到达之前一次性分配。k_pool[b, :, j] 是存放在块 b 的槽位 j 中的某个 token 的键（所有头）；v_pool[b, :, j] 是该 token 的值。两个池始终使用相同的地址，在块表指明之前，没有任何块属于任何请求。

<!-- block:p076 type:paragraph -->
Think of a storage warehouse:
> 把它想象成一个仓储仓库：

<!-- block:c077 type:code -->
```
| Code | Warehouse |
|---|---|
| k_pool, v_pool | two identical buildings of lockers; locker 7 in the K building and locker 7 in the V building always belong to the same customer |
| a block (NUM_BLOCKS = 10) | one locker; 10 per building, built on opening day |
| BLOCK = 4 | each locker has 4 shelves, one token’s box per shelf |
| a token’s K and V | two boxes: the key box in the K building, the value box in the V building, same locker, same shelf |
| free | the front desk’s list of empty lockers |
| Seq | a customer (one request) |
| s.blocks (block table) | the customer’s ticket, listing their lockers in order: “1st locker #2, 2nd locker #7” |
| s.n_cached | how many boxes the customer has stored so far |
```
> | 代码 | 仓库 |
|---|---|
| k_pool, v_pool | 两栋相同的储物柜楼；K 楼的 7 号柜和 V 楼的 7 号柜始终属于同一位顾客 |
| 一个块（NUM_BLOCKS = 10） | 一个储物柜；每栋楼 10 个，开业当天就建好 |
| BLOCK = 4 | 每个储物柜有 4 层隔板，每层放一个 token 的盒子 |
| 一个 token 的 K 和 V | 两个盒子：键盒在 K 楼，值盒在 V 楼，同一个柜子、同一层隔板 |
| free | 前台记录的空储物柜列表 |
| Seq | 一位顾客（一个请求） |
| s.blocks（块表） | 顾客的票据，按顺序列出他的储物柜：“第 1 个柜子 #2，第 2 个柜子 #7” |
| s.n_cached | 顾客到目前为止存放了多少个盒子 |

<!-- block:p078 type:paragraph -->
The ticket is the key idea. A customer’s lockers can be anywhere (#2 then #7, not side by side); the ticket keeps them in order, so the customer only ever thinks “my 1st locker, my 2nd locker”.
> 票据是关键思想。一位顾客的储物柜可以在任何位置（先 #2 再 #7，并不相邻）；票据按顺序记录它们，因此顾客只需要想“我的第 1 个柜子、我的第 2 个柜子”。

<!-- block:p079 type:paragraph -->
write_kv stores boxes. Box number pos goes to ticket entry pos // BLOCK, shelf pos % BLOCK: box 5 is entry 1, shelf 1, and if the ticket says entry 1 is locker #7, it lands in locker 7, shelf 1. When all the customer’s lockers are full (pos // BLOCK == len(s.blocks)), the desk hands out the next empty locker and writes it on the ticket. A customer can waste at most the empty shelves of their last locker.
> write_kv 负责存放盒子。编号为 pos 的盒子放到票据的第 pos // BLOCK 项、第 pos % BLOCK 层隔板：5 号盒子对应第 1 项、第 1 层隔板，如果票据上第 1 项写的是 #7 号柜，它就落在 7 号柜的第 1 层。当顾客的所有储物柜都满了（pos // BLOCK == len(s.blocks)），前台会交出下一个空柜子，并把它写在票据上。一位顾客最多只会浪费他最后一个柜子里的空隔板。

<!-- block:p080 type:paragraph -->
read_kv takes everything out. Follow the ticket, open the lockers in order (k_pool[idx]), line the shelves up (reshape) and drop the empty shelves at the end ([:, :s.n_cached]). The result is exactly the contiguous [H, T, hd] cache that the simple KVCache class kept, assembled from scattered lockers. A real engine doesn’t copy the boxes out: its attention kernel reads them in place by following the ticket.
> read_kv 负责把所有东西取出来。沿着票据，按顺序打开储物柜（k_pool[idx]），把隔板排成一列（reshape），并去掉末尾的空隔板（[:, :s.n_cached]）。结果正是简单的 KVCache 类所保存的那种连续的 [H, T, hd] 缓存，只不过是从分散的储物柜中拼装出来的。真实引擎不会把盒子复制出来：它的注意力内核沿着票据，就地读取它们。

<!-- block:p081 type:paragraph -->
forward is one visit: the new tokens make their queries, their key and value boxes go into the lockers, then all of the customer’s boxes, old and new, are fetched for attention.
> forward 是一次来访：新 token 生成它们的查询，它们的键盒和值盒被放进储物柜，然后取出这位顾客所有的盒子（旧的和新的）来做注意力计算。

<!-- block:p082 type:paragraph -->
continuous_batch is the front desk:
> continuous_batch 就是前台：

<!-- block:l083 type:list_item -->
- Admit: a new customer comes in only if there is a free service window (max_running) and enough empty lockers for their prompt; they drop off all their prompt boxes at once (prefill).
> 接纳（Admit）：只有在有空闲服务窗口（max_running）、并且有足够的空储物柜容纳其提示词时，新顾客才能进来；他们一次性放下所有提示词的盒子（预填充）。

<!-- block:l084 type:list_item -->
- Decode: every customer at a window adds one new box per round.
> 解码（Decode）：每个在窗口前的顾客每轮增加一个新盒子。

<!-- block:l085 type:list_item -->
- Finish: a customer who is done hands back the ticket, and their lockers go straight onto the empty list, ready for the next customer in the very next round.
> 完成（Finish）：办完事的顾客交还票据，他的储物柜直接回到空柜列表，在紧接着的下一轮就可以给下一位顾客使用。

<!-- block:l086 type:list_item -->
- Preempt: when lockers run out, the desk asks the newest customer to leave and empties their lockers. When they come back, they rebuild their boxes from their written notes, the tokens so far. That is the recompute.
> 抢占（Preempt）：储物柜用完时，前台请最新来的顾客离开，并清空他的储物柜。他回来时，会根据自己写下的记录——到目前为止的 token——重建他的盒子。这就是重计算（recompute）。

<!-- block:p087 type:paragraph -->
The trace above reads the same way:
> 上面的运行记录也可以这样解读：

<!-- block:c088 type:code -->
```
step 1: tables={0: [0, 1], 1: [2], 2: [3, 4]}
  customer 0: 5 prompt + 1 generated = 6 boxes → lockers #0 (full) and #1 (2 of 4 shelves)
  customer 1: 2 + 1 = 3 boxes → locker #2
  customer 2: 7 + 1 = 8 boxes → lockers #3 and #4, both full
step 2: customer 2 is done; lockers #3 and #4 go back to the desk; customer 3 joins and gets #5
step 3: tables={1: [2, 7], 3: [5, 8], 4: [6, 9]}
  customer 1 filled locker #2 and was handed #7: not next to #2, and that is fine, the ticket remembers the order
```
> step 1: tables={0: [0, 1], 1: [2], 2: [3, 4]}
  customer 0: 5 prompt + 1 generated = 6 boxes → lockers #0 (full) and #1 (2 of 4 shelves)
  customer 1: 2 + 1 = 3 boxes → locker #2
  customer 2: 7 + 1 = 8 boxes → lockers #3 and #4, both full
step 2: customer 2 is done; lockers #3 and #4 go back to the desk; customer 3 joins and gets #5
step 3: tables={1: [2, 7], 3: [5, 8], 4: [6, 9]}
  customer 1 filled locker #2 and was handed #7: not next to #2, and that is fine, the ticket remembers the order

<!-- block:p089 type:paragraph -->
A real vLLM differs in scale, not idea: each layer has its own pair of buildings and all layers share one ticket; K and V usually live in one tensor shaped [2, num_blocks, block_size, kv_heads, head_dim]; lockers have 16 shelves and there are hundreds of thousands of them, sized at startup from the leftover GPU memory; and two tickets can list the same locker when customers share a prompt prefix, with a copy made only when one of them needs to write something different.
> 真实的 vLLM 与此的差别在于规模，而不在于思想：每一层有自己的一对楼，所有层共用一张票据；K 和 V 通常存放在一个形状为 [2, num_blocks, block_size, kv_heads, head_dim] 的张量中；储物柜有 16 层隔板，数量有几十万个，在启动时根据剩余的 GPU 内存确定大小；当顾客共享提示词前缀时，两张票据可以列出同一个柜子，只有当其中一位需要写入不同内容时才进行复制。

<!-- block:h090 type:heading -->
### Why vLLM sizes the cache at startup
> 为什么 vLLM 在启动时确定缓存大小

<!-- block:p091 type:paragraph -->
When vLLM starts, it measures the weights and the peak activation memory, and turns everything left under gpu_memory_utilization into KV blocks. The log reports the number of blocks and the maximum concurrency for your max_model_len. For Llama-3-8B on one H200:
> vLLM 启动时，会测量权重和激活值的峰值内存，并把 gpu_memory_utilization 之下剩下的全部内存转化为 KV 块。日志会报告块的数量，以及在你设定的 max_model_len 下的最大并发数。以单张 H200 上的 Llama-3-8B 为例：

<!-- block:c092 type:code -->
```
141 GB × 0.9 = 127 GB
− 16 GB weights − ~6 GB activations ≈ 105 GB for KV
105 GB ÷ 128 KB per token ≈ 800K tokens ≈ 200 sequences of 4K tokens at once
```
> 141 GB × 0.9 = 127 GB
− 16 GB weights − ~6 GB activations ≈ 105 GB for KV
105 GB ÷ 128 KB per token ≈ 800K tokens ≈ 200 sequences of 4K tokens at once

<!-- block:p093 type:paragraph -->
That figure is a budget for all tokens in flight across all requests, not a per-request limit. Computing it up front does three things:
> 这个数字是所有请求中所有在途 token 的预算，而不是每个请求的上限。提前计算它有三个作用：

<!-- block:l094 type:list_item -->
- One allocation. The pool is a single tensor created at startup: no allocation while serving, no fragmentation, and fixed addresses, which CUDA graphs need.
> 一次分配。池是启动时创建的单个张量：服务期间不再分配，没有碎片，地址固定，而这正是 CUDA 图（CUDA graphs）所需要的。

<!-- block:l095 type:list_item -->
- A budget for the scheduler. “Admit this request?” and “preempt someone?” are both answered by counting free blocks.
> 给调度器一个预算。“接纳这个请求吗？”和“要抢占某个请求吗？”都通过统计空闲块来回答。

<!-- block:l096 type:list_item -->
- Fail fast. If one request of max_model_len tokens can’t fit, vLLM refuses to start instead of failing in the middle of a run.
> 快速失败。如果一个长度为 max_model_len 个 token 的请求都放不下，vLLM 会拒绝启动，而不是在运行中途失败。

<!-- block:p097 type:paragraph -->
When the budget is full, new requests wait in the queue and running ones may be preempted. You control it with gpu_memory_utilization (the size of the budget), max_model_len (the most tokens one request may have), max_num_seqs (batch slots) and max_num_batched_tokens (tokens per step).
> 预算用满时，新请求在队列中等待，正在运行的请求可能被抢占。你可以通过 gpu_memory_utilization（预算大小）、max_model_len（一个请求最多可以有多少 token）、max_num_seqs（批次槽位）和 max_num_batched_tokens（每步的 token 数）来控制它。

<!-- block:h098 type:heading -->
### Offline and serving are the same engine
> 离线与在线服务是同一个引擎

<!-- block:p099 type:paragraph -->
LLM.generate(prompts) does not form a fixed batch. It adds every prompt to the engine’s waiting queue, then calls engine.step() until nothing is left (vLLM’s _run_engine). At each step the scheduler does what the toy engine above does: it admits waiting requests while there are free batch slots (max_num_seqs), token budget and KV blocks, decodes the running ones, and retires the finished ones. So it does add new sequences: pass 10,000 prompts and roughly 256 run at once; whenever one finishes, the next prompt from your list takes its place at the next step. Only at the end, once the queue is empty, does the batch just drain. That is the same continuous batching vllm serve uses; the queue is filled by your list instead of by HTTP requests.
> LLM.generate(prompts) 并不会组成一个固定的批次。它把每个提示词加入引擎的等待队列，然后不断调用 engine.step()，直到没有剩余（vLLM 的 _run_engine）。在每一步，调度器做的就是上面玩具引擎所做的事：在有空闲批次槽位（max_num_seqs）、token 预算和 KV 块时接纳等待中的请求，解码正在运行的请求，并退出已完成的请求。所以它确实会加入新序列：传入 10,000 个提示词，大约 256 个同时运行；每当一个完成，你列表中的下一个提示词就在下一步接替它的位置。只有到最后，队列清空之后，批次才会逐渐排空。这与 vllm serve 使用的是同一种连续批处理；只不过队列是由你的列表填充，而不是由 HTTP 请求填充。

<!-- block:p100 type:paragraph -->
The differences are where requests come from and what you optimize:
> 区别在于请求从哪里来，以及你优化什么：

<!-- block:l101 type:list_item -->
- Offline (a dataset, an evaluation, RL rollouts): all requests are known up front and nobody waits on any single answer. Only the total time matters, so you want maximum throughput: the biggest batch the KV cache allows.
> 离线（数据集、评测、RL 采样轨迹）：所有请求事先已知，没有人在等待某一个答案。只有总时间重要，因此你想要最大吞吐量：KV 缓存所允许的最大批次。

<!-- block:l102 type:list_item -->
- Serving: people are waiting. What matters is latency per request: time to first token (queueing plus prefill) and time per output token (the step time). You cap max_num_seqs and use chunked prefill so a long prompt doesn’t stall everyone else’s decoding, giving up some total throughput for each user’s experience.
> 在线服务：有人在等待。重要的是每个请求的延迟：首 token 时间（排队加预填充）和每个输出 token 的时间（步骤耗时）。你会限制 max_num_seqs，并使用分块预填充（chunked prefill），这样长提示词就不会拖慢其他人的解码，为此牺牲一些总吞吐量，换取每个用户的体验。

<!-- block:h103 type:heading -->
### SGLang: keep the cache, organize it as a tree
> SGLang：保留缓存，把它组织成一棵树

<!-- block:p104 type:paragraph -->
SGLang (Zheng et al., 2023) is the other major open-source engine. It shares vLLM’s foundation: continuous batching, a paged KV pool, chunked prefill, speculative decoding, tensor/data/expert parallelism. The difference is what happens to the KV cache after a request finishes.
> SGLang（Zheng 等人，2023）是另一个主要的开源引擎。它与 vLLM 共享基础：连续批处理、分页 KV 池、分块预填充、推测解码、张量/数据/专家并行。区别在于请求完成后 KV 缓存会怎样。

<!-- block:p105 type:paragraph -->
RadixAttention. vLLM’s original design freed a finished request’s blocks. SGLang keeps them, indexed by a radix tree whose edges are token sequences and whose nodes point to KV slots:
> RadixAttention。vLLM 最初的设计会释放已完成请求的块。SGLang 则保留它们，并用一棵基数树（radix tree）建立索引，树的边是 token 序列，节点指向 KV 槽位：

<!-- block:c106 type:code -->
```
                  [system prompt "You are a helpful assistant…"]      ← one copy of its KV, shared
                    /                                      \
     ["Translate to French: …"]                      ["Summarize: …"]
          /              \                                  |
   [answer A]    [follow-up turn + answer B]             [answer C]
```
>                   [system prompt "You are a helpful assistant…"]      ← one copy of its KV, shared
                    /                                      \
     ["Translate to French: …"]                      ["Summarize: …"]
          /              \                                  |
   [answer A]    [follow-up turn + answer B]             [answer C]

<!-- block:p107 type:paragraph -->
When a request arrives, the engine walks the tree to find the longest prefix it has already computed, reuses that KV, and prefills only the rest. Nodes in use by running requests are reference-counted and protected; when memory runs out, unused leaves are evicted, least recently used first. The pool is paged with a page size of 1 token by default, so a prefix can match at any length.
> 当一个请求到达时，引擎沿着树查找它已经计算过的最长前缀，复用那部分 KV，只对剩余部分做预填充。正在运行的请求所使用的节点会被引用计数并受到保护；内存耗尽时，未被使用的叶子节点会被逐出，最近最少使用的优先。池是分页的，默认页大小为 1 个 token，因此前缀可以在任意长度上匹配。

<!-- block:p108 type:paragraph -->
Today vLLM keeps finished requests’ KV too. With automatic prefix caching (on by default), a finished request’s blocks go back on the free list but keep their contents and a hash of their tokens; a later request whose prefix hashes the same reuses them, and a block is overwritten only when a new request needs the memory, least recently used first. So the remaining difference in reuse is the lookup: vLLM matches whole 16-token blocks through a hash table, SGLang matches any number of tokens through the tree.
> 如今 vLLM 也会保留已完成请求的 KV。启用自动前缀缓存（automatic prefix caching，默认开启）时，已完成请求的块会回到空闲列表，但保留其内容和其 token 的哈希；之后前缀哈希相同的请求会复用它们，只有当新请求需要内存时，块才会被覆盖，最近最少使用的优先。因此，在复用方面剩下的区别在于查找方式：vLLM 通过哈希表匹配完整的 16-token 块，SGLang 通过树匹配任意数量的 token。

<!-- block:p109 type:paragraph -->
Is keeping old KV a waste when no later request shares the prefix? Hardly. Cached entries live only in memory that no running request needs, and they are evicted the moment a new request needs space. With no sharing you gain nothing and lose a few microseconds of lookup per request, which is why both engines leave it on (vLLM --no-enable-prefix-caching and SGLang --disable-radix-cache turn it off).
> 如果之后没有请求共享前缀，保留旧的 KV 是浪费吗？几乎不是。缓存的条目只存在于没有正在运行的请求需要的内存中，一旦新请求需要空间，它们就会被逐出。没有共享时，你什么也得不到，每个请求只损失几微秒的查找时间，这就是两个引擎都默认开启它的原因（vLLM 用 --no-enable-prefix-caching、SGLang 用 --disable-radix-cache 可以关闭）。

<!-- block:p110 type:paragraph -->
Cache-aware scheduling. Optionally, SGLang picks the next request by how much of its prompt is already cached instead of by arrival time (longest prefix match, explained step by step below). The paper reports up to 6.4× the throughput of earlier systems on workloads with heavy sharing.
> 缓存感知调度。SGLang 可以选择根据请求的提示词已有多少被缓存来挑选下一个请求，而不是按到达时间（最长前缀匹配，下文逐步解释）。论文报告，在共享程度很高的工作负载上，吞吐量最高可达早期系统的 6.4 倍。

<!-- block:p111 type:paragraph -->
A frontend language. SGLang began as a way to write multi-call LLM programs (gen, select, fork, join). fork launches several continuations of the same prefix, and the runtime knows they share it.
> 一种前端语言。SGLang 最初是一种编写多次调用 LLM 的程序的方式（gen、select、fork、join）。fork 会启动同一前缀的多个延续，而运行时知道它们共享这个前缀。

<!-- block:p112 type:paragraph -->
Faster structured output. For JSON or regex constraints, a compressed finite-state machine lets the engine emit several forced tokens in one step (“jump-forward” decoding) instead of one per step.
> 更快的结构化输出。对于 JSON 或正则约束，一个压缩的有限状态机让引擎可以在一步中输出多个被强制确定的 token（“跳跃前进”解码，jump-forward decoding），而不是每步一个。

<!-- block:p113 type:paragraph -->
An overlapped scheduler. The CPU prepares the next batch while the GPU runs the current one, so scheduling overhead disappears from the step time.
> 重叠调度器。CPU 在 GPU 运行当前批次时准备下一个批次，因此调度开销从步骤耗时中消失了。

<!-- block:c114 type:code -->
```
|  | vLLM | SGLang |
|---|---|---|
| Memory | PagedAttention, 16-token blocks | paged pool, 1-token pages by default |
| Prefix reuse | automatic prefix caching: each full block is hashed by its tokens and its parent’s hash; only full blocks are reused | radix tree over tokens; any prefix length; reuse across requests is the core design |
| Scheduling | first come, first served (priorities optional) | first come, first served by default; --schedule-policy lpm picks the longest cached prefix first |
| Origin | serving engine | structured LLM programs plus a runtime |
```
> |  | vLLM | SGLang |
|---|---|---|
| 内存 | PagedAttention，16-token 块 | 分页池，默认 1-token 页 |
| 前缀复用 | 自动前缀缓存：每个完整块按其 token 及其父块的哈希进行哈希；只有完整块会被复用 | 基于 token 的基数树；任意前缀长度；跨请求复用是核心设计 |
| 调度 | 先来先服务（可选优先级） | 默认先来先服务；--schedule-policy lpm 优先选择已缓存前缀最长的请求 |
| 起源 | 服务引擎 | 结构化 LLM 程序加一个运行时 |

<!-- block:p115 type:paragraph -->
The gap has narrowed: vLLM’s prefix caching is on by default in its current engine, and both now use the same grammar libraries and attention kernels. SGLang still tends to win when many requests share prefixes: agents, multi-turn chat, few-shot prompts, tree search, and GRPO’s n samples per prompt, which is one reason RL frameworks such as slime use it for rollouts. verl supports both engines.
> 差距已经缩小：vLLM 的前缀缓存在其当前引擎中默认开启，而且两者现在使用相同的语法库和注意力内核。当许多请求共享前缀时，SGLang 仍然往往更胜一筹：智能体、多轮对话、少样本提示词、树搜索，以及 GRPO 中每个提示词的 n 个采样，这也是 slime 等 RL 框架用它来生成采样轨迹的原因之一。verl 同时支持两种引擎。

<!-- block:h116 type:heading -->
#### Longest prefix match, step by step
> 最长前缀匹配，逐步讲解

<!-- block:p117 type:paragraph -->
Both engines use continuous batching: neither runs “the first 100 requests, then the next 100”. With 1000 requests and 100 slots, the first 100 are admitted, and each time one finishes, a waiting request takes its slot at the next step. The scheduling policy only decides which waiting request takes the slot, and only matters when more requests wait than there are free slots. vLLM takes the one that arrived first. SGLang does the same by default; with --schedule-policy lpm (longest prefix match) it takes the one with the most tokens already cached.
> 两个引擎都使用连续批处理：两者都不会“先运行前 100 个请求，再运行下 100 个”。有 1000 个请求和 100 个槽位时，先接纳前 100 个，每当一个完成，一个等待中的请求就在下一步接替它的槽位。调度策略只决定由哪个等待中的请求接替槽位，而且只有在等待的请求多于空闲槽位时才有影响。vLLM 选择最先到达的那个。SGLang 默认也这样做；使用 --schedule-policy lpm（最长前缀匹配）时，它选择已缓存 token 最多的那个。

<!-- block:p118 type:paragraph -->
“Longest prefix” does not mean the longest prompt. It means the longest part of a request’s prompt whose KV is already in the tree. For each waiting request, the scheduler walks down the radix tree with the request’s tokens for as long as they agree; the number of tokens matched is the request’s match length. Suppose the tree holds:
> “最长前缀”并不是指最长的提示词。它指的是一个请求的提示词中，KV 已经在树里的最长部分。对于每个等待中的请求，调度器带着该请求的 token 沿基数树向下走，只要它们一致就继续；匹配到的 token 数就是该请求的匹配长度。假设树中存有：

<!-- block:c119 type:code -->
```
root
 └─ [system prompt A: 500 tokens]
      ├─ [few-shot examples: 300 tokens]
      │     └─ [question 7 + answer]          ← from a finished request
      └─ [question 3 + answer]
```
> root
 └─ [system prompt A: 500 tokens]
      ├─ [few-shot examples: 300 tokens]
      │     └─ [question 7 + answer]          ← from a finished request
      └─ [question 3 + answer]

<!-- block:p120 type:paragraph -->
and four requests wait, in this arrival order:
> 并且有四个请求在等待，到达顺序如下：

<!-- block:c121 type:code -->
```
| Request | Prompt | Length | Match length (already cached) |
|---|---|---|---|
| r1 | new system prompt B + question | 900 | 0 |
| r2 | A + new question | 540 | 500 (A) |
| r3 | A + few-shot + new question | 830 | 800 (A + few-shot) |
| r4 | short new prompt | 20 | 0 |
```
> | 请求 | 提示词 | 长度 | 匹配长度（已缓存） |
|---|---|---|---|
| r1 | 新系统提示词 B + 问题 | 900 | 0 |
| r2 | A + 新问题 | 540 | 500（A） |
| r3 | A + 少样本示例 + 新问题 | 830 | 800（A + 少样本示例） |
| r4 | 简短的新提示词 | 20 | 0 |

<!-- block:p122 type:paragraph -->
Sorted by match length: r3 (800), r2 (500), r1 (0), r4 (0), ties in arrival order. r1 is the longest prompt but goes third, because none of it is cached. What happens to r3 when it is admitted:
> 按匹配长度排序：r3（800）、r2（500）、r1（0）、r4（0），并列时按到达顺序。r1 是最长的提示词，却排在第三，因为它没有任何部分被缓存。r3 被接纳时会发生什么：

<!-- block:l123 type:list_item -->
- Lock the matched nodes (A and few-shot) by raising their reference counts, so they can’t be evicted while r3 runs.
> 锁定匹配到的节点（A 和少样本示例），提高它们的引用计数，这样在 r3 运行期间它们就不能被逐出。

<!-- block:l124 type:list_item -->
- Allocate KV slots only for the unmatched tail: 30 tokens, not 830.
> 只为未匹配的尾部分配 KV 槽位：30 个 token，而不是 830 个。

<!-- block:l125 type:list_item -->
- Prefill only those 30 tokens; their queries attend to the 800 cached keys and values plus their own, the same cache-plus-new-tokens attention as attn_cached above.
> 只对这 30 个 token 做预填充；它们的查询会关注 800 个已缓存的键和值，再加上它们自身，与上文 attn_cached 中“缓存加新 token”的注意力相同。

<!-- block:l126 type:list_item -->
- Decode as usual.
> 照常解码。

<!-- block:l127 type:list_item -->
- Insert r3’s new tokens into the tree as a child of the few-shot node and release the locks; its KV stays cached until evicted, least recently used first.
> 把 r3 的新 token 作为少样本示例节点的子节点插入树中，并释放锁；它的 KV 会一直缓存，直到被逐出，最近最少使用的优先。

<!-- block:p128 type:paragraph -->
r3’s prefill shrinks from 830 tokens to 30, and r2’s from 540 to 40.
> r3 的预填充从 830 个 token 缩减到 30 个，r2 的从 540 个缩减到 40 个。

<!-- block:p129 type:paragraph -->
Nobody tells SGLang which requests belong together; the grouping falls out of re-sorting at every step. Take 1000 waiting requests that use 10 system prompts, A to J, none cached yet:
> 没有人告诉 SGLang 哪些请求属于一组；这种分组是每一步重新排序自然产生的结果。假设有 1000 个等待中的请求，使用 10 个系统提示词 A 到 J，且都尚未缓存：

<!-- block:c130 type:code -->
```
step 1: every match length is 0 → admit in arrival order; one A request runs and A enters the tree
step 2: every waiting A request now matches 500 tokens, the rest 0 → the A requests jump the queue
...     A requests run back to back while A is cached; then a B request gets cached, and so on
```
> step 1: every match length is 0 → admit in arrival order; one A request runs and A enters the tree
step 2: every waiting A request now matches 500 tokens, the rest 0 → the A requests jump the queue
...     A requests run back to back while A is cached; then a B request gets cached, and so on

<!-- block:p131 type:paragraph -->
The first request of each group pays for its prefix; the rest reuse it. One refinement handles step 1: if several waiting requests share a prefix that is not cached yet, SGLang admits one of them and holds the others back for a round (“in-batch prefix caching”, for shared prefixes of 32+ tokens), so they hit the cache instead of all computing the same prefix side by side.
> 每组的第一个请求为其前缀付出代价；其余请求复用它。有一项改进处理第 1 步：如果多个等待中的请求共享一个尚未缓存的前缀，SGLang 会接纳其中一个，并让其他请求等待一轮（“批内前缀缓存”，in-batch prefix caching，适用于 32 个 token 以上的共享前缀），这样它们就能命中缓存，而不是并排地都去计算同一个前缀。

<!-- block:p132 type:paragraph -->
In pseudocode:
> 用伪代码表示：

<!-- block:c133 type:code -->
```
def pick_next(waiting, tree, free_slots, free_tokens):
    for r in waiting:
        r.match = tree.match_prefix(r.tokens)        # walk the radix tree
    waiting.sort(key=lambda r: -r.match)             # longest cached prefix first (stable: ties keep arrival order)
    batch = []
    for r in waiting:
        need = len(r.tokens) - r.match               # only the unmatched tail needs new KV
        if len(batch) < free_slots and need <= free_tokens:
            tree.lock(r.match_nodes); batch.append(r); free_tokens -= need
    return batch
```
> def pick_next(waiting, tree, free_slots, free_tokens):
    for r in waiting:
        r.match = tree.match_prefix(r.tokens)        # walk the radix tree
    waiting.sort(key=lambda r: -r.match)             # longest cached prefix first (stable: ties keep arrival order)
    batch = []
    for r in waiting:
        need = len(r.tokens) - r.match               # only the unmatched tail needs new KV
        if len(batch) < free_slots and need <= free_tokens:
            tree.lock(r.match_nodes); batch.append(r); free_tokens -= need
    return batch

<!-- block:p134 type:paragraph -->
Two costs. Matching every waiting request against the tree at every step is expensive for a long queue, so when more than 128 requests wait, SGLang switches back to first come, first served (WAITING_QUEUE_PREFIX_MATCH_MAX = 128 in schedule_policy.py). And it is less fair: a request whose prefix nothing else shares can wait longer.
> 有两个代价。每一步都把每个等待中的请求与树进行匹配，对于长队列来说代价很高，因此当等待的请求超过 128 个时，SGLang 会切回先来先服务（schedule_policy.py 中的 WAITING_QUEUE_PREFIX_MATCH_MAX = 128）。而且它不够公平：一个前缀不被其他任何请求共享的请求，可能要等更久。

<!-- block:h135 type:heading -->
### Speculative decoding
> 推测解码

<!-- block:p136 type:paragraph -->
Decode is memory-bound: one step reads every weight to produce one token per sequence. Scoring several tokens in the same pass costs barely more, because the weights are read once either way. Speculative decoding (Leviathan et al., 2022; Chen et al., 2023) uses that slack: a small, fast draft model guesses the next k tokens, and the large target model checks all k in one pass.
> 解码受内存限制：一步要读取每一个权重，才能为每个序列产生一个 token。在同一次传播中为多个 token 打分，代价几乎不会更高，因为无论哪种情况，权重都只读取一次。推测解码（speculative decoding，Leviathan 等人，2022；Chen 等人，2023）利用了这部分余量：一个小而快的草稿模型（draft model）猜测接下来的 k 个 token，大的目标模型（target model）在一次传播中检查全部 k 个。

<!-- block:p137 type:paragraph -->
Both models first prefill the prompt, each into its own KV cache: a model can only use keys and values it computed itself. Then each round goes like this:
> 两个模型首先都对提示词做预填充，各自写入自己的 KV 缓存：一个模型只能使用它自己计算出的键和值。然后每一轮如下进行：

<!-- block:i138 type:image -->
![[20261229-ai-kv-cache-internals-pagedattentio-d4e2c6_fig_002.png]]
*Speculative decoding, one round with k = 4: the draft model proposes mat, and, fell, asleep one at a time; the target model scores the last accepted token plus the 4 drafts in one pass; mat and and agree, fell does not, so the round emits mat, and, purred; KV entries for fell and asleep are cut from both caches*
> 推测解码，k = 4 的一轮：草稿模型依次提出 mat、and、fell、asleep；目标模型在一次传播中为最后一个被接受的 token 加上 4 个草稿打分；mat 和 and 一致，fell 不一致，因此这一轮输出 mat、and、purred；fell 和 asleep 的 KV 条目从两个缓存中被截掉

<!-- block:p139 type:paragraph -->
One round with k = 4. The draft model guesses four tokens, one cheap step each. The target model runs one pass over the last accepted token plus the four guesses and predicts the next token at every position. The guesses are accepted while they agree; at the first disagreement the target’s token is used instead, and everything after it is thrown away, from both the output and both KV caches.
> k = 4 的一轮。草稿模型猜测四个 token，每个只需一个廉价的步骤。目标模型对最后一个被接受的 token 加上四个猜测做一次传播，并在每个位置预测下一个 token。猜测在与预测一致时被接受；在第一个不一致处，改用目标模型的 token，其后的一切都被丢弃，包括输出中的和两个 KV 缓存中的。

<!-- block:h140 type:heading -->
#### What “scoring” is
> 什么是“打分”

<!-- block:p141 type:paragraph -->
The target model’s verification is one forward pass over k+1 tokens, [the, mat, and, fell, asleep]: k+1 queries attending causally to the target’s cache plus these tokens, exactly like a small prefill. It returns a next-token prediction at every position:
> 目标模型的验证是对 k+1 个 token [the, mat, and, fell, asleep] 的一次前向传播：k+1 个查询以因果方式关注目标模型的缓存加上这些 token，和一次小型预填充完全一样。它在每个位置返回一个下一个 token 的预测：

<!-- block:c142 type:code -->
```
position:            the     mat     and      fell     asleep
target predicts:     mat     and     purred   asleep   .
draft guessed:       mat ✓   and ✓   fell ✗
```
> position:            the     mat     and      fell     asleep
target predicts:     mat     and     purred   asleep   .
draft guessed:       mat ✓   and ✓   fell ✗

<!-- block:p143 type:paragraph -->
Output i is the target’s choice given the text plus guesses 1…i. Scoring is a left-to-right comparison: accept guesses while they equal the target’s choice, and at the first mismatch take the target’s token instead. Here one pass yields three tokens: “mat”, “and” and the correction “purred”. If all k guesses agree, the round yields k + 1 tokens: the k guesses plus a bonus token from the last position. A round never yields fewer than one token, so the output can’t be worse than decoding with the target alone, only faster.
> 输出 i 是目标模型在给定文本加上猜测 1…i 时的选择。打分是从左到右的比较：只要猜测等于目标模型的选择就接受，在第一个不匹配处改用目标模型的 token。这里一次传播产生三个 token：“mat”、“and”以及纠正后的“purred”。如果全部 k 个猜测都一致，这一轮产生 k + 1 个 token：k 个猜测加上来自最后一个位置的一个奖励 token。一轮至少产生一个 token，因此输出不可能比只用目标模型解码更差，只会更快。

<!-- block:h144 type:heading -->
#### When a token is wrong: the KV cache and the later guesses
> 当某个 token 出错时：KV 缓存与后续猜测

<!-- block:p145 type:paragraph -->
Two consequences of replacing “fell” with “purred”:
> 把 “fell” 替换为 “purred” 有两个后果：

<!-- block:l146 type:list_item -->
- The KV cache is wrong only from that position on. Attention is causal, so a position’s keys and values depend only on the tokens at or before it. The entries for “the mat and” were built on correct tokens and stay. The entries for “fell” and “asleep” were built on a wrong token and are simply cut off the end of the cache: set its length back, recompute nothing. “purred” is not in either cache yet; it is the first input of the next round, as “the” was in this one.
> KV 缓存只从那个位置开始出错。注意力是因果的，因此某个位置的键和值只依赖于该位置及之前的 token。“the mat and” 的条目是基于正确的 token 构建的，予以保留。“fell” 和 “asleep” 的条目是基于错误的 token 构建的，只需从缓存末尾截掉：把它的长度调回去，什么都不用重新计算。“purred” 还不在任何一个缓存中；它是下一轮的第一个输入，正如这一轮中的 “the” 一样。

<!-- block:l147 type:list_item -->
- Every later guess is meaningless. “asleep” was guessed after “fell”, and the target’s predictions after the mismatch were computed after “fell” too. So everything past the first mismatch is discarded, even a later guess that happens to match. The draft model then guesses again starting from “purred”.
> 之后的每个猜测都失去意义。“asleep” 是在 “fell” 之后猜出的，目标模型在不匹配之后的预测也是在 “fell” 之后计算的。因此第一个不匹配之后的一切都被丢弃，即使后面某个猜测恰好匹配也一样。然后草稿模型从 “purred” 开始重新猜测。

<!-- block:h148 type:heading -->
#### The code
> 代码

<!-- block:p149 type:paragraph -->
Two tiny models with truncatable KV caches, greedy decoding, checked against the target decoding alone. The draft is a stand-in: a copy of the target that guesses wrong about 30% of the time on purpose, which makes the accept and reject paths easy to see.
> 两个带有可截断 KV 缓存的微型模型，使用贪心解码，并与目标模型单独解码的结果对照。草稿模型是一个替身：目标模型的一个副本，被故意设置成大约 30% 的猜测是错的，这样接受和拒绝两条路径都容易看清。

<!-- block:c150 type:code -->
```
"""Greedy speculative decoding with KV caches, checked against plain greedy decoding of the big model."""
import torch, torch.nn as nn, torch.nn.functional as F
torch.manual_seed(0)
V, d = 20, 32

class TinyLM(nn.Module):
    """embedding -> 1 causal attention layer -> LM head, with a KV cache that can be cut back."""
    def __init__(s):
        super().__init__()
        s.emb, s.q, s.k, s.v, s.out = nn.Embedding(V, d), nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, V)
        s.K = s.Vc = None
    def forward(s, toks):                        # toks: the NEW tokens only -> logits for each of them
        x = 3 * s.emb(torch.tensor(toks)) + 0.05 * torch.arange(len(toks) + s.cached())[-len(toks):, None]
        k, v = s.k(x), s.v(x)
        s.K = k if s.K is None else torch.cat([s.K, k]); s.Vc = v if s.Vc is None else torch.cat([s.Vc, v])
        t, T = len(toks), len(s.K)
        mask = torch.ones(t, T, dtype=torch.bool).tril(T - t)
        return s.out(F.scaled_dot_product_attention(s.q(x)[None], s.K[None], s.Vc[None], attn_mask=mask)[0])
    def cached(s): return 0 if s.K is None else len(s.K)
    def truncate(s, n): s.K, s.Vc = s.K[:n], s.Vc[:n]   # throw away K/V of positions >= n

target = TinyLM()
draft = TinyLM(); draft.load_state_dict(target.state_dict())
# Stand-in for a small model: same weights (its own cache), but ~30% of its guesses are wrong on purpose.
rng = torch.Generator().manual_seed(1)
def draft_guess(logits):
    g = logits.argmax().item()
    return (g + 1) % V if torch.rand(1, generator=rng).item() < 0.3 else g

def greedy(model, prompt, n):                    # reference: big model alone, one token per step
    model.K = model.Vc = None; toks = list(prompt); nxt = model(toks)[-1].argmax().item()
    for _ in range(n):
        toks.append(nxt); nxt = model([nxt])[-1].argmax().item()
    return toks[len(prompt):]

def speculative(prompt, n, k=4):
    target.K = target.Vc = draft.K = draft.Vc = None
    toks = list(prompt)
    target(toks[:-1]); draft(toks[:-1])          # PREFILL both models (all but the last prompt token)
    passes = 0
    while len(toks) - len(prompt) < n:
        start = len(toks) - 1                    # position of the last accepted token (not yet in either cache)
        # 1) DRAFT: small model proposes k tokens, one at a time (cheap)
        guess, last = [], toks[-1]
        for _ in range(k):
            last = draft_guess(draft([last])[-1]); guess.append(last)
        # 2) VERIFY: big model scores [last accepted token + k guesses] in ONE forward pass
        logits = target([toks[-1]] + guess)      # k+1 queries, like a small prefill
        want = logits.argmax(-1).tolist()        # want[i] = big model's choice after (toks + guess[:i])
        passes += 1
        # 3) ACCEPT the longest agreeing prefix, then take the big model's token at the first mismatch
        a = 0
        while a < k and guess[a] == want[a]: a += 1
        new = guess[:a] + [want[a]]              # a accepted guesses + 1 token from the big model
        print(f"pass {passes}: draft {guess} | target wants {want} | accept {a} → emit {new}")
        toks += new
        # 4) ROLL BACK both caches to the accepted prefix: K/V after the mismatch were built on wrong tokens
        keep = start + 1 + a                     # last accepted token + a accepted guesses
        target.truncate(keep)
        if a == k: draft([guess[-1]])            # all accepted: the draft never fed its own last guess, add it
        draft.truncate(keep)
    return toks[len(prompt):len(prompt) + n], passes

prompt, n = [3, 1, 4, 1, 5], 16
with torch.no_grad():
    ref = greedy(target, prompt, n)
    out, passes = speculative(prompt, n)
print("same output as the big model alone:", out == ref, f"| {n} tokens in {passes} big-model passes instead of {n}")
```
> """Greedy speculative decoding with KV caches, checked against plain greedy decoding of the big model."""
import torch, torch.nn as nn, torch.nn.functional as F
torch.manual_seed(0)
V, d = 20, 32

class TinyLM(nn.Module):
    """embedding -> 1 causal attention layer -> LM head, with a KV cache that can be cut back."""
    def __init__(s):
        super().__init__()
        s.emb, s.q, s.k, s.v, s.out = nn.Embedding(V, d), nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, V)
        s.K = s.Vc = None
    def forward(s, toks):                        # toks: the NEW tokens only -> logits for each of them
        x = 3 * s.emb(torch.tensor(toks)) + 0.05 * torch.arange(len(toks) + s.cached())[-len(toks):, None]
        k, v = s.k(x), s.v(x)
        s.K = k if s.K is None else torch.cat([s.K, k]); s.Vc = v if s.Vc is None else torch.cat([s.Vc, v])
        t, T = len(toks), len(s.K)
        mask = torch.ones(t, T, dtype=torch.bool).tril(T - t)
        return s.out(F.scaled_dot_product_attention(s.q(x)[None], s.K[None], s.Vc[None], attn_mask=mask)[0])
    def cached(s): return 0 if s.K is None else len(s.K)
    def truncate(s, n): s.K, s.Vc = s.K[:n], s.Vc[:n]   # throw away K/V of positions >= n

target = TinyLM()
draft = TinyLM(); draft.load_state_dict(target.state_dict())
# Stand-in for a small model: same weights (its own cache), but ~30% of its guesses are wrong on purpose.
rng = torch.Generator().manual_seed(1)
def draft_guess(logits):
    g = logits.argmax().item()
    return (g + 1) % V if torch.rand(1, generator=rng).item() < 0.3 else g

def greedy(model, prompt, n):                    # reference: big model alone, one token per step
    model.K = model.Vc = None; toks = list(prompt); nxt = model(toks)[-1].argmax().item()
    for _ in range(n):
        toks.append(nxt); nxt = model([nxt])[-1].argmax().item()
    return toks[len(prompt):]

def speculative(prompt, n, k=4):
    target.K = target.Vc = draft.K = draft.Vc = None
    toks = list(prompt)
    target(toks[:-1]); draft(toks[:-1])          # PREFILL both models (all but the last prompt token)
    passes = 0
    while len(toks) - len(prompt) < n:
        start = len(toks) - 1                    # position of the last accepted token (not yet in either cache)
        # 1) DRAFT: small model proposes k tokens, one at a time (cheap)
        guess, last = [], toks[-1]
        for _ in range(k):
            last = draft_guess(draft([last])[-1]); guess.append(last)
        # 2) VERIFY: big model scores [last accepted token + k guesses] in ONE forward pass
        logits = target([toks[-1]] + guess)      # k+1 queries, like a small prefill
        want = logits.argmax(-1).tolist()        # want[i] = big model's choice after (toks + guess[:i])
        passes += 1
        # 3) ACCEPT the longest agreeing prefix, then take the big model's token at the first mismatch
        a = 0
        while a < k and guess[a] == want[a]: a += 1
        new = guess[:a] + [want[a]]              # a accepted guesses + 1 token from the big model
        print(f"pass {passes}: draft {guess} | target wants {want} | accept {a} → emit {new}")
        toks += new
        # 4) ROLL BACK both caches to the accepted prefix: K/V after the mismatch were built on wrong tokens
        keep = start + 1 + a                     # last accepted token + a accepted guesses
        target.truncate(keep)
        if a == k: draft([guess[-1]])            # all accepted: the draft never fed its own last guess, add it
        draft.truncate(keep)
    return toks[len(prompt):len(prompt) + n], passes

prompt, n = [3, 1, 4, 1, 5], 16
with torch.no_grad():
    ref = greedy(target, prompt, n)
    out, passes = speculative(prompt, n)
print("same output as the big model alone:", out == ref, f"| {n} tokens in {passes} big-model passes instead of {n}")

<!-- block:c151 type:code -->
```
pass 1: draft [2, 16, 13, 2] | target wants [2, 15, 13, 2, 18] | accept 1 → emit [2, 15]
pass 2: draft [3, 18, 18, 18] | target wants [2, 18, 18, 18, 18] | accept 0 → emit [2]
pass 3: draft [15, 2, 15, 2] | target wants [15, 2, 15, 2, 15] | accept 4 → emit [15, 2, 15, 2, 15]
pass 4: draft [2, 15, 2, 15] | target wants [2, 15, 2, 15, 2] | accept 4 → emit [2, 15, 2, 15, 2]
pass 5: draft [15, 2, 18, 18] | target wants [15, 2, 18, 18, 18] | accept 4 → emit [15, 2, 18, 18, 18]
same output as the big model alone: True | 16 tokens in 5 big-model passes instead of 16
```
> pass 1: draft [2, 16, 13, 2] | target wants [2, 15, 13, 2, 18] | accept 1 → emit [2, 15]
pass 2: draft [3, 18, 18, 18] | target wants [2, 18, 18, 18, 18] | accept 0 → emit [2]
pass 3: draft [15, 2, 15, 2] | target wants [15, 2, 15, 2, 15] | accept 4 → emit [15, 2, 15, 2, 15]
pass 4: draft [2, 15, 2, 15] | target wants [2, 15, 2, 15, 2] | accept 4 → emit [2, 15, 2, 15, 2]
pass 5: draft [15, 2, 18, 18] | target wants [15, 2, 18, 18, 18] | accept 4 → emit [15, 2, 18, 18, 18]
same output as the big model alone: True | 16 tokens in 5 big-model passes instead of 16

<!-- block:p152 type:paragraph -->
Pass 1 shows the point about later guesses: the draft’s third guess (13) matches the target’s third prediction, yet it is discarded, because that prediction assumed the second token was 16.
> 第 1 轮体现了关于后续猜测的那一点：草稿模型的第三个猜测（13）与目标模型的第三个预测一致，但它仍然被丢弃，因为那个预测假定第二个 token 是 16。

<!-- block:p153 type:paragraph -->
The cache bookkeeping is easy to get wrong. A first version left out the line if a == k: draft([guess[-1]]). When all k guesses are accepted, the draft model has never fed its own last guess back in, so its cache is one token short and every later guess goes wrong. The output was still correct, since the target fixes every mistake, but nearly every guess was rejected. A test with a draft identical to the target, which should accept every guess, caught it.
> 缓存的记账很容易出错。第一个版本漏掉了 if a == k: draft([guess[-1]]) 这一行。当全部 k 个猜测都被接受时，草稿模型从未把自己的最后一个猜测再输入回去，因此它的缓存少了一个 token，之后的每个猜测都会出错。输出仍然正确，因为目标模型会纠正每一个错误，但几乎每个猜测都被拒绝了。用一个与目标模型完全相同的草稿模型做测试（它本应接受每一个猜测）发现了这个问题。

<!-- block:h154 type:heading -->
#### Where the time is saved
> 时间节省在哪里

<!-- block:p155 type:paragraph -->
The target model does just as much arithmetic as before, in fact more: it computes every rejected guess and throws it away. Speculative decoding doesn’t save computation. It saves time, because a decode step’s time goes into reading the weights from memory, not into arithmetic.
> 目标模型做的算术运算和以前一样多，实际上还更多：它计算每一个被拒绝的猜测，然后把它们丢掉。推测解码节省的不是计算，而是时间，因为解码步骤的时间花在从内存读取权重上，而不是花在算术运算上。

<!-- block:p156 type:paragraph -->
One decode step for an 8B model in BF16 on an H200, batch 1:
> 在 H200 上以 BF16 运行 8B 模型的一个解码步骤，批大小为 1：

<!-- block:c157 type:code -->
```
|  | 1 token (normal decode) | 5 tokens (verify pass) |
|---|---|---|
| Read the weights (16 GB at 4.8 TB/s) | 3.3 ms | 3.3 ms, read once and used for all 5 tokens |
| Read the KV cache (1K tokens) | 0.03 ms | 0.03 ms, all 5 queries share one read |
| Compute (2 × 8B FLOPs per token, at ~989 TFLOP/s) | 0.02 ms | 0.08 ms |
| Total (real kernels) | ~4.0 ms | ~4.1 ms |
```
> |  | 1 个 token（普通解码） | 5 个 token（验证传播） |
|---|---|---|
| 读取权重（16 GB，4.8 TB/s） | 3.3 ms | 3.3 ms，读取一次，供全部 5 个 token 使用 |
| 读取 KV 缓存（1K token） | 0.03 ms | 0.03 ms，全部 5 个查询共享一次读取 |
| 计算（每个 token 2 × 8B FLOPs，约 989 TFLOP/s） | 0.02 ms | 0.08 ms |
| 总计（真实内核） | 约 4.0 ms | 约 4.1 ms |

<!-- block:p158 type:paragraph -->
The arithmetic is under 2% of the step; the GPU spends the step waiting for weights to arrive. Once a weight is loaded, multiplying it against 5 tokens instead of 1 is nearly free, and that spare capacity is what speculative decoding uses.
> 算术运算不到这一步的 2%；GPU 在这一步中一直在等待权重到来。一旦某个权重被加载，用它乘以 5 个 token 而不是 1 个几乎是免费的，推测解码利用的正是这部分闲置能力。

<!-- block:p159 type:paragraph -->
Think of a delivery truck. The cost of a trip is the drive (reading the weights), whether the truck carries 1 box or 5. Normal decoding makes one trip per box. Speculative decoding sends a scout on a scooter (the draft) to guess the next 4 boxes; the truck carries all 5 in one trip, and the wrong ones are sent back. You save trips, not boxes.
> 想象一辆送货卡车。一趟行程的成本是路程（读取权重），无论卡车载 1 个箱子还是 5 个。普通解码每个箱子跑一趟。推测解码派一个骑踏板车的侦察员（草稿模型）去猜接下来的 4 个箱子；卡车一趟载上全部 5 个，错的那些被退回。你节省的是趟数，而不是箱子。

<!-- block:p160 type:paragraph -->
Now the whole run: 100 tokens, an 8B target at ~4.0 ms per step, a 1B draft at ~0.8 ms per step (small models don’t reach full bandwidth; kernel launches dominate), k = 4 and an acceptance rate α = 0.7, which gives (1 − α⁵) / (1 − α) ≈ 2.77 tokens per round:
> 现在看整个运行过程：100 个 token，8B 目标模型每步约 4.0 ms，1B 草稿模型每步约 0.8 ms（小模型达不到满带宽；内核启动占主导），k = 4，接受率 α = 0.7，由此得到每轮 (1 − α⁵) / (1 − α) ≈ 2.77 个 token：

<!-- block:c161 type:code -->
```
target only:   |T|T|T|T|T|T|T|T|T|T| …        100 passes × 4.0 ms               = 400 ms
speculative:   |d|d|d|d|  V  |d|d|d|d|  V  | …  36 rounds × (4 × 0.8 + 4.1) ms   = 264 ms   ≈ 1.5× faster
```
> target only:   |T|T|T|T|T|T|T|T|T|T| …        100 passes × 4.0 ms               = 400 ms
speculative:   |d|d|d|d|  V  |d|d|d|d|  V  | …  36 rounds × (4 × 0.8 + 4.1) ms   = 264 ms   ≈ 1.5× faster

<!-- block:c162 type:code -->
```
|  | Target only | Speculative | Change |
|---|---|---|---|
| Target passes | 100 | 36 | −64% |
| Weight bytes read | 100 × 16 GB = 1.6 TB | 36 × 16 GB + 144 draft steps × 2.5 GB = 0.94 TB | −41% |
| Target FLOPs | 100 × 16 GFLOP = 1.6 TFLOP | 36 × 5 tokens × 16 GFLOP = 2.9 TFLOP | +80% (rejected guesses are computed, then discarded) |
| Time | 400 ms | 264 ms | −34% |
```
> |  | 仅目标模型 | 推测解码 | 变化 |
|---|---|---|---|
| 目标模型传播次数 | 100 | 36 | −64% |
| 读取的权重字节数 | 100 × 16 GB = 1.6 TB | 36 × 16 GB + 144 个草稿步骤 × 2.5 GB = 0.94 TB | −41% |
| 目标模型 FLOPs | 100 × 16 GFLOP = 1.6 TFLOP | 36 × 5 tokens × 16 GFLOP = 2.9 TFLOP | +80%（被拒绝的猜测被计算后又被丢弃） |
| 时间 | 400 ms | 264 ms | −34% |

<!-- block:p163 type:paragraph -->
The target does 80% more arithmetic, but 2.9 TFLOP takes about 3 ms on an H200, out of 264 ms. The whole saving comes from reading the 16 GB of weights 36 times instead of 100.
> 目标模型多做了 80% 的算术运算，但在 H200 上，2.9 TFLOP 大约只需 3 ms，而总时间是 264 ms。全部节省都来自把 16 GB 权重读取 36 次，而不是 100 次。

<!-- block:h164 type:heading -->
#### When it pays off
> 什么时候划算

<!-- block:c165 type:code -->
```
speedup = expected tokens per round / (k × c + 1)
c = draft step time ÷ target step time        (a verify pass ≈ 1 target step)
```
> speedup = expected tokens per round / (k × c + 1)
c = draft step time ÷ target step time        (a verify pass ≈ 1 target step)

<!-- block:c166 type:code -->
```
| Case | c | α | Speedup |
|---|---|---|---|
| 8B target, 1B draft (above) | 0.2 | 0.7 | 2.77 / 1.8 ≈ 1.5× |
| 70B target on 4 GPUs (~10 ms per step), 1B draft | 0.08 | 0.7 | 2.77 / 1.32 ≈ 2.1× |
| Same 70B, a draft that agrees more often | 0.08 | 0.85 | 3.71 / 1.32 ≈ 2.8× |
| A poor draft | 0.2 | 0.3 | 1.42 / 1.8 ≈ 0.8×, slower |
```
> | 情形 | c | α | 加速比 |
|---|---|---|---|
| 8B 目标模型，1B 草稿模型（上文） | 0.2 | 0.7 | 2.77 / 1.8 ≈ 1.5× |
| 4 张 GPU 上的 70B 目标模型（每步约 10 ms），1B 草稿模型 | 0.08 | 0.7 | 2.77 / 1.32 ≈ 2.1× |
| 同样的 70B，但草稿模型更常与之吻合 | 0.08 | 0.85 | 3.71 / 1.32 ≈ 2.8× |
| 较差的草稿模型 | 0.2 | 0.3 | 1.42 / 1.8 ≈ 0.8×，更慢 |

<!-- block:p167 type:paragraph -->
Three conditions:
> 三个条件：

<!-- block:l168 type:list_item -->
- The draft is much cheaper than the target (small c), which is why big targets gain the most.
> 草稿模型比目标模型便宜得多（c 小），这就是大目标模型获益最多的原因。

<!-- block:l169 type:list_item -->
- The draft agrees often (high α). Code, translation and copying from the prompt work well; creative text at high temperature doesn’t.
> 草稿模型经常与目标模型一致（α 高）。代码、翻译和从提示词中复制的内容效果好；高温度下的创造性文本则不然。

<!-- block:l170 type:list_item -->
- The batch is small. At batch 256 the verify pass covers 256 × 5 = 1280 tokens, the step becomes compute-bound, the extra positions stop being free, and the gain disappears. Serving engines often switch speculative decoding off under heavy load.
> 批大小小。批大小为 256 时，验证传播覆盖 256 × 5 = 1280 个 token，这一步变成受计算限制，额外的位置不再免费，收益也就消失了。服务引擎在负载很重时常常关闭推测解码。

<!-- block:p171 type:paragraph -->
These numbers are calculated from the H200’s bandwidth and peak FLOPs, like the step times earlier in the post, not measured.
> 这些数字是根据 H200 的带宽和峰值 FLOPs 计算出来的，和本文前面的步骤耗时一样，并非实测。

<!-- block:p172 type:paragraph -->
Drafts come in several kinds: a smaller model of the same family; extra prediction heads on the target itself (Medusa, EAGLE); DeepSeek-V3’s multi-token prediction module; or no model at all, matching n-grams from the prompt (“prompt lookup”), which works well when the output copies the input, as in code editing. vLLM and SGLang support these through their speculative decoding options.
> 草稿有几种类型：同一系列的较小模型；目标模型自身上的额外预测头（Medusa、EAGLE）；DeepSeek-V3 的多 token 预测模块；或者完全不用模型，而是从提示词中匹配 n-gram（“提示词查找”，prompt lookup），当输出会复制输入时效果很好，例如代码编辑。vLLM 和 SGLang 通过各自的推测解码选项支持这些方式。

<!-- block:h173 type:heading -->
#### With sampling instead of greedy
> 用采样代替贪心

<!-- block:p174 type:paragraph -->
Engines usually sample, so “equal” becomes a coin flip. With q the draft’s probability for its token x and p the target’s:
> 引擎通常使用采样，因此“相等”变成了一次抛硬币。设 q 是草稿模型对其 token x 给出的概率，p 是目标模型的概率：

<!-- block:l175 type:list_item -->
- accept x with probability min(1, p(x) / q(x));
> 以概率 min(1, p(x) / q(x)) 接受 x；

<!-- block:l176 type:list_item -->
- if rejected, sample a replacement from max(0, p − q), renormalized, and stop the round there.
> 如果被拒绝，从 max(0, p − q) 重新归一化后的分布中采样一个替代 token，并在此处结束这一轮。

<!-- block:p177 type:paragraph -->
This rule makes the output distribution exactly the target’s (Leviathan et al.; Chen et al.). Greedy is the special case in which both distributions put all their mass on one token.
> 这条规则使输出分布与目标模型的分布完全相同（Leviathan 等人；Chen 等人）。贪心是两者的分布都把全部概率质量放在一个 token 上的特例。

<!-- block:h178 type:heading -->
### Related ideas
> 相关思路

<!-- block:l179 type:list_item -->
- Chunked prefill (Sarathi-Serve): split a long prompt’s prefill into chunks and mix them into steps with ongoing decodes.
> 分块预填充（Sarathi-Serve）：把长提示词的预填充切成若干块，并与正在进行的解码混合到同一步中。

<!-- block:l180 type:list_item -->
- Prefix caching: requests with the same prefix (a system prompt, earlier chat turns, n samples of one prompt) reuse the same KV blocks; vLLM hashes full blocks, SGLang uses the radix tree above.
> 前缀缓存：具有相同前缀的请求（系统提示词、之前的对话轮次、同一提示词的 n 个采样）复用相同的 KV 块；vLLM 对完整块做哈希，SGLang 使用上文的基数树。

<!-- block:l181 type:list_item -->
- Tensor parallelism splits KV heads: each GPU stores kv_heads / t heads. With more GPUs than KV heads, heads are duplicated. MLA has no heads to split, so engines use data-parallel attention instead: each GPU holds the full cache of its own requests.
> 张量并行会拆分 KV 头：每张 GPU 存储 kv_heads / t 个头。当 GPU 数量多于 KV 头数量时，头会被复制。MLA 没有可拆分的头，因此引擎改用数据并行注意力：每张 GPU 保存自己那部分请求的完整缓存。

<!-- block:l182 type:list_item -->
- Prefill/decode disaggregation (DistServe, Splitwise): prefill on some GPUs, decode on others, and the KV cache is sent over the network in between.
> 预填充/解码分离（DistServe、Splitwise）：在一部分 GPU 上做预填充，在另一部分 GPU 上做解码，KV 缓存在两者之间通过网络传输。

<!-- block:l183 type:list_item -->
- Vision-language models: image tokens occupy the cache like text tokens, so a few images can cost as much as thousands of words.
> 视觉语言模型：图像 token 和文本 token 一样占用缓存，因此几张图像的代价可能相当于数千个词。

<!-- block:l184 type:list_item -->
- RL post-training: rollout engines share GPUs with the trainer, so their KV memory competes with training memory. Frameworks free the KV cache (and the inference weights) before each training step.
> RL 后训练：采样轨迹引擎与训练器共享 GPU，因此它们的 KV 内存会与训练内存竞争。框架会在每个训练步骤之前释放 KV 缓存（以及推理权重）。

<!-- block:h185 type:heading -->
### Cheat sheet
> 速查表

<!-- block:c186 type:code -->
```
| Idea | What it does | Why |
|---|---|---|
| KV cache | store each token’s keys and values once | decode would otherwise recompute them every step |
| Prefill | one large matmul per layer computes K and V for all prompt tokens; fills the cache | compute-bound, one big pass |
| Decode | one query per step against the cache | memory-bound: reads weights and the cache |
| Batching | many sequences share one read of the weights | throughput |
| Continuous batching | rebuild the batch every step | no slots held by finished sequences |
| PagedAttention | fixed blocks plus block tables | no fragmentation, free sharing, more sequences fit |
| Token budget | KV pool sized at startup | one allocation, scheduler budget, fail fast |
| GQA, MLA, FP8 KV | smaller bytes per token | more tokens fit |
| MLA absorption | fold W_UK into the query and W_UV into the output | decode never rebuilds full K and V |
| Speculative decoding | a cheap draft guesses k tokens, the target checks them in one pass | several tokens per memory-bound pass, same output |
| RadixAttention (SGLang) | keep finished requests’ KV in a prefix tree | reuse across requests with shared prefixes |
```
> | 思路 | 作用 | 原因 |
|---|---|---|
| KV 缓存 | 每个 token 的键和值只存储一次 | 否则解码每一步都要重新计算它们 |
| 预填充 | 每层一次大型矩阵乘法，计算所有提示词 token 的 K 和 V；填充缓存 | 受计算限制，一次大规模传播 |
| 解码 | 每步一个查询，针对缓存计算 | 受内存限制：读取权重和缓存 |
| 批处理 | 许多序列共享一次权重读取 | 吞吐量 |
| 连续批处理 | 每一步重建批次 | 已完成的序列不会占用槽位 |
| PagedAttention | 固定大小的块加块表 | 没有碎片，共享免费，能容纳更多序列 |
| token 预算 | KV 池在启动时确定大小 | 一次分配、调度器预算、快速失败 |
| GQA、MLA、FP8 KV | 每个 token 的字节数更小 | 能容纳更多 token |
| MLA 吸收 | 把 W_UK 吸收进查询，把 W_UV 吸收进输出 | 解码从不重建完整的 K 和 V |
| 推测解码 | 廉价的草稿模型猜测 k 个 token，目标模型一次传播检查它们 | 一次受内存限制的传播产生多个 token，输出相同 |
| RadixAttention（SGLang） | 把已完成请求的 KV 保留在前缀树中 | 在共享前缀的请求之间复用 |

<!-- block:h187 type:heading -->
### References
> 参考文献

<!-- block:l188 type:list_item -->
- Vaswani et al., Attention Is All You Need, 2017. arXiv:1706.03762 (https://arxiv.org/abs/1706.03762)
> Vaswani 等人，Attention Is All You Need，2017。arXiv:1706.03762 (https://arxiv.org/abs/1706.03762)

<!-- block:l189 type:list_item -->
- Shazeer, Fast Transformer Decoding: One Write-Head is All You Need (MQA), 2019. arXiv:1911.02150 (https://arxiv.org/abs/1911.02150)
> Shazeer，Fast Transformer Decoding: One Write-Head is All You Need（MQA），2019。arXiv:1911.02150 (https://arxiv.org/abs/1911.02150)

<!-- block:l190 type:list_item -->
- Ainslie et al., GQA, 2023. arXiv:2305.13245 (https://arxiv.org/abs/2305.13245)
> Ainslie 等人，GQA，2023。arXiv:2305.13245 (https://arxiv.org/abs/2305.13245)

<!-- block:l191 type:list_item -->
- Yu et al., Orca: A Distributed Serving System for Transformer-Based Generative Models, OSDI 2022. usenix.org (https://www.usenix.org/conference/osdi22/presentation/yu)
> Yu 等人，Orca: A Distributed Serving System for Transformer-Based Generative Models，OSDI 2022。usenix.org (https://www.usenix.org/conference/osdi22/presentation/yu)

<!-- block:l192 type:list_item -->
- Kwon et al., Efficient Memory Management for Large Language Model Serving with PagedAttention, 2023. arXiv:2309.06180 (https://arxiv.org/abs/2309.06180)
> Kwon 等人，Efficient Memory Management for Large Language Model Serving with PagedAttention，2023。arXiv:2309.06180 (https://arxiv.org/abs/2309.06180)

<!-- block:l193 type:list_item -->
- Agrawal et al., Sarathi-Serve, 2024. arXiv:2403.02310 (https://arxiv.org/abs/2403.02310)
> Agrawal 等人，Sarathi-Serve，2024。arXiv:2403.02310 (https://arxiv.org/abs/2403.02310)

<!-- block:l194 type:list_item -->
- Zheng et al., SGLang (RadixAttention), 2023. arXiv:2312.07104 (https://arxiv.org/abs/2312.07104)
> Zheng 等人，SGLang（RadixAttention），2023。arXiv:2312.07104 (https://arxiv.org/abs/2312.07104)

<!-- block:l195 type:list_item -->
- Leviathan et al., Fast Inference from Transformers via Speculative Decoding, 2022. arXiv:2211.17192 (https://arxiv.org/abs/2211.17192)
> Leviathan 等人，Fast Inference from Transformers via Speculative Decoding，2022。arXiv:2211.17192 (https://arxiv.org/abs/2211.17192)

<!-- block:l196 type:list_item -->
- Chen et al., Accelerating Large Language Model Decoding with Speculative Sampling, 2023. arXiv:2302.01318 (https://arxiv.org/abs/2302.01318)
> Chen 等人，Accelerating Large Language Model Decoding with Speculative Sampling，2023。arXiv:2302.01318 (https://arxiv.org/abs/2302.01318)

<!-- block:l197 type:list_item -->
- Cai et al., Medusa, 2024. arXiv:2401.10774 (https://arxiv.org/abs/2401.10774)
> Cai 等人，Medusa，2024。arXiv:2401.10774 (https://arxiv.org/abs/2401.10774)

<!-- block:l198 type:list_item -->
- Li et al., EAGLE, 2024. arXiv:2401.15077 (https://arxiv.org/abs/2401.15077)
> Li 等人，EAGLE，2024。arXiv:2401.15077 (https://arxiv.org/abs/2401.15077)

<!-- block:l199 type:list_item -->
- Zhong et al., DistServe, 2024. arXiv:2401.09670 (https://arxiv.org/abs/2401.09670)
> Zhong 等人，DistServe，2024。arXiv:2401.09670 (https://arxiv.org/abs/2401.09670)

<!-- block:l200 type:list_item -->
- Patel et al., Splitwise, 2023. arXiv:2311.18677 (https://arxiv.org/abs/2311.18677)
> Patel 等人，Splitwise，2023。arXiv:2311.18677 (https://arxiv.org/abs/2311.18677)

<!-- block:l201 type:list_item -->
- DeepSeek-AI, DeepSeek-V2 (MLA), 2024. arXiv:2405.04434 (https://arxiv.org/abs/2405.04434)
> DeepSeek-AI，DeepSeek-V2（MLA），2024。arXiv:2405.04434 (https://arxiv.org/abs/2405.04434)

## 核心术语与高价值英文表达

- **KV cache**（KV 缓存）：保存每个 token 在各注意力层中的键和值，使解码时不必重复计算先前 token。 — *"The trick is the KV cache"*
- **prefill**（预填充）：推理的第一阶段，并行处理整个提示词，一次算出所有提示词 token 的键和值并写入缓存，受计算限制。 — *"inference = prefill + decode"*
- **decode**（解码）：推理的第二阶段，每步生成一个 token，需要读取全部权重和整个 KV 缓存，受内存带宽限制。 — *"Decode is limited by memory bandwidth, not compute."*
- **continuous batching**（连续批处理）：每一步重新决定批次：已完成的序列立即离开，等待中的请求在下一步加入。 — *"decide the batch at every step, not once per batch"*
- **PagedAttention**（分页注意力（PagedAttention））：借鉴虚拟内存，把 KV 缓存分成固定大小的块，用块表把逻辑块映射到分散的物理块，减少浪费并支持共享。 — *"vLLM borrowed the idea of virtual memory."*
- **RadixAttention**（基数树注意力（RadixAttention））：SGLang 的机制：保留已完成请求的 KV，用基数树按 token 前缀索引，便于跨请求复用共享前缀。 — *"SGLang keeps them, indexed by a radix tree"*
- **speculative decoding**（推测解码）：小草稿模型先猜接下来的 k 个 token，大目标模型一次传播验证，从而在一次受内存限制的传播中产出多个 token。 — *"a small, fast draft model guesses the next k tokens"*
- **MLA absorption**（MLA 吸收）：多头潜在注意力在解码时把上投影矩阵吸收进查询和输出投影，直接在缓存的潜在向量上做注意力，无需重建完整的键和值。 — *"Absorb (what real engines do in decode)."*
