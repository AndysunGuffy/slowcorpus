#let d = json("article.json")

#let font_en = ("Charter", "Georgia", "LXGW WenKai", "Songti SC", "PingFang SC")
#let font_zh = ("LXGW WenKai", "Songti SC", "PingFang SC", "Charter")
#let font_mono = ("Menlo", "LXGW WenKai", "PingFang SC")

#set page(
  width: 157mm,
  height: 209mm,
  margin: (top: 11mm, right: 16mm, bottom: 14mm, left: 11mm),
  fill: white,
  footer: [
    #set text(font: font_zh, size: 7.2pt, fill: rgb("#444444"))
    #grid(
      columns: (1fr, auto),
      align: (left, right),
      [SlowCorpus · #d.edition_date · #d.track_short],
      context counter(page).display("1 / 1", both: true),
    )
  ],
)

#set par(justify: false, leading: 0.62em)
#set text(font: font_en, size: 10.8pt, fill: black)

// Cover Header
#block(
  width: 100%,
  stroke: (top: 2pt + black, bottom: 1pt + black),
  inset: (top: 7pt, bottom: 8pt),
  below: 9pt,
)[
  #grid(
    columns: if d.has_qr { (1fr, 58pt) } else { (1fr,) },
    column-gutter: 8pt,
    align: (left, center),
    [
      #box(
        stroke: 0.8pt + black,
        inset: (x: 5pt, y: 2pt),
      )[
        #text(font: font_zh, size: 7.6pt, weight: "bold")[#d.edition_date · #d.track_label]
      ]
      #v(4pt)
      #text(font: font_zh, size: 14.8pt, weight: "bold", fill: black)[#d.title_zh]
      #v(2pt)
      #text(font: font_en, size: 10.8pt, weight: "semibold", fill: rgb("#222222"))[#d.title_orig]
      #v(5pt)
      #set text(font: font_zh, size: 8pt, fill: rgb("#222222"))
      *来源：* #d.source_platform ｜ *作者：* #d.author_display \
      *发布：* #d.published_at ｜ *语种：* #d.lang_pair ｜ 约 #d.word_count 词 · #d.reading_minutes 分钟 \
      #text(font: font_mono, size: 6.8pt, fill: rgb("#333333"))[#d.canonical_url]
    ],
    ..if d.has_qr {
      (
        block(
          stroke: 0.7pt + black,
          inset: 3pt,
        )[
          #image("qr.png", width: 50pt)
          #v(1pt)
          #text(font: font_zh, size: 6.6pt)[扫码看原文]
        ],
      )
    } else {
      ()
    },
  )
]

// Why Selected & TL;DR Box
#block(
  width: 100%,
  stroke: 0.8pt + black,
  inset: (x: 8pt, y: 7pt),
  below: 11pt,
  breakable: false,
)[
  #text(font: font_zh, size: 8.2pt, weight: "bold")[今日入选理由 · WHY THIS ONE TODAY]
  #v(2pt)
  #par(leading: 0.65em)[#text(font: font_zh, size: 9pt, fill: rgb("#111111"))[#d.why_selected_zh]]
  #if d.tldr_zh.len() > 0 [
    #v(5pt)
    #text(font: font_zh, size: 8.2pt, weight: "bold")[核心洞察 · TL;DR]
    #v(2pt)
    #for item in d.tldr_zh [
      #par(leading: 0.6em, hanging-indent: 8pt)[#text(font: font_zh, size: 8.8pt)[• #item]]
    ]
  ]
]

