#let d = json("article.json")

#let font_en = ("Charter", "Georgia", "LXGW WenKai", "Songti SC", "PingFang SC")
#let font_zh = ("LXGW WenKai", "Songti SC", "PingFang SC", "Charter")
#let font_mono = ("Menlo", "LXGW WenKai", "PingFang SC")

#set page(
  paper: "a4",
  margin: (top: 14mm, right: 13mm, bottom: 16mm, left: 13mm),
  fill: white,
  footer: [
    #set text(font: font_zh, size: 7.5pt, fill: rgb("#555555"))
    #grid(
      columns: (1fr, auto),
      align: (left, right),
      [SlowCorpus Bilingual A4 · #d.edition_date · #d.track_short],
      context counter(page).display("1 / 1", both: true),
    )
  ],
)

#set par(justify: false, leading: 0.6em)
#set text(font: font_en, size: 9.6pt, fill: rgb("#111111"))

// Document Header
#block(
  width: 100%,
  stroke: (top: 2pt + black, bottom: 1pt + rgb("#333333")),
  inset: (top: 8pt, bottom: 9pt),
  below: 10pt,
)[
  #grid(
    columns: if d.has_qr { (1fr, 62pt) } else { (1fr,) },
    column-gutter: 12pt,
    align: (left, center),
    [
      #box(stroke: 0.8pt + black, inset: (x: 6pt, y: 2pt))[
        #text(font: font_zh, size: 7.8pt, weight: "bold")[#d.edition_date · #d.track_label · A4 双栏精读版]
      ]
      #v(5pt)
      #text(font: font_zh, size: 16pt, weight: "bold", fill: black)[#d.title_zh]
      #v(2pt)
      #text(font: font_en, size: 11.2pt, fill: rgb("#333333"))[#d.title_orig]
      #v(5pt)
      #set text(font: font_zh, size: 8.3pt, fill: rgb("#2c2c2c"))
      *来源：* #d.source_platform ｜ *作者：* #d.author_display ｜ *发布：* #d.published_at ｜ *语种：* #d.lang_pair \
      #text(font: font_mono, size: 7.2pt, fill: rgb("#444444"))[#d.canonical_url]
    ],
    ..if d.has_qr {
      (
        block(stroke: 0.7pt + rgb("#222222"), inset: 3pt)[
          #image("qr.png", width: 54pt)
          #v(1pt)
          #text(font: font_zh, size: 6.8pt)[原文直达]
        ],
      )
    } else {
      ()
    },
  )
]

// Curator Brief
#block(
  width: 100%,
  fill: rgb("#f7f7f7"),
  stroke: (left: 2.4pt + black),
  inset: (x: 10pt, y: 7pt),
  below: 12pt,
  breakable: false,
)[
  #par(leading: 0.64em)[
    #text(font: font_zh, size: 8.8pt, weight: "bold")[今日入选理由：]
    #text(font: font_zh, size: 8.8pt)[#d.why_selected_zh]
  ]
  #if d.tldr_zh.len() > 0 [
    #v(4pt)
    #for item in d.tldr_zh [
      #par(leading: 0.58em, hanging-indent: 8pt)[#text(font: font_zh, size: 8.6pt)[• #item]]
    ]
  ]
]

