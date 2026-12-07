(function () {
  "use strict";

  const REPO_API = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball";
  const REPO_WEB = "https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/";
  const SINONIMOS = {
    voz: ["narracao", "tts", "audio", "kokoro", "elevenlabs", "qwen3"],
    legenda: ["legendas", "srt", "transcricao", "whisper", "sincronia"],
    video: ["clipe", "montagem", "edicao", "ffmpeg", "shorts", "piloto"],
    site: ["web", "frontend", "landing", "html", "vue", "interface", "ui"],
    pagamento: ["checkout", "pix", "stripe", "asaas", "sandbox", "loja"],
    jogo: ["jogos", "godot", "roblox", "mecanica", "blender", "3d"],
    seguranca: ["licenca", "privacidade", "auditoria", "quarentena", "governanca"],
    hardware: ["gpu", "vram", "ram", "local", "nuvem", "orcamento", "gratis"],
  };

  let catalogo = [];
  let filtroTipo = "todos";
  let filtroMaturidade = "all";
  let termoBusca = "";

  function normalizar(str) {
    return String(str || "")
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove("show"), 2000);
  }

  async function copyText(code) {
    try {
      await navigator.clipboard.writeText(code.textContent.trim());
      showToast("Comando copiado!");
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      showToast("Texto selecionado. Use o atalho de copiar.");
    }
  }

  // Tema claro/escuro
  const root = document.documentElement;
  const themeBtn = document.getElementById("theme-toggle");
  let savedTheme;
  try { savedTheme = localStorage.getItem("snowball-theme"); } catch { /* Tema só na sessão. */ }
  const preferredTheme = matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
  root.dataset.theme = ["light", "dark"].includes(savedTheme) ? savedTheme : preferredTheme;
  function syncThemeLabel() {
    if (!themeBtn) return;
    themeBtn.textContent = root.getAttribute("data-theme") === "dark" ? "Tema claro" : "Tema escuro";
    themeBtn.setAttribute("aria-label", "Ativar " + themeBtn.textContent.toLowerCase());
  }
  syncThemeLabel();
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("snowball-theme", next); } catch { /* Tema só na sessão. */ }
      syncThemeLabel();
    });
  }

  // Botões de cópia estáticos
  document.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const el = document.getElementById(btn.dataset.copy);
      if (el) copyText(el);
    });
  });

  // Render seguro via DOM (sem innerHTML com dados externos)
  function renderCatalogo() {
    const grid = document.getElementById("catalog-grid");
    const countEl = document.getElementById("results-count");
    if (!grid || !countEl) return;

    const palavras = normalizar(termoBusca).split(/\s+/).filter((w) => w.length >= 2);
    const expandidas = new Set();
    palavras.forEach((p) => {
      if (Object.hasOwn(SINONIMOS, p)) SINONIMOS[p].forEach((s) => expandidas.add(s));
      Object.entries(SINONIMOS).forEach(([k, arr]) => {
        if (arr.includes(p)) expandidas.add(k);
      });
    });

    const filtrados = catalogo
      .map((item) => {
        if (filtroTipo !== "todos" && item.tipo !== filtroTipo) return null;
        if (filtroMaturidade !== "all" && Number(item.maturidade || 0) < Number(filtroMaturidade)) return null;
        if (!palavras.length) return { score: 1 + Number(item.maturidade || 0) * 0.1, item };
        const nNome = normalizar(item.nome);
        const nCat = normalizar(item.categoria);
        const nUso = normalizar(item.uso);
        const tudo = nNome + " " + nCat + " " + nUso;
        let score = 0;
        palavras.forEach((w) => {
          if (nNome.includes(w)) score += 5;
          if (nCat.includes(w)) score += 3;
          if (nUso.includes(w)) score += 2;
        });
        expandidas.forEach((s) => {
          if (tudo.includes(s)) score += 1.2;
        });
        return score > 0 ? { score, item } : null;
      })
      .filter(Boolean)
      .sort((a, b) => b.score - a.score || a.item.nome.localeCompare(b.item.nome));

    countEl.textContent = `Mostrando ${Math.min(filtrados.length, 36)} de ${filtrados.length} resultados. Total no catálogo: ${catalogo.length}.`;
    grid.textContent = "";

    const mostrar = filtrados.slice(0, 36);
    if (!mostrar.length) {
      const empty = document.createElement("p");
      empty.className = "muted";
      empty.textContent = "Nenhum recurso encontrado para esse filtro. Tente termos mais amplos ou consulte docs/22-pesquisar-ferramentas.md.";
      grid.appendChild(empty);
      return;
    }

    mostrar.forEach(({ item }) => {
      const card = document.createElement("article");
      card.className = "res-card";

      const badges = document.createElement("div");
      badges.className = "res-badges";
      const b1 = document.createElement("span");
      b1.className = "badge";
      b1.textContent = item.categoria || item.tipo;
      const b2 = document.createElement("span");
      b2.className = "badge";
      b2.textContent = "Maturidade N" + (item.maturidade ?? "-");
      badges.append(b1, b2);

      const h3 = document.createElement("h3");
      const link = document.createElement("a");
      const src = String(item.fonte || "");
      link.href = /^https?:\/\//i.test(src) ? src : REPO_WEB + src.replace(/^\/+/, "");
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = item.nome;
      h3.appendChild(link);

      const p = document.createElement("p");
      p.className = "muted";
      p.textContent = item.uso || "";

      const cmdBox = document.createElement("div");
      cmdBox.className = "res-cmd";
      const code = document.createElement("code");
      code.textContent = item.comando || "";
      const cBtn = document.createElement("button");
      cBtn.type = "button";
      cBtn.className = "btn";
      cBtn.style.padding = "0.2rem 0.55rem";
      cBtn.style.fontSize = "0.75rem";
      cBtn.textContent = "Copiar";
      cBtn.setAttribute("aria-label", `Copiar comando de ${item.nome}`);
      cBtn.addEventListener("click", () => copyText(code));
      card.append(badges, h3, p);
      if (item.comando) {
        cmdBox.append(code, cBtn);
        card.appendChild(cmdBox);
      }
      grid.appendChild(card);
    });
  }

  // Carrega catálogo gerado do repositório
  fetch("data/catalogo.json")
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error("HTTP " + r.status))))
    .then((data) => {
      catalogo = Array.isArray(data.itens) ? data.itens : [];
      const meta = document.getElementById("catalog-meta");
      if (meta && data.totais) {
        const t = data.totais;
        const atualizado = data.gerado_em ? new Date(data.gerado_em).toLocaleDateString("pt-BR") : "";
        meta.textContent = `${t.skills} skills · ${t.agentes} especialistas · ${t.modelos} modelos IA · ${t.pacotes} pacotes`
          + (atualizado ? ` · Gerado em ${atualizado}` : "")
          + (data.revisao_git ? ` · Revisão ${data.revisao_git.slice(0, 7)}` : "");
      }
      renderCatalogo();
    })
    .catch(() => {
      const meta = document.getElementById("catalog-meta");
      if (meta) meta.textContent = "Catálogo indisponível neste modo (abra via servidor HTTP ou GitHub Pages).";
    });

  // Listeners de busca e filtros
  const searchInput = document.getElementById("search-input");
  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      termoBusca = e.target.value;
      renderCatalogo();
    });
  }
  const matFilter = document.getElementById("maturity-filter");
  if (matFilter) {
    matFilter.addEventListener("change", (e) => {
      filtroMaturidade = e.target.value;
      renderCatalogo();
    });
  }
  document.querySelectorAll(".pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      document.querySelectorAll(".pill").forEach((p) => {
        p.classList.toggle("active", p === pill);
        p.setAttribute("aria-pressed", String(p === pill));
      });
      filtroTipo = pill.dataset.type || "todos";
      renderCatalogo();
    });
  });

  // Indicadores públicos reais da API do GitHub com fallback honesto
  fetch(REPO_API, { headers: { Accept: "application/vnd.github+json" } })
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error("HTTP " + r.status))))
    .then((repo) => {
      const set = (id, val) => {
        const el = document.getElementById(id);
        if (el) el.textContent = String(val);
      };
      set("m-stars", repo.stargazers_count ?? "—");
      set("m-forks", repo.forks_count ?? "—");
      set("m-issues", repo.open_issues_count ?? "—");
      set("m-updated", `Dados consultados em ${new Date().toLocaleString("pt-BR")}`);
    })
    .catch(() => {
      const el = document.getElementById("m-updated");
      if (el) el.textContent = "Métricas indisponíveis. A biblioteca continua acessível.";
    });
})();
