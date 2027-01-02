---
type: moc
title: 00_语料库总入口_MOC
tags:
- moc
- bilingual-corpus
---

# 00 · InkCorpus 海外高质量双语语料库总控台 (MOC)

> [!summary] 语料库实时状态
> - **已入库精读长文**：**24** 篇（AI / Agent 工程 `12` 篇 ｜ 认知 / 教育 / 硬件交互 `12` 篇）
> - **reMarkable 2 同步**：已同步 `0` 篇 ｜ 待推队列 `24` 篇
> - **沉淀术语与地道表达**：**150** 条 → [[00_术语总索引]]
> - **落选高分候选池**：共 `38` 篇（可在 `01_Inbox_每日投递与待审/` 中勾选 `[x]` 一键补抓）

## 常用本地命令

```bash
corpus ingest          # 扫描 Obsidian Inbox（含 Grok Bot 投递与 [x] 勾选候选）并全链路构建
corpus sync-rm2        # 自动探测 Wi-Fi / USB 将待推 PDF 安全同步至 reMarkable 2
corpus serve           # 启动本地双语阅读 Web 站 (http://127.0.0.1:8765)
corpus build-site      # 导出纯静态站点到 site_dist/（用于 Cloudflare Pages / GitHub Pages）
```

## 精选双语语料总览