// Column Header Bar
#block(
  width: 100%,
  stroke: (bottom: 0.7pt + rgb("#666666")),
  inset: (bottom: 4pt),
  below: 8pt,
)[
  #grid(
    columns: (1fr, 1fr),
    column-gutter: 16pt,
    text(font: font_zh, size: 8pt, weight: "bold", fill: rgb("#444444"))[ORIGINAL TEXT (#d.source_lang_upper)],
    text(font: font_zh, size: 8pt, weight: "bold", fill: rgb("#444444"))[简体中文精译 (CHINESE)],
  )
]

// Row-by-Row Horizontally Aligned Bilingual Blocks
#for b in d.blocks [
  #if b.type == "image" and b.image_rel != "" [
    #block(
      width: 100%,
      stroke: 0.6pt + rgb("#cccccc"),
      inset: 8pt,
      below: 10pt,
      breakable: false,
    )[
      #align(center)[
        #if b.image_tall [
          #image(b.image_rel, height: 120mm, fit: "contain")
        ] else [
          #image(b.image_rel, width: 88%)
        ]
      ]
      #if b.orig != "" or b.zh != "" [
        #v(4pt)
        #if b.orig != "" [
          #align(center)[#text(font: font_en, size: 8.4pt, style: "italic", fill: rgb("#444444"))[#b.orig]]
        ]
        #if b.zh != "" [
          #v(1.5pt)
          #align(center)[#text(font: font_zh, size: 8.6pt, fill: rgb("#222222"))[图注：#b.zh]]
        ]
      ]
    ]
  ] else if b.is_table [
    #block(width: 100%, below: 10pt)[
      #table(
        columns: (1fr,) * b.table_cols,
        stroke: (x: none, y: 0.45pt + rgb("#aaaaaa")),
        inset: (x: 5pt, y: 5pt),
        table.header(
          ..b.table_headers.map(h => [
            #text(font: font_en, size: 8.2pt, weight: "bold", fill: black)[#h.en]
            #if h.zh != "" [
              \ #text(font: font_zh, size: 7.8pt, weight: "bold", fill: rgb("#333333"))[#h.zh]
            ]
          ])
        ),
        ..b.table_rows.flatten().map(c => [
          #text(font: font_en, size: 8pt, fill: black)[#c.en]
          #if c.zh != "" [
            \ #text(font: font_zh, size: 7.8pt, fill: rgb("#2b2b2b"))[#c.zh]
          ]
        ])
      )
    ]
  ] else if b.type == "code" [
    #block(
      width: 100%,
      fill: rgb("#f6f6f6"),
      stroke: 0.6pt + rgb("#cccccc"),
      inset: 7pt,
      below: 8pt,
    )[
      #set text(font: font_mono, size: 7.8pt)
      #raw(b.orig, block: true)
    ]
  ] else if b.type == "heading" [
    #block(
      width: 100%,
      stroke: (bottom: 0.5pt + rgb("#aaaaaa")),
      inset: (bottom: 3pt),
      above: 8pt,
      below: 6pt,
      breakable: false,
    )[
      #grid(
        columns: (1fr, 1fr),
        column-gutter: 16pt,
        text(font: font_en, size: 10.8pt, weight: "bold", fill: black)[#b.orig],
        text(font: font_zh, size: 10.4pt, weight: "bold", fill: black)[#if b.zh != "" { b.zh } else { b.orig }],
      )
    ]
  ] else if b.type == "quote" [
    #block(width: 100%, below: 8pt, breakable: false)[
      #grid(
        columns: (1fr, 1fr),
        column-gutter: 16pt,
        block(stroke: (left: 2pt + rgb("#444444")), inset: (left: 7pt))[
          #text(font: font_en, size: 9.4pt, style: "italic")[#b.orig]
        ],
        block(stroke: (left: 2pt + rgb("#444444")), inset: (left: 7pt))[
          #text(font: font_zh, size: 9.1pt)[#if b.zh != "" { b.zh } else { b.orig }]
        ],
      )
    ]
  ] else [
    #let prefix = if b.type == "list_item" { "• " } else { "" }
    #block(width: 100%, below: 8pt, breakable: false)[
      #grid(
        columns: (1fr, 1fr),
        column-gutter: 16pt,
        par(leading: 0.58em)[#text(font: font_en, size: 9.5pt)[#prefix#b.orig]],
        par(leading: 0.7em)[#text(font: font_zh, size: 9.2pt)[#prefix#if b.zh != "" { b.zh } else { b.orig }]],
      )
    ]
  ]
]

// Glossary Grid
#if d.key_terms.len() > 0 [
  #v(10pt)
  #line(length: 100%, stroke: 1.2pt + black)
  #v(5pt)
  #text(font: font_zh, size: 11.2pt, weight: "bold")[核心术语与高价值英文表达 (Key Terms & Expressions)]
  #v(6pt)
  #grid(
    columns: (1fr, 1fr),
    column-gutter: 12pt,
    row-gutter: 8pt,
    ..d.key_terms.map(kt => block(
      width: 100%,
      stroke: 0.6pt + rgb("#cccccc"),
      inset: 6pt,
      breakable: false,
    )[
      #text(font: font_en, size: 9pt, weight: "bold")[#kt.term_orig]
      #text(font: font_zh, size: 9pt, weight: "bold")[ — #kt.term_zh]
      #v(2pt)
      #par(leading: 0.6em)[#text(font: font_zh, size: 8.4pt, fill: rgb("#222222"))[#kt.explanation_zh]]
    ]),
  )
]
