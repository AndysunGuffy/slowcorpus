(() => {
  const state = {
    catalog: null,
    localLive: false,
    track: "all",
    search: "",
    viewMode: localStorage.getItem("inkcorpus_view") || "side",
    theme: localStorage.getItem("inkcorpus_theme") || "paper",
    currentArticle: null,
  };

  const $ = (id) => document.getElementById(id);

  function toast(msg, ms = 3200) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(toast._t);
    toast._t = setTimeout(() => el.classList.add("hidden"), ms);
  }

  function escapeHtml(s) {
    return String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function applyTheme(theme) {
    state.theme = theme;
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("inkcorpus_theme", theme);
    const labels = { paper: "纸感", sepia: "护眼", dark: "暗色" };
    $("btnTheme").textContent = labels[theme] || "纸感";
  }

  async function probeLocalApi() {
    try {
      const resp = await fetch("./api/status", { cache: "no-store" });
      if (resp.ok) {
        const data = await resp.json();
        if (data.mode === "local_live") {
          state.localLive = true;
          $("modeBadge").textContent = `本地活态模式 · rM2 待推 ${data.pending_rm2}`;
          $("modeBadge").className = "pill pill-synced";
          $("btnAddModal").classList.remove("hidden");
          $("btnSyncRm2").classList.remove("hidden");
        }
      }
    } catch (_) {
      // Static GitHub Pages / Cloudflare Pages mode
    }
  }

  async function loadCatalog() {
    const resp = await fetch("./data/catalog.json?t=" + Date.now());
    if (!resp.ok) throw new Error("Failed to load catalog.json");
    state.catalog = await resp.json();
    $("siteTitle").textContent = state.catalog.site_title || "InkCorpus";
    $("siteSubtitle").textContent = state.catalog.site_subtitle || "";
    document.title = state.catalog.site_title || "InkCorpus";
    renderHome();
  }

  function renderHome() {
    const cat = state.catalog;
    if (!cat) return;

    const q = state.search.trim().toLowerCase();
    const filtered = (cat.articles || []).filter((a) => {
      if (state.track !== "all" && a.track !== state.track) return false;
      if (!q) return true;
      return (
        (a.title_zh || "").toLowerCase().includes(q) ||
        (a.title_orig || "").toLowerCase().includes(q) ||
        (a.author_name || "").toLowerCase().includes(q) ||
        (a.why_selected_zh || "").toLowerCase().includes(q)
      );
    });

    $("statsBar").textContent = `共 ${cat.stats.total} 篇精读 · AI ${cat.stats.ai} / 认知 ${cat.stats.cogsci} · rM2 已同步 ${cat.stats.rm2_synced}`;

    // Group by edition_date
    const groups = new Map();
    for (const art of filtered) {
      const key = art.edition_date || "Archive";
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(art);
    }

    const container = $("editionsContainer");
    if (filtered.length === 0) {
      container.innerHTML = `<div class="article-card"><p>暂无匹配文章，运行 <code>corpus ingest</code> 或点击右上角「+ 投递链接」入库。</p></div>`;
    } else {
      let html = "";
      for (const [date, items] of groups.entries()) {
        html += `<div class="edition-group"><div class="edition-date">${escapeHtml(date)} · 每日精选</div><div class="cards-grid">`;
        for (const a of items) {
          const trackClass = a.track === "ai" ? "pill-ai" : "pill-cogsci";
          const rm2Badge =
            a.rm2_status === "synced"
              ? `<span class="pill pill-synced">rM2 已同步</span>`
              : `<span class="pill pill-pending">rM2 待推队列</span>`;
          html += `
            <article class="article-card" data-article-id="${escapeHtml(a.article_id)}">
              <div class="card-top">
                <span class="pill ${trackClass}">${escapeHtml(a.track_label)}</span>
                ${rm2Badge}
              </div>
              <h3 class="card-title-zh">${escapeHtml(a.title_zh)}</h3>
              <div class="card-title-orig">${escapeHtml(a.title_orig)}</div>
              <p class="card-why">${escapeHtml(a.why_selected_zh || "每日赛道精选深度长文。")}</p>
              <div class="card-meta">
                <span>${escapeHtml(a.source_platform)} · ${escapeHtml(a.author_name)} · ${escapeHtml(a.published_at || a.edition_date)}</span>
                <span>${escapeHtml((a.source_lang || "en").toUpperCase())} ↔ 中文 · ~${a.word_count}词 · ${a.reading_minutes}分钟</span>
              </div>
            </article>
          `;
        }
        html += `</div></div>`;
      }
      container.innerHTML = html;
      container.querySelectorAll(".article-card[data-article-id]").forEach((card) => {
        card.addEventListener("click", () => openArticle(card.dataset.articleId));
      });
    }

    // Runner-ups
    const rus = (cat.runner_ups || []).filter((r) => state.track === "all" || r.track === state.track);
    if (rus.length > 0) {
      $("runnerUpsSection").classList.remove("hidden");
      $("runnerUpsList").innerHTML = rus
        .map((r) => {
          const trackClass = r.track === "ai" ? "pill-ai" : "pill-cogsci";
          const trackName = r.track === "ai" ? "AI" : "认知";
          const actionBtn = r.ingested_article_id
            ? `<button class="btn btn-outline btn-open-ru" data-art="${escapeHtml(r.ingested_article_id)}" type="button">已入库 · 去精读</button>`
            : state.localLive
              ? `<button class="btn btn-primary btn-promote-ru" data-url="${escapeHtml(r.canonical_url)}" data-track="${escapeHtml(r.track)}" data-why="${escapeHtml(r.reason_short_zh)}" type="button">一键补抓入库</button>`
              : `<a class="btn btn-outline" href="${escapeHtml(r.canonical_url)}" target="_blank" rel="noopener">查看原文 ↗</a>`;
          return `
            <div class="runner-card">
              <div class="card-top">
                <span class="pill ${trackClass}">${r.edition_date} · ${trackName} 候选</span>
                <span class="pill pill-muted">${escapeHtml(r.source_platform)}</span>
              </div>
              <h4><a href="${escapeHtml(r.canonical_url)}" target="_blank" rel="noopener">${escapeHtml(r.title)}</a></h4>
              <p>${escapeHtml(r.author_name)} — ${escapeHtml(r.reason_short_zh)}</p>
              <div class="runner-actions">
                <a href="${escapeHtml(r.canonical_url)}" target="_blank" rel="noopener" style="font-size:12px;">原文链接 ↗</a>
                ${actionBtn}
              </div>
            </div>
          `;
        })
        .join("");

      $("runnerUpsList").querySelectorAll(".btn-open-ru").forEach((btn) => {
        btn.addEventListener("click", () => openArticle(btn.dataset.art));
      });
      $("runnerUpsList").querySelectorAll(".btn-promote-ru").forEach((btn) => {
        btn.addEventListener("click", async () => {
          btn.disabled = true;
          btn.textContent = "抓取精译中…";
          try {
            const resp = await fetch("./api/add", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                url: btn.dataset.url,
                track: btn.dataset.track,
                why_selected_zh: btn.dataset.why,
              }),
            });
            if (!resp.ok) throw new Error(await resp.text());
            const res = await resp.json();
            toast(`补抓完成：${res.title_zh}`);
            await loadCatalog();
            openArticle(res.article_id);
          } catch (err) {
            toast(`补抓失败：${err.message}`, 5000);
            btn.disabled = false;
            btn.textContent = "一键补抓入库";
          }
        });
      });
    } else {
      $("runnerUpsSection").classList.add("hidden");
    }
  }

  async function openArticle(articleId) {
    const resp = await fetch(`./data/articles/${encodeURIComponent(articleId)}.json?t=` + Date.now());
    if (!resp.ok) {
      toast("加载文章失败");
      return;
    }
    const art = await resp.json();
    state.currentArticle = art;
    window.location.hash = `article/${articleId}`;

    $("homeView").classList.add("hidden");
    $("readerView").classList.remove("hidden");

    if (art.pdf_rm2_url) {
      $("linkPdfRm2").href = art.pdf_rm2_url;
      $("linkPdfRm2").classList.remove("hidden");
    } else {
      $("linkPdfRm2").classList.add("hidden");
    }
    if (art.pdf_a4_url) {
      $("linkPdfA4").href = art.pdf_a4_url;
      $("linkPdfA4").classList.remove("hidden");
    } else {
      $("linkPdfA4").classList.add("hidden");
    }

    renderArticleBody();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function renderArticleBody() {
    const a = state.currentArticle;
    if (!a) return;
    const trackClass = a.track === "ai" ? "pill-ai" : "pill-cogsci";
    const rm2Badge =
      a.rm2_status === "synced"
        ? `<span class="pill pill-synced">rM2 已同步</span>`
        : `<span class="pill pill-pending">rM2 待推队列</span>`;

    const tldrHtml = (a.tldr_zh || []).length
      ? `<h3>核心洞察 (TL;DR)</h3><ul>${a.tldr_zh.map((x) => `<li>${escapeHtml(x)}</li>`).join("")}</ul>`
      : "";

    const blocksHtml = (a.blocks || [])
      .map((b) => {
        if (b.type === "image") {
          const src = b.image_web_url || b.image_url || "";
          if (!src) return "";
          const capOrig = b.orig ? `<div class="fig-cap-orig">${escapeHtml(b.orig)}</div>` : "";
          const capZh = b.zh ? `<div class="fig-cap-zh">图注：${escapeHtml(b.zh)}</div>` : "";
          return `
            <figure class="b-figure">
              <a href="${escapeHtml(src)}" target="_blank" rel="noopener" title="点击查看原图">
                <img src="${escapeHtml(src)}" alt="${escapeHtml(b.orig || b.zh || "Diagram")}" loading="lazy" />
              </a>
              ${capOrig || capZh ? `<figcaption>${capOrig}${capZh}</figcaption>` : ""}
            </figure>
          `;
        }
        if (b.type === "code") {
          return `<div class="b-row b-code"><pre><code>${escapeHtml(b.orig)}</code></pre>${
            b.zh ? `<div class="col-zh" style="margin-top:6px;font-size:13px;color:var(--text-muted);">${escapeHtml(b.zh)}</div>` : ""
          }</div>`;
        }
        const cls =
          b.type === "heading"
            ? "b-row b-heading"
            : b.type === "quote"
              ? "b-row b-quote"
              : "b-row";
        const origPrefix = b.type === "list_item" ? "• " : "";
        return `
          <div class="${cls}" data-block-id="${escapeHtml(b.id)}">
            <div class="col-orig">${origPrefix}${escapeHtml(b.orig)}</div>
            <div class="col-zh">${origPrefix}${escapeHtml(b.zh || b.orig)}</div>
          </div>
        `;
      })
      .join("");

    const termsHtml = (a.key_terms || []).length
      ? `
        <section class="glossary-block">
          <h2>核心术语与高价值英文表达 (${a.key_terms.length})</h2>
          <div class="terms-grid">
            ${a.key_terms
              .map(
                (t) => `
              <div class="term-card">
                <div class="t-title">${escapeHtml(t.term_orig)} — ${escapeHtml(t.term_zh)}</div>
                <div class="t-desc">${escapeHtml(t.explanation_zh)}</div>
                ${t.example_orig ? `<div class="t-ex">“${escapeHtml(t.example_orig)}”</div>` : ""}
              </div>
            `,
              )
              .join("")}
          </div>
        </section>
      `
      : "";

    $("articleRoot").innerHTML = `
      <header class="article-header">
        <div class="card-top">
          <span class="pill ${trackClass}">${escapeHtml(a.edition_date)} · ${escapeHtml(a.track_label)}</span>
          ${rm2Badge}
        </div>
        <h1>${escapeHtml(a.title_zh || a.title_orig)}</h1>
        <div class="orig-h1">${escapeHtml(a.title_orig)}</div>
        <div class="meta-row">
          <span><strong>来源：</strong>${escapeHtml(a.source_platform)}</span>
          <span><strong>作者：</strong>${escapeHtml(a.author_name)}${a.author_handle ? ` (${escapeHtml(a.author_handle)})` : ""}</span>
          <span><strong>发布时间：</strong>${escapeHtml(a.published_at || "见原文")}</span>
          <span><strong>语种：</strong>${escapeHtml((a.source_lang || "en").toUpperCase())} ↔ 中文</span>
          <span><strong>体量：</strong>~${a.word_count} 词 · 约 ${a.reading_minutes} 分钟</span>
          <a href="${escapeHtml(a.canonical_url)}" target="_blank" rel="noopener">直达原文 ↗</a>
        </div>
      </header>

      <section class="brief-panel">
        <h3>今日入选理由 · Why This One Today</h3>
        <p>${escapeHtml(a.why_selected_zh || "今日赛道精选高密度深度长文。")}</p>
        ${tldrHtml}
      </section>

      <div id="enHint" class="en-hint ${state.viewMode === "en" ? "" : "hidden"}">
        沉浸纯原文模式：点击任意英文段落即可就地展开 / 收起中文精译
      </div>

      <div id="bilingualBody" class="bilingual-body" data-view="${escapeHtml(state.viewMode)}">
        ${blocksHtml}
      </div>

      ${termsHtml}
    `;

    $("bilingualBody")
      .querySelectorAll(".b-row")
      .forEach((row) => {
        row.addEventListener("click", () => {
          if (state.viewMode === "en") row.classList.toggle("revealed");
        });
      });

    document.querySelectorAll(".mode-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.mode === state.viewMode);
    });
  }

  function openZhihuModal() {
    const art = state.currentArticle;
    if (!art || !art.zhihu_draft) {
      toast("该文章暂无知乎专栏稿");
      return;
    }
    const zd = art.zhihu_draft;
    const titles = zd.title_candidates && zd.title_candidates.length ? zd.title_candidates : [art.title_zh || art.title_orig];
    $("zhihuSelectedTitle").value = titles[0];
    $("zhihuTitlePills").innerHTML = titles
      .map((t, idx) => `<button class="title-pill ${idx === 0 ? "active" : ""}" type="button">${escapeHtml(t)}</button>`)
      .join("");
    $("zhihuTitlePills").querySelectorAll(".title-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        $("zhihuTitlePills").querySelectorAll(".title-pill").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        $("zhihuSelectedTitle").value = btn.textContent;
      });
    });
    $("zhihuPreview").innerHTML = zd.rich_html;
    $("zhihuModal").classList.remove("hidden");
  }

  async function copyZhihuRich() {
    const art = state.currentArticle;
    if (!art || !art.zhihu_draft) return;
    const htmlStr = art.zhihu_draft.rich_html;
    const plainStr = art.zhihu_draft.markdown;
    try {
      if (navigator.clipboard && window.ClipboardItem) {
        const item = new ClipboardItem({
          "text/html": new Blob([htmlStr], { type: "text/html" }),
          "text/plain": new Blob([plainStr], { type: "text/plain" }),
        });
        await navigator.clipboard.write([item]);
      } else {
        await navigator.clipboard.writeText(plainStr);
      }
      toast("已复制知乎富文本！去知乎写文章页 Cmd+V 即可完美保留排版");
    } catch (err) {
      toast("复制失败，请点击下载 Markdown：" + err.message, 4500);
    }
  }

  function downloadZhihuMd() {
    const art = state.currentArticle;
    if (!art || !art.zhihu_draft) return;
    const title = $("zhihuSelectedTitle").value.trim();
    const content = `# ${title}\n\n` + art.zhihu_draft.markdown;
    const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${art.article_id}-zhihu.md`;
    a.click();
    URL.revokeObjectURL(a.href);
  }

  function bindEvents() {
    $("brandHome").addEventListener("click", () => {
      $("readerView").classList.add("hidden");
      $("homeView").classList.remove("hidden");
      window.location.hash = "";
    });
    $("btnBack").addEventListener("click", () => {
      $("readerView").classList.add("hidden");
      $("homeView").classList.remove("hidden");
      window.location.hash = "";
    });

    $("btnTheme").addEventListener("click", () => {
      const order = ["paper", "sepia", "dark"];
      const next = order[(order.indexOf(state.theme) + 1) % order.length];
      applyTheme(next);
    });

    document.querySelectorAll(".tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
        tab.classList.add("active");
        state.track = tab.dataset.track;
        renderHome();
      });
    });

    $("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderHome();
    });

    document.querySelectorAll(".mode-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.viewMode = btn.dataset.mode;
        localStorage.setItem("inkcorpus_view", state.viewMode);
        document.querySelectorAll(".mode-btn").forEach((b) => b.classList.toggle("active", b === btn));
        const body = $("bilingualBody");
        if (body) body.setAttribute("data-view", state.viewMode);
        const hint = $("enHint");
        if (hint) hint.classList.toggle("hidden", state.viewMode !== "en");
      });
    });

    $("btnZhihu").addEventListener("click", openZhihuModal);
    $("btnCopyZhihuRich").addEventListener("click", copyZhihuRich);
    $("btnDownloadZhihuMd").addEventListener("click", downloadZhihuMd);

    document.querySelectorAll("[data-close]").forEach((el) => {
      el.addEventListener("click", () => $(el.dataset.close).classList.add("hidden"));
    });

    $("btnAddModal").addEventListener("click", () => $("addModal").classList.remove("hidden"));
    $("addForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const btn = $("btnSubmitAdd");
      btn.disabled = true;
      btn.textContent = "抓取精译与生成 PDF 中…";
      try {
        const resp = await fetch("./api/add", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            url: $("addUrlInput").value.trim(),
            track: $("addTrackSelect").value,
            why_selected_zh: $("addWhyInput").value.trim(),
          }),
        });
        if (!resp.ok) throw new Error(await resp.text());
        const res = await resp.json();
        $("addModal").classList.add("hidden");
        $("addUrlInput").value = "";
        $("addWhyInput").value = "";
        toast(`已入库：${res.title_zh}`);
        await loadCatalog();
        openArticle(res.article_id);
      } catch (err) {
        toast(`入库失败：${err.message}`, 5000);
      } finally {
        btn.disabled = false;
        btn.textContent = "抓取、精译并生成双版 PDF";
      }
    });

    $("btnSyncRm2").addEventListener("click", async () => {
      $("btnSyncRm2").disabled = true;
      $("btnSyncRm2").textContent = "探测 rM2 中…";
      try {
        const resp = await fetch("./api/sync-rm2", { method: "POST" });
        const data = await resp.json();
        if (data.online) {
          toast(`rM2 (${data.host}) 同步完成：新推送 ${data.synced_ids.length} 篇 (${data.reload_status})`);
          await loadCatalog();
        } else {
          toast(`rM2 当前未连接，${data.pending_ids.length} 篇文章已留在离线待推队列`, 4000);
        }
      } catch (err) {
        toast("rM2 同步出错：" + err.message, 4500);
      } finally {
        $("btnSyncRm2").disabled = false;
        $("btnSyncRm2").textContent = "同步 rM2";
      }
    });
  }

  async function init() {
    applyTheme(state.theme);
    bindEvents();
    await probeLocalApi();
    await loadCatalog();
    if (window.location.hash.startsWith("#article/")) {
      const id = decodeURIComponent(window.location.hash.slice("#article/".length));
      if (id) openArticle(id);
    }
  }

  init().catch((err) => {
    $("editionsContainer").innerHTML = `<p style="color:#b00;">加载语料库失败：${escapeHtml(err.message)}</p>`;
  });
})();
