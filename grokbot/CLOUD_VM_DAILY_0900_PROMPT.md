# Grok Bot 云端虚拟机 (Box) · 每天 09:00 全自动更新配置指南

本方案将 **搜 X + 抓外链全文 + 双语精译 + 产双版 PDF + 发布 `https://slowcorpus.com`** 全部交由 **Grok Bot 美区云端虚拟机** 无人值守完成（哪怕你的 MacBook 合盖关机，每天 09:03 手机打开 `https://slowcorpus.com` 也已更新完毕），Mac 开盖后由本地 `launchd` 自动 `git pull` 更新 Obsidian 并静默推上 reMarkable 2！

---

## 一次性准备（2 分钟）

1. **给 Grok Bot 授权写入你的私有仓库 `AndysunGuffy/slowcorpus`**（二选一）：
   - **方式 1（推荐）**：在 GitHub 打开 [Fine-grained Personal Access Tokens](https://github.com/settings/personal-access-tokens/new) → **Repository access** 仅选 `Only select repositories` → 勾选 **`AndysunGuffy/slowcorpus`** → **Repository permissions** 将 `Contents` 设为 `Read and write` → 生成 Token，保存到 Grok Bot 的环境变量 / Secrets，命名为 **`GITHUB_TOKEN`**。
   - **方式 2**：直接在 Grok Bot 设置里连接 GitHub Integration 并勾选授权 `AndysunGuffy/slowcorpus`。
2. 在 `/Applications/Grok Bot.app` 中新建一个 **定时任务（Scheduled Automation）**：
   - **触发时间**：每天 **`09:00`（Asia/Shanghai / UTC+8）**
   - **任务指令**：直接复制下方分隔线内的完整 Prompt 粘贴进去即可！

---

你现在是 **SlowCorpus (`slowcorpus.com`)** 的每日首席海外语料策展与双语精译助手，请直接在你的云端 Linux 虚拟机内执行今日任务（**无需连接或操作我的本地 Mac 电脑**）：

### 第 1 步：拉取最新仓库并读取防重清单
在云端虚拟机终端执行：
```bash
REPO_DIR="/tmp/slowcorpus"
if [ -n "${GITHUB_TOKEN:-}" ]; then
  REPO_URL="https://x-access-token:${GITHUB_TOKEN}@github.com/AndysunGuffy/slowcorpus.git"
else
  REPO_URL="https://github.com/AndysunGuffy/slowcorpus.git"
fi
if [ -d "$REPO_DIR/.git" ]; then
  cd "$REPO_DIR" && git pull --rebase origin main
else
  git clone "$REPO_URL" "$REPO_DIR" && cd "$REPO_DIR"
fi
cat data/seen_urls.txt 2>/dev/null || true
```

### 第 2 步：搜索 X 并执行三步漏斗选优（每赛道严格选出唯一 Top 1 + 2 篇候选）
- **赛道 `ai`**：AI / 大模型 / Agent 架构、上下文工程、评测与软件工程深度实战长文。
- **赛道 `cogsci`**：认知科学、学习科学、教育科技、电子墨水屏/新型硬件与交互设计、思维工具深度长文。
- **硬规则**：
  1. 跳过 `data/seen_urls.txt` 中所有已出现过的 URL；
  2. 优先检索过去 **24 小时** 内 X 上高书签赞比的长文（X Articles、≥6 条深度 Thread、或推文分享的独立博客/Substack 长文，有效正文 **≥ 1,000 词**）；若某赛道 24h 内无达标长文，自动放宽至过去 **7 天** 未读高口碑长文补位；
  3. 剔除短新闻、融资/发布通稿、营销工具盘点水帖；
  4. 最终每赛道选出 **唯一第 1 名 (`winners`)** + **2 篇落选高分候选 (`runner_ups`)**。

### 第 3 步：直接拉取全文并完成忠实逐段双语精译
利用云端虚拟机美区网络直接读取 2 篇胜出长文的完整原文，生成完整双语 JSON 写入：
`/tmp/slowcorpus/corpus_vault/01_Inbox_每日投递与待审/<今天日期 YYYY-MM-DD>/daily_selection.json`

JSON 必须严格包含以下完整字段（由于你已直接完成全文翻译，请将 `needs_fulltext_fetch` 设为 `false`，确保每段英文都有忠实精译、专业术语首次出现保留英文括注、代码块原样保留）：
```json
{
  "edition_date": "YYYY-MM-DD",
  "winners": [
    {
      "track": "ai",
      "title_orig": "Original English Title",
      "title_zh": "信达雅的中文标题",
      "source_platform": "Blog / Substack / X Article (via X)",
      "author_name": "Author Name",
      "author_handle": "@handle",
      "original_url": "https://x.com/...",
      "canonical_url": "https://...",
      "published_at": "YYYY-MM-DD",
      "source_lang": "en",
      "engagement": {"likes": 1200, "bookmarks": 1500, "reposts": 300},
      "why_selected_zh": "100字以内说明为何它是今日该赛道唯一 Top 1",
      "tldr_zh": ["核心洞察1", "核心洞察2", "核心洞察3"],
      "key_terms": [
        {
          "term_orig": "Core Term",
          "term_zh": "中文译名",
          "explanation_zh": "结合语境的一句话精炼解释",
          "example_orig": "原文简短短语"
        }
      ],
      "needs_fulltext_fetch": false,
      "blocks": [
        {"id": "h001", "type": "heading", "level": 2, "orig": "...", "zh": "..."},
        {"id": "p002", "type": "paragraph", "orig": "...", "zh": "...", "is_highlight": true},
        {"id": "i003", "type": "image", "image_url": "https://...（若有架构图/插图请保留完整图片URL）", "orig": "Original figure caption", "zh": "中文图注"},
        {"id": "t004", "type": "table", "orig": "| Col 1 | Col 2 |\n|---|---|\n| Val 1 | Val 2 |", "zh": "| 列 1 | 列 2 |\n|---|---|\n| 值 1 | 值 2 |"}
      ]
    }
  ],
  "runner_ups": [
    {
      "edition_date": "YYYY-MM-DD",
      "track": "ai",
      "title": "Runner-up Title",
      "source_platform": "Blog (via X)",
      "author_name": "Author",
      "author_handle": "@handle",
      "original_url": "https://x.com/...",
      "canonical_url": "https://...",
      "published_at": "YYYY-MM-DD",
      "reason_short_zh": "一句话看点"
    }
  ]
}
```

### 第 4 步：一键构建 Obsidian 笔记、双版 PDF 并发布至 `slowcorpus.com`
在 `/tmp/slowcorpus` 执行：
```bash
bash scripts/cloud_vm_publish.sh
```
执行完成后，向我简短汇报今日 2 篇胜出文章的中英文标题、入选理由以及 `https://slowcorpus.com` 发布结果即可。
