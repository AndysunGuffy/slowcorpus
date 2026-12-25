(() => {
  const base = document.documentElement.dataset.base || ".";
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  // 1. Backward compatibility for legacy root hash links: /#article/<article_id> -> ./corpus/<article_id>/
  if (base === "." && location.hash.startsWith("#article/")) {
    const legacyId = decodeURIComponent(location.hash.slice("#article/".length)).replace(/^\/+|\/+$/g, "");
    if (legacyId) {
      location.replace(`./corpus/${encodeURIComponent(legacyId)}/`);
      return;
    }
  }

  function showToast(msg, ms = 3200) {
    const el = $("#toast");
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => { el.hidden = true; }, ms);
  }

  // 2. Corpus Archive Client-Side Filtering (/corpus/)
  function initCorpusArchive() {
    const results = $("#corpusResults");
    if (!results) return;

    const searchInput = $("#corpusSearch");
    const trackBtns = $$("[data-track-btn]");
    const emptyState = $("#corpusEmpty");
    const resetBtn = $("#resetFilters");
    let activeTrack = "all";

    function applyFilter() {
      const q = (searchInput?.value || "").trim().toLowerCase();
      let visibleCount = 0;

      $$(".issue", results).forEach((issueEl) => {
        let issueVisible = 0;
        $$(".entry[data-track]", issueEl).forEach((entryEl) => {
          const trackOk = activeTrack === "all" || entryEl.dataset.track === activeTrack;
          const hay = (entryEl.dataset.search || "").toLowerCase();
          const queryOk = !q || hay.includes(q);
          const show = trackOk && queryOk;
          entryEl.hidden = !show;
          if (show) {
            issueVisible += 1;
            visibleCount += 1;
          }
        });
        issueEl.hidden = issueVisible === 0;
      });

      if (emptyState) emptyState.hidden = visibleCount > 0;
    }

    trackBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeTrack = btn.dataset.trackBtn || "all";
        trackBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        applyFilter();
      });
    });

    if (searchInput) {
      searchInput.addEventListener("input", applyFilter);
    }
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        activeTrack = "all";
        if (searchInput) searchInput.value = "";
        trackBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.trackBtn === "all")));
        applyFilter();
        searchInput?.focus();
      });
    }
  }

  // 3. Immersive Bilingual Essay Reader (/corpus/<article_id>/)
  function initEssayReader() {
    const essay = $("#essay");
    const bar = $("#controls");
    if (!essay || !bar) return;

    const modeBtns = $$("[data-mode]", bar);
    const tocBtns = $$("[data-jump]");
    const sections = $$("section[data-sec]", essay);
    const saved = parseInt(localStorage.getItem("slowcorpus_mode") || "0", 10);
    let currentMode = Number.isInteger(saved) && saved >= 0 && saved <= 3 ? saved : 0;

    function setMode(m) {
      currentMode = m;
      essay.className = `m${m}`;
      localStorage.setItem("slowcorpus_mode", String(m));
      modeBtns.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.mode) === m)));
    }

    setMode(currentMode);
    modeBtns.forEach((b) => b.addEventListener("click", () => setMode(Number(b.dataset.mode))));

    // Active TOC tracking
    function updateActiveToc() {
      if (!sections.length || !tocBtns.length) return;
      let activeIdx = 0;
      sections.forEach((sec, idx) => {
        if (sec.getBoundingClientRect().top < window.innerHeight * 0.36) {
          activeIdx = idx;
        }
      });
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 6) {
        activeIdx = sections.length - 1;
      }
      tocBtns.forEach((btn, idx) => btn.setAttribute("aria-pressed", String(idx === activeIdx)));
    }

    if ("IntersectionObserver" in window && sections.length) {
      const obs = new IntersectionObserver(updateActiveToc, { rootMargin: "0px 0px -60% 0px" });
      sections.forEach((s) => obs.observe(s));
    }
    tocBtns.forEach((btn, idx) => {
      btn.addEventListener("click", () => {
        sections[idx]?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });

    // Auto-hiding reading bar on scroll down
    let lastY = window.scrollY;
    window.addEventListener("scroll", () => {
      const y = window.scrollY;
      bar.classList.toggle("away", y > lastY && y > 100);
      lastY = y;
      updateActiveToc();
    }, { passive: true });
    updateActiveToc();

    // Paragraph-pair focus alignment
    essay.addEventListener("click", (e) => {
      const pair = e.target.closest(".pair[tabindex]");
      if (!pair) return;
      const wasPicked = pair.classList.contains("picked");
      $(".pair.picked", essay)?.classList.remove("picked");
      if (!wasPicked) pair.classList.add("picked");
    });
    essay.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && e.target.matches(".pair[tabindex]")) {
        e.target.click();
      }
    });

    // Export Drawer & Zhihu Rich-Text Composer
    const dlg = $("#exportDialog");
    const exportBtn = $("#exportBtn");
    const closeBtn = $("#closeExport");
    if (dlg && exportBtn) {
      exportBtn.addEventListener("click", () => dlg.showModal());
      closeBtn?.addEventListener("click", () => dlg.close());
      dlg.addEventListener("click", (e) => {
        if (e.target === dlg) dlg.close();
      });

      // Fallback browser print if no pre-rendered Typst PDF exists
      $$("[data-print-fallback]", dlg).forEach((btn) => {
        btn.addEventListener("click", () => {
          dlg.close();
          const isInk = btn.dataset.printFallback === "ink";
          const prev = currentMode;
          const st = document.createElement("style");
          st.textContent = `@page { size: ${isInk ? "157mm 209mm" : "A4"}; margin: 14mm; }`;
          document.head.appendChild(st);
          setMode(isInk ? 1 : 0);
          window.onafterprint = () => {
            setMode(prev);
            st.remove();
            window.onafterprint = null;
          };
          window.print();
        });
      });

      // Hydrate Zhihu composer from embedded JSON
      const dataEl = $("#zhihuData");
      if (dataEl) {
        try {
          const z = JSON.parse(dataEl.textContent || "{}");
          const titleInput = $("#zhihuTitleInput");
          const previewEl = $("#zhihuPreview");
          const statusEl = $("#zhihuCopyStatus");

          $$('input[name="zhihu_title_opt"]', dlg).forEach((radio) => {
            radio.addEventListener("change", () => {
              if (titleInput && radio.checked) titleInput.value = radio.value;
            });
          });

          if (previewEl && z.rich_html) {
            previewEl.innerHTML = z.rich_html;
          }

          $("#btnCopyZhihuRich", dlg)?.addEventListener("click", async () => {
            const title = (titleInput?.value || z.default_title || "").trim();
            const htmlPayload = `<h1>${title.replace(/</g, "&lt;")}</h1>\n${z.rich_html || ""}`;
            const plainPayload = `${title}\n\n${previewEl?.innerText || z.markdown || ""}`;
            try {
              if (navigator.clipboard && window.ClipboardItem) {
                await navigator.clipboard.write([
                  new ClipboardItem({
                    "text/html": new Blob([htmlPayload], { type: "text/html" }),
                    "text/plain": new Blob([plainPayload], { type: "text/plain" }),
                  }),
                ]);
                if (statusEl) statusEl.textContent = "已复制富文本，可直接在知乎 Cmd+V 粘贴";
                showToast("已复制知乎专栏富文本");
                return;
              }
            } catch (_) {
              // Fallback below
            }
            if (previewEl) {
              const range = document.createRange();
              range.selectNodeContents(previewEl);
              const sel = window.getSelection();
              sel?.removeAllRanges();
              sel?.addRange(range);
              const ok = document.execCommand("copy");
              if (statusEl) statusEl.textContent = ok ? "已复制富文本" : "已全选预览，请按 Cmd+C";
            }
          });

          $("#btnDownloadZhihuMd", dlg)?.addEventListener("click", () => {
            const title = (titleInput?.value || z.default_title || "zhihu_draft").trim();
            const md = `# ${title}\n\n${z.markdown || ""}`;
            const blob = new Blob([md], { type: "text/markdown;charset=utf-8" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `${z.article_id || "article"}_zhihu.md`;
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);
          });
        } catch (_) {
          // Ignore malformed JSON
        }
      }
    }
  }

  // 4. Lab Sandbox Slot Fullscreen Helper (/lab/<slug>/)
  function initLabSandbox() {
    $$("[data-sandbox-full]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const shell = btn.closest(".sandbox-shell");
        if (!shell) return;
        try {
          if (document.fullscreenElement) {
            await document.exitFullscreen();
          } else {
            await shell.requestFullscreen();
          }
        } catch (_) {
          const standalone = $("a[data-sandbox-standalone]", shell);
          if (standalone) window.open(standalone.href, "_blank", "noopener");
        }
      });
    });
  }

  // 5. Optional Local Live Mode (127.0.0.1:8765 only — invisible on static Cloudflare Pages)
  async function initLocalLiveMode() {
    try {
      const resp = await fetch(`${base}/api/status`, { cache: "no-store" });
      if (!resp.ok) return;
      const data = await resp.json();
      if (data.mode !== "local_live") return;

      const localBar = $("#localStudioBar");
      const statusText = $("#localStudioStatus");
      if (localBar) {
        localBar.hidden = false;
        if (statusText) {
          statusText.textContent = `LOCAL STUDIO · ${data.total_articles} ESSAYS · RM2 PENDING ${data.pending_rm2}`;
        }
      }

      const ingestDlg = $("#ingestDialog");
      $("#btnOpenIngest")?.addEventListener("click", () => ingestDlg?.showModal());
      $("#btnCloseIngest")?.addEventListener("click", () => ingestDlg?.close());
      ingestDlg?.addEventListener("click", (e) => {
        if (e.target === ingestDlg) ingestDlg.close();
      });

      $("#ingestForm")?.addEventListener("submit", async (e) => {
        e.preventDefault();
        const urlVal = $("#ingestUrl")?.value.trim();
        const trackVal = $("#ingestTrack")?.value || "ai";
        const whyVal = $("#ingestWhy")?.value.trim() || "";
        if (!urlVal) return;
        const submitBtn = $("#btnSubmitIngest");
        if (submitBtn) submitBtn.disabled = true;
        showToast("正在抓取、翻译并构建静态站点…", 10000);
        try {
          const r = await fetch(`${base}/api/add`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url: urlVal, track: trackVal, why_selected_zh: whyVal, sync_rm2: true }),
          });
          if (!r.ok) {
            const err = await r.json().catch(() => ({}));
            throw new Error(err.detail || "入库失败");
          }
          const res = await r.json();
          ingestDlg?.close();
          showToast(`已入库：${res.title_zh || res.article_id}`);
          setTimeout(() => { location.href = `${base}/corpus/${encodeURIComponent(res.article_id)}/`; }, 800);
        } catch (err) {
          showToast(`入库失败：${err.message}`);
        } finally {
          if (submitBtn) submitBtn.disabled = false;
        }
      });

      $("#btnSyncRm2")?.addEventListener("click", async () => {
        showToast("正在探测 reMarkable 2 并推送待同步 PDF…", 8000);
        try {
          const r = await fetch(`${base}/api/sync-rm2`, { method: "POST" });
          const res = await r.json();
          if (!res.online) {
            showToast("未检测到 reMarkable 2 在线，已保留在待推队列");
          } else {
            showToast(`rM2 同步完成：新增 ${res.synced_ids.length} 篇（${res.reload_status}）`);
            setTimeout(() => location.reload(), 900);
          }
        } catch (err) {
          showToast(`同步失败：${err.message}`);
        }
      });

      // Activate Runner-up promote buttons locally
      $$("[data-promote-url]").forEach((btn) => {
        btn.hidden = false;
        btn.addEventListener("click", async () => {
          btn.disabled = true;
          showToast("正在补抓备选长文…", 10000);
          try {
            const r = await fetch(`${base}/api/add`, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                url: btn.dataset.promoteUrl,
                track: btn.dataset.promoteTrack || "ai",
                why_selected_zh: btn.dataset.promoteWhy || "",
                sync_rm2: true,
              }),
            });
            if (!r.ok) throw new Error("补抓失败");
            const res = await r.json();
            location.href = `${base}/corpus/${encodeURIComponent(res.article_id)}/`;
          } catch (err) {
            showToast(`补抓失败：${err.message}`);
            btn.disabled = false;
          }
        });
      });
    } catch (_) {
      // Static production mode (Cloudflare Pages) — remain silent
    }
  }

  function boot() {
    initCorpusArchive();
    initEssayReader();
    initLabSandbox();
    initLocalLiveMode();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