| 日期 | 赛道 | 双语精读笔记 | 知乎专栏稿 | rM2 PDF | rM2 状态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2027-01-02 | 认知 | [[2027-01-02_认知_ai-gave-my-adhd-brain-wings-now-i-m]] | [[2027-01-02_认知_ai-gave-my-adhd-brain-wings-now-i-m_知乎稿]] | [[20270102-cogsci-ai-gave-my-adhd-brain-wings-now-32d642-rm2.pdf]] | ⏳ 待同步 |
| 2027-01-02 | AI | [[2027-01-02_AI_how-to-build-your-own-software-facto]] | [[2027-01-02_AI_how-to-build-your-own-software-facto_知乎稿]] | [[20270102-ai-how-to-build-your-own-software-f-347cf7-rm2.pdf]] | ⏳ 待同步 |
| 2027-01-01 | 认知 | [[2027-01-01_认知_navigating-ai-s-bitter-lesson-for-hu]] | [[2027-01-01_认知_navigating-ai-s-bitter-lesson-for-hu_知乎稿]] | [[20270101-cogsci-navigating-ai-s-bitter-lesson-fo-ff505a-rm2.pdf]] | ⏳ 待同步 |
| 2027-01-01 | AI | [[2027-01-01_AI_open-factory-spec-the-open-format-fo]] | [[2027-01-01_AI_open-factory-spec-the-open-format-fo_知乎稿]] | [[20270101-ai-open-factory-spec-the-open-forma-86c09c-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-31 | 认知 | [[2026-12-31_认知_this-is-how-i-d-learn-all-of-compute]] | [[2026-12-31_认知_this-is-how-i-d-learn-all-of-compute_知乎稿]] | [[20261231-cogsci-this-is-how-i-d-learn-all-of-com-ca891e-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-31 | AI | [[2026-12-31_AI_the-hidden-cost-of-agentic-loops]] | [[2026-12-31_AI_the-hidden-cost-of-agentic-loops_知乎稿]] | [[20261231-ai-the-hidden-cost-of-agentic-loops-544dc1-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-30 | 认知 | [[2026-12-30_认知_is-ai-bad-at-design-or-are-you-tryin]] | [[2026-12-30_认知_is-ai-bad-at-design-or-are-you-tryin_知乎稿]] | [[20261230-cogsci-is-ai-bad-at-design-or-are-you-t-b70ea6-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-30 | AI | [[2026-12-30_AI_the-harness-of-a-persistent-agent-ar]] | [[2026-12-30_AI_the-harness-of-a-persistent-agent-ar_知乎稿]] | [[20261230-ai-the-harness-of-a-persistent-agen-9ff6c7-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-29 | 认知 | [[2026-12-29_认知_how-to-use-ai-to-design-a-liquid-gla]] | [[2026-12-29_认知_how-to-use-ai-to-design-a-liquid-gla_知乎稿]] | [[20261229-cogsci-how-to-use-ai-to-design-a-liquid-39ccc1-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-29 | AI | [[2026-12-29_AI_kv-cache-internals-pagedattention-ra]] | [[2026-12-29_AI_kv-cache-internals-pagedattention-ra_知乎稿]] | [[20261229-ai-kv-cache-internals-pagedattentio-d4e2c6-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-28 | 认知 | [[2026-12-28_认知_this-is-the-way-to-create-a-second-b]] | [[2026-12-28_认知_this-is-the-way-to-create-a-second-b_知乎稿]] | [[20261228-cogsci-this-is-the-way-to-create-a-seco-5d4cbc-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-28 | AI | [[2026-12-28_AI_endings-and-beginnings]] | [[2026-12-28_AI_endings-and-beginnings_知乎稿]] | [[20261228-ai-endings-and-beginnings-eff5df-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-27 | 认知 | [[2026-12-27_认知_from-design-systems-to-design-intell]] | [[2026-12-27_认知_from-design-systems-to-design-intell_知乎稿]] | [[20261227-cogsci-from-design-systems-to-design-in-63c65c-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-27 | AI | [[2026-12-27_AI_the-whole-design-of-a-persistent-age]] | [[2026-12-27_AI_the-whole-design-of-a-persistent-age_知乎稿]] | [[20261227-ai-the-whole-design-of-a-persistent-0bde6d-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-26 | 认知 | [[2026-12-26_认知_product-design-in-2027]] | [[2026-12-26_认知_product-design-in-2027_知乎稿]] | [[20261226-cogsci-product-design-in-2027-8b77fa-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-26 | AI | [[2026-12-26_AI_designing-an-agent-you-can-evaluate]] | [[2026-12-26_AI_designing-an-agent-you-can-evaluate_知乎稿]] | [[20261226-ai-designing-an-agent-you-can-evalu-aed8f6-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-25 | 认知 | [[2026-12-25_认知_how-to-learn-anything-with-ai-in-1-d]] | [[2026-12-25_认知_how-to-learn-anything-with-ai-in-1-d_知乎稿]] | [[20261225-cogsci-how-to-learn-anything-with-ai-in-60b77d-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-25 | AI | [[2026-12-25_AI_a-sonnet-for-another-machine]] | [[2026-12-25_AI_a-sonnet-for-another-machine_知乎稿]] | [[20261225-ai-a-sonnet-for-another-machine-11af01-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-24 | 认知 | [[2026-12-24_认知_you-don-t-need-another-ai-tool-you-n]] | [[2026-12-24_认知_you-don-t-need-another-ai-tool-you-n_知乎稿]] | [[20261224-cogsci-you-don-t-need-another-ai-tool-y-7347bb-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-24 | AI | [[2026-12-24_AI_we-are-entering-the-software-singula]] | [[2026-12-24_AI_we-are-entering-the-software-singula_知乎稿]] | [[20261224-ai-we-are-entering-the-software-sin-e5f811-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-23 | 认知 | [[2026-12-23_认知_timeful-texts]] | [[2026-12-23_认知_timeful-texts_知乎稿]] | [[20261223-cogsci-timeful-texts-4ef87e-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-23 | AI | [[2026-12-23_AI_how-agents-are-transforming-work]] | [[2026-12-23_AI_how-agents-are-transforming-work_知乎稿]] | [[20261223-ai-how-agents-are-transforming-work-2b6976-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-23 | 认知 | [[2026-12-23_认知_why-books-don-t-work]] | [[2026-12-23_认知_why-books-don-t-work_知乎稿]] | [[20261223-cogsci-why-books-don-t-work-8322e0-rm2.pdf]] | ⏳ 待同步 |
| 2026-12-23 | AI | [[2026-12-23_AI_building-effective-ai-agents]] | [[2026-12-23_AI_building-effective-ai-agents_知乎稿]] | [[20261223-ai-building-effective-ai-agents-7d24e5-rm2.pdf]] | ⏳ 待同步 |
