from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader

from corpus.config import load_settings
from corpus.pdf_renderer import render_bilingual_pdfs
from corpus.schema import BilingualArticle, BilingualBlock, KeyTermItem


def test_render_rm2_and_a4_vector_pdfs(tmp_path: Path):
    settings = load_settings(root_override=tmp_path)
    article = BilingualArticle(
        article_id="20261223-cogsci-why-books-dont-work-112233",
        edition_date="2026-12-23",
        track="cogsci",
        title_orig="Why books don't work",
        title_zh="为什么传统书籍难以真正促成深度记忆",
        source_platform="Andy Matuschak Essay (via X)",
        author_name="Andy Matuschak",
        author_handle="@andy_matuschak",
        original_url="https://andymatuschak.org/books/",
        canonical_url="https://andymatuschak.org/books/",
        published_at="2019-10-01",
        source_lang="en",
        word_count=1800,
        reading_minutes=8,
        why_selected_zh="从认知科学视角深度拆解被动阅读的记忆衰减机制，并提出嵌入式主动回忆媒介。",
        tldr_zh=["被动通读只能制造熟悉感错觉", "检索练习与间隔重复才是长期记忆核心", "未来媒介应把提示嵌入正文"],
        blocks=[
            BilingualBlock(id="h001", type="heading", level=2, orig="The Illusion of Competence", zh="胜任感错觉"),
            BilingualBlock(
                id="p002",
                type="paragraph",
                orig="Books are surprisingly bad at conveying knowledge that sticks in long-term memory.",
                zh="传统书籍在将知识真正沉淀为长期记忆（Long-term Memory）方面出人意料地低效。",
            ),
            BilingualBlock(
                id="q003",
                type="quote",
                orig="Reading feels like work, yet without retrieval practice it fades rapidly.",
                zh="阅读听起来很像在学习，但如果没有检索练习，记忆会迅速消退。",
            ),
        ],
        key_terms=[
            KeyTermItem(
                term_orig="Retrieval Practice",
                term_zh="检索练习",
                explanation_zh="主动从记忆中提取知识而非反复重读的学习策略。",
                example_orig="without retrieval practice it fades rapidly",
            )
        ],
    )

    rm2_pdf, a4_pdf = render_bilingual_pdfs(article, settings, tmp_path / "out", copy_to_vault=True)
    assert rm2_pdf.exists() and rm2_pdf.stat().st_size > 5000
    assert a4_pdf.exists() and a4_pdf.stat().st_size > 5000

    # Check rM2 PDF dimensions: 157mm x 209mm => ~445.04pt x 592.44pt
    rm2_reader = PdfReader(str(rm2_pdf))
    assert len(rm2_reader.pages) >= 1
    box_rm2 = rm2_reader.pages[0].mediabox
    assert abs(float(box_rm2.width) - 445.04) < 6.0
    assert abs(float(box_rm2.height) - 592.44) < 6.0
    rm2_text = "\n".join(p.extract_text() or "" for p in rm2_reader.pages)
    assert "Why books don't work" in rm2_text
    assert "Retrieval Practice" in rm2_text

    # Check A4 PDF dimensions: 210mm x 297mm => ~595.28pt x 841.89pt
    a4_reader = PdfReader(str(a4_pdf))
    box_a4 = a4_reader.pages[0].mediabox
    assert abs(float(box_a4.width) - 595.28) < 6.0
    assert abs(float(box_a4.height) - 841.89) < 6.0
    a4_text = "\n".join(p.extract_text() or "" for p in a4_reader.pages)
    assert "Why books don't work" in a4_text