// Main Bilingual Alternating Body
#for b in d.blocks [
  #if b.type == "heading" [
    #v(5pt)
    #block(
      width: 100%,
      stroke: (bottom: 0.6pt + rgb("#444444")),
      inset: (bottom: 3pt),
      above: 6pt,
      below: 6pt,
      breakable: false,
    )[
      #text(font: font_en, size: 11.8pt, weight: "bold", fill: black)[#b.orig]
      #if b.zh != "" [
        #v(2pt)
        #text(font: font_zh, size: 10.6pt, weight: "bold", fill: rgb("#1f1f1f"))[#b.zh]
      ]
    ]
  ] else if b.type == "image" and b.image_rel != "" [
    #block(
      width: 100%,
      stroke: 0.6pt + rgb("#888888"),
      inset: 6pt,
      below: 10pt,
      breakable: false,
    )[
      #align(center)[
        #if b.image_tall [
          #image(b.image_rel, height: 105mm, fit: "contain")
        ] else [
          #image(b.image_rel, width: 95%)
        ]
      ]
      #if b.orig != "" or b.zh != "" [
        #v(4pt)
        #if b.orig != "" [
          #align(center)[#text(font: font_en, size: 8.4pt, style: "italic", fill: rgb("#333333"))[#b.orig]]
        ]
        #if b.zh != "" [
          #v(1.5pt)
          #align(center)[#text(font: font_zh, size: 8.6pt, fill: rgb("#1f1f1f"))[图注：#b.zh]]
        ]
      ]
    ]
  ] else if b.is_table [
    #block(width: 100%, below: 10pt)[
      #table(
        columns: (1fr,) * b.table_cols,
        stroke: (x: none, y: 0.45pt + rgb("#888888")),
        inset: (x: 4pt, y: 4.5pt),
        table.header(
          ..b.table_headers.map(h => [
            #text(font: font_en, size: 8pt, weight: "bold", fill: black)[#h.en]
            #if h.zh != "" [
              \ #text(font: font_zh, size: 7.6pt, weight: "bold", fill: rgb("#333333"))[#h.zh]
            ]
          ])
        ),
        ..b.table_rows.flatten().map(c => [
          #text(font: font_en, size: 7.8pt, fill: black)[#c.en]
          #if c.zh != "" [
            \ #text(font: font_zh, size: 7.6pt, fill: rgb("#2b2b2b"))[#c.zh]
          ]
        ])
      )
    ]
  ] else if b.type == "code" [
    #block(
      width: 100%,
      stroke: 0.7pt + rgb("#333333"),
      inset: 6pt,
      below: 8pt,
    )[
      #set text(font: font_mono, size: 7.8pt, fill: black)
      #raw(b.orig, block: true)
      #if b.zh != "" [
        #v(3pt)
        #text(font: font_zh, size: 8.4pt, fill: rgb("#333333"))[#b.zh]
      ]
    ]
  ] else if b.type == "quote" [
    #block(
      width: 100%,
      stroke: (left: 2.2pt + black),
      inset: (left: 7pt, y: 2pt),
      below: 9pt,
      breakable: false,
    )[
      #par(leading: 0.6em)[#text(font: font_en, size: 10.6pt, style: "italic", fill: black)[#b.orig]]
      #if b.zh != "" [
        #v(3pt)
        #par(leading: 0.72em)[#text(font: font_zh, size: 9.8pt, fill: rgb("#222222"))[#b.zh]]
      ]
    ]
  ] else if b.type == "list_item" [
    #block(width: 100%, below: 8pt, breakable: false)[
      #par(leading: 0.58em, hanging-indent: 8pt)[#text(font: font_en, size: 10.6pt, fill: black)[• #b.orig]]
      #if b.zh != "" [
        #v(2.5pt)
        #block(stroke: (left: 1.4pt + rgb("#444444")), inset: (left: 7pt))[
          #par(leading: 0.72em)[#text(font: font_zh, size: 9.8pt, fill: rgb("#1e1e1e"))[#b.zh]]
        ]
      ]
    ]
  ] else [
    #block(width: 100%, below: 9pt, breakable: false)[
      #par(leading: 0.6em)[#text(font: font_en, size: 10.8pt, fill: black)[#b.orig]]
      #if b.zh != "" [
        #v(3pt)
        #block(stroke: (left: 1.5pt + rgb("#444444")), inset: (left: 7pt))[
          #par(leading: 0.74em)[#text(font: font_zh, size: 9.9pt, fill: rgb("#1e1e1e"))[#b.zh]]
        ]
      ]
    ]
  ]
]

// Key Terms & Expressions Appendix
#if d.key_terms.len() > 0 [
  #v(8pt)
  #line(length: 100%, stroke: 1.4pt + black)
  #v(4pt)
  #text(font: font_zh, size: 11.5pt, weight: "bold")[核心术语与高价值英文表达 (Key Terms & Expressions)]
  #v(6pt)
  #for kt in d.key_terms [
    #block(
      width: 100%,
      stroke: (bottom: 0.4pt + rgb("#777777")),
      inset: (bottom: 5pt),
      below: 6pt,
      breakable: false,
    )[
      #text(font: font_en, size: 9.6pt, weight: "bold")[#kt.term_orig]
      #text(font: font_zh, size: 9.6pt, weight: "bold")[ — #kt.term_zh]
      #v(2pt)
      #par(leading: 0.62em)[#text(font: font_zh, size: 9pt, fill: rgb("#1f1f1f"))[#kt.explanation_zh]]
      #if kt.example_orig != "" [
        #v(1.5pt)
        #text(font: font_en, size: 8.4pt, style: "italic", fill: rgb("#333333"))[“#kt.example_orig”]
      ]
    ]
  ]
]
