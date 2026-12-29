from __future__ import annotations

import html as html_lib

from corpus.schema import BilingualArticle, ZhihuDraft
from corpus.tables import parse_markdown_table


def compose_zhihu_draft(
    article: BilingualArticle,
    *,
    title_candidates: list[str] | None = None,
    lead_in_zh: str | None = None,
) -> ZhihuDraft:
    """Compose a Zhihu-column-ready Markdown and clean semantic rich HTML draft."""
    base_title = article.title_zh or article.title_orig
    titles = list(title_candidates or [])
    if not titles:
        titles = [
            f"【海外深度精读】{base_title}",
            f"{base_title}：来自 {article.author_name} 的一手长文拆解",
            f"为什么这篇关于「{article.track_short}」的长文值得精读？——《{base_title}》全译与评注",
        ]

    lead = (lead_in_zh or "").strip()
    if not lead:
        lead = (
            f"今天精选一篇来自 {article.source_platform}、作者 {article.author_name} 的深度长文《{article.title_orig}》。"
            f"{article.why_selected_zh}"
        )

    # Ensure at least 2-3 highlight blocks exist for bilingual quote blocks
    highlight_ids = {b.id for b in article.blocks if b.is_highlight or b.type == "quote"}
    if not highlight_ids:
        long_paras = [b for b in article.blocks if b.type == "paragraph" and len(b.orig) > 120]
        for b in long_paras[:3]:
            highlight_ids.add(b.id)

    md_lines: list[str] = [
        f"# {titles[0]}",
        "",
        "### 备选标题",
    ]
    for i, t in enumerate(titles, 1):
        md_lines.append(f"{i}. {t}")

    md_lines.extend(["", "---", "", "## 导语：为什么今天必读这篇", "", lead, ""])
    if article.tldr_zh:
        md_lines.append("## 三条核心洞察 (TL;DR)")
        md_lines.append("")
        for item in article.tldr_zh:
            md_lines.append(f"- {item}")
        md_lines.append("")

    md_lines.extend(["---", "", "## 全文深度精读", ""])

    html_parts: list[str] = [
        f"<h2>导语：为什么今天必读这篇</h2>",
        f"<p>{html_lib.escape(lead)}</p>",
    ]
    if article.tldr_zh:
        html_parts.append("<h2>三条核心洞察 (TL;DR)</h2>")
        html_parts.append("<ul>" + "".join(f"<li>{html_lib.escape(x)}</li>" for x in article.tldr_zh) + "</ul>")
    html_parts.append("<hr>")
    html_parts.append("<h2>全文深度精读</h2>")

    in_list = False
    for b in article.blocks:
        if b.type != "list_item" and in_list:
            html_parts.append("</ul>")
            in_list = False

        if b.type == "image":
            if b.image_asset:
                pub_url = f"https://slowcorpus.com/images/{article.article_id}/{b.image_asset}"
                cap = (b.zh or b.orig or "原文架构图").strip()
                md_lines.append(f"![{cap}]({pub_url})")
                if cap:
                    md_lines.append(f"*图：{cap}*")
                md_lines.append("")
                html_parts.append(
                    f'<figure><img src="{html_lib.escape(pub_url)}" alt="{html_lib.escape(cap)}" />'
                    f"<figcaption>{html_lib.escape(cap)}</figcaption></figure>"
                )
            continue

        zh_text = (b.zh or b.orig).strip()
        parsed_tbl = parse_markdown_table(b.zh or "") or parse_markdown_table(b.orig) if (
            b.type in ("table", "code", "paragraph")
        ) else None
        if parsed_tbl is not None:
            md_lines.append(zh_text if parse_markdown_table(zh_text) else b.orig)
            md_lines.append("")
            # Zhihu editor rejects HTML <table>; render structured bullet rows instead
            html_parts.append("<ul>")
            for row in parsed_tbl.rows:
                segments: list[str] = []
                for idx, cell in enumerate(row):
                    if not cell:
                        continue
                    hdr = parsed_tbl.headers[idx] if idx < len(parsed_tbl.headers) else ""
                    if hdr:
                        segments.append(f"<b>{html_lib.escape(hdr)}：</b>{html_lib.escape(cell)}")
                    else:
                        segments.append(f"<b>{html_lib.escape(cell)}</b>")
                if segments:
                    html_parts.append(f"<li>{' ｜ '.join(segments)}</li>")
            html_parts.append("</ul>")
            continue

        if b.type == "heading":
            lvl = 2 if (b.level or 2) <= 2 else 3
            md_lines.append(f"{'#' * lvl} {zh_text}")
            md_lines.append("")
            html_parts.append(f"<h{lvl}>{html_lib.escape(zh_text)}</h{lvl}>")
        elif b.type == "code":
            lang = b.code_lang or ""
            md_lines.append(f"```{lang}\n{b.orig}\n```")
            if b.zh:
                md_lines.append(f"*{b.zh}*")
            md_lines.append("")
            html_parts.append(f"<pre><code>{html_lib.escape(b.orig)}</code></pre>")
            if b.zh:
                html_parts.append(f"<p><i>{html_lib.escape(b.zh)}</i></p>")
        elif b.type == "list_item":
            md_lines.append(f"- {zh_text}")
            if not in_list:
                html_parts.append("<ul>")
                in_list = True
            html_parts.append(f"<li>{html_lib.escape(zh_text)}</li>")
        elif b.type == "quote":
            md_lines.append(f"> {zh_text}")
            md_lines.append(f"> ")
            md_lines.append(f"> **原文：** *{b.orig}*")
            md_lines.append("")
            html_parts.append(
                f"<blockquote><p>{html_lib.escape(zh_text)}</p>"
                f"<p><b>原文：</b><i>{html_lib.escape(b.orig)}</i></p></blockquote>"
            )
        else:
            md_lines.append(zh_text)
            md_lines.append("")
            html_parts.append(f"<p>{html_lib.escape(zh_text)}</p>")
            if b.id in highlight_ids and b.orig != zh_text:
                md_lines.append(f"> **原文金句：** {b.orig}")
                md_lines.append("")
                html_parts.append(f"<blockquote><b>原文金句：</b>{html_lib.escape(b.orig)}</blockquote>")

    if in_list:
        html_parts.append("</ul>")

    if article.key_terms:
        md_lines.extend(["---", "", "## 核心术语与高价值英文表达速查", ""])
        html_parts.append("<hr>")
        html_parts.append("<h2>核心术语与高价值英文表达速查</h2>")
        html_parts.append("<ul>")
        for kt in article.key_terms:
            md_lines.append(f"- **{kt.term_orig}（{kt.term_zh}）**：{kt.explanation_zh}")
            html_parts.append(
                f"<li><b>{html_lib.escape(kt.term_orig)}（{html_lib.escape(kt.term_zh)}）</b>："
                f"{html_lib.escape(kt.explanation_zh)}</li>"
            )
        html_parts.append("</ul>")
        md_lines.append("")

    handle_str = f" ({article.author_handle})" if article.author_handle else ""
    md_lines.extend(
        [
            "---",
            "",
            "## 原文出处与版权声明",
            "",
            f"- **原文标题**：{article.title_orig}",
            f"- **原作者**：{article.author_name}{handle_str}",
            f"- **来源平台**：{article.source_platform} ｜ **发布时间**：{article.published_at or '见原文'}",
            f"- **原文直达链接**：{article.canonical_url}",
            "- **声明**：本文为个人学习与双语精读笔记编译整理，观点与版权归原作者所有，强烈推荐点击原文链接支持作者。",
        ]
    )
    html_parts.extend(
        [
            "<hr>",
            "<h2>原文出处与版权声明</h2>",
            "<ul>",
            f"<li><b>原文标题：</b>{html_lib.escape(article.title_orig)}</li>",
            f"<li><b>原作者：</b>{html_lib.escape(article.author_name + handle_str)}</li>",
            f"<li><b>来源平台：</b>{html_lib.escape(article.source_platform)} ｜ <b>发布时间：</b>{html_lib.escape(article.published_at or '见原文')}</li>",
            f"<li><b>原文直达链接：</b><a href=\"{html_lib.escape(article.canonical_url)}\">{html_lib.escape(article.canonical_url)}</a></li>",
            "<li><b>声明：</b>本文为个人学习与双语精读笔记编译整理，观点与版权归原作者所有，欢迎阅读英文原版支持作者。</li>",
            "</ul>",
        ]
    )

    return ZhihuDraft(
        title_candidates=titles,
        lead_in_zh=lead,
        markdown="\n".join(md_lines).strip() + "\n",
        rich_html="\n".join(html_parts),
    )
