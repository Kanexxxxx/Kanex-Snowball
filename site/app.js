(function () {
  "use strict";

  const REPO_API = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball";
  const REPO_WEB = "https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/";

  const NAV_ITEMS = [
    ["catalogo.html", "Catálogo", ["catalogo.html"]],
    ["skills.html", "Biblioteca", ["skills.html", "agentes.html", "modelos.html", "pacotes.html", "ferramentas.html", "conhecimento.html"]],
    ["instalar.html", "Instalação", ["instalar.html"]],
    ["documentacao.html", "Documentação", ["documentacao.html"]],
    ["comunidade.html", "Comunidade", ["comunidade.html"]],
    ["sobre.html", "Quem fez", ["sobre.html", "atualizacoes.html", "seguranca.html", "licencas.html", "direcoes.html"]],
  ];

  const SUBNAV_GROUPS = {
    biblioteca: [
      ["catalogo.html", "Catálogo completo"],
      ["skills.html", "Skills"],
      ["agentes.html", "Especialistas"],
      ["modelos.html", "Modelos IA"],
      ["pacotes.html", "Pacotes"],
      ["ferramentas.html", "Ferramentas externas"],
      ["conhecimento.html", "Conhecimento"],
    ],
    sobre: [
      ["sobre.html", "Quem fez e como"],
      ["atualizacoes.html", "Status & Visão"],
      ["seguranca.html", "Segurança"],
      ["licencas.html", "Licenças"],
      ["direcoes.html", "Direções Visuais"],
    ],
  };

  const STOPWORDS = new Set(["de", "da", "do", "em", "no", "na", "um", "uma", "com", "para", "por", "que", "como", "quero", "meu", "minha", "seu", "sua"]);
  const SINONIMOS = {
    voz: ["narracao", "tts", "audio", "fala", "locucao", "kokoro", "elevenlabs", "qwen3"],
    legenda: ["legendas", "srt", "transcricao", "whisper", "sincronia"],
    video: ["clipe", "montagem", "edicao", "ffmpeg", "shorts", "piloto", "cinema", "cinematografico"],
    animacao: ["animar", "motion", "personagem", "3d", "blender", "rossark", "hyperframes"],
    site: ["web", "frontend", "landing", "pagina", "html", "vue", "react", "interface", "ui", "ux", "design"],
    jogo: ["jogos", "game", "godot", "roblox", "mecanica", "prototipo", "3d"],
    pagamento: ["checkout", "pix", "stripe", "asaas", "sandbox", "loja"],
    automacao: ["automatizar", "bot", "workflow", "webhook", "api", "script"],
    orcamento: ["gratis", "gratuito", "zero", "custo", "hardware", "gpu", "vram", "local", "nuvem"],
    seguranca: ["licenca", "privacidade", "auditoria", "quarentena", "governanca"],
  };

  function norm(s) {
    return String(s || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }

  function tokenize(s) {
    return [...new Set(norm(s).split(/[^a-z0-9]+/).filter((w) => w.length >= 2 && !STOPWORDS.has(w)))];
  }

  function expandWords(words) {
    const out = new Set();
    words.forEach((w) => {
      if (SINONIMOS[w]) SINONIMOS[w].forEach((x) => out.add(x));
      Object.entries(SINONIMOS).forEach(([k, arr]) => { if (arr.includes(w)) out.add(k); });
    });
    words.forEach((w) => out.delete(w));
    return [...out];
  }

  function showToast(msg) {
    let el = document.getElementById("toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "toast";
      el.className = "toast";
      el.setAttribute("role", "status");
      el.setAttribute("aria-live", "polite");
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove("show"), 2000);
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => showToast("Copiado!")).catch(() => showToast("Selecione e copie manualmente."));
    } else {
      showToast("Selecione e copie manualmente.");
    }
  }

  function resolveSourceUrl(src) {
    const s = String(src || "");
    if (/^https?:\/\//i.test(s)) return s;
    return REPO_WEB + s.replace(/^\/+/, "");
  }

  /* 1. Shell compartilhado (Header + Footer + Tema + Menu Mobile) */
  /* Acessibilidade: tamanho da letra, contraste alto e VLibras (tradução para Libras do governo federal). */
  function buildA11yMenu() {
    const root = document.documentElement;
    const fonte = localStorage.getItem("snowball-fonte") || "";
    const contraste = localStorage.getItem("snowball-contraste") || "";
    if (fonte) root.setAttribute("data-fonte", fonte);
    if (contraste) root.setAttribute("data-contraste", contraste);

    const wrap = document.createElement("div");
    wrap.className = "a11y-menu";
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn btn-ghost btn-sm";
    btn.textContent = "Aa";
    btn.setAttribute("aria-label", "Acessibilidade: tamanho da letra e contraste");
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", "a11y-panel");
    const panel = document.createElement("div");
    panel.className = "a11y-panel";
    panel.id = "a11y-panel";
    panel.hidden = true;

    function grupo(titulo, opcoes, chave, attr) {
      const t = document.createElement("p");
      t.textContent = titulo;
      const row = document.createElement("div");
      row.className = "a11y-row";
      row.setAttribute("role", "group");
      row.setAttribute("aria-label", titulo);
      opcoes.forEach(([valor, rotulo]) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "btn btn-ghost btn-sm";
        b.textContent = rotulo;
        const sync = () => b.setAttribute("aria-pressed", String((root.getAttribute(attr) || "") === valor));
        sync();
        b.addEventListener("click", () => {
          if (valor) root.setAttribute(attr, valor); else root.removeAttribute(attr);
          localStorage.setItem(chave, valor);
          row.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        });
        row.appendChild(b);
      });
      panel.append(t, row);
    }
    grupo("Tamanho da letra", [["", "Normal"], ["g", "Grande"], ["gg", "Maior"]], "snowball-fonte", "data-fonte");
    grupo("Contraste", [["", "Padrão"], ["alto", "Alto"]], "snowball-contraste", "data-contraste");
    const nota = document.createElement("p");
    nota.textContent = "Libras: use o botão azul do VLibras no canto da tela.";
    panel.appendChild(nota);

    btn.addEventListener("click", () => {
      panel.hidden = !panel.hidden;
      btn.setAttribute("aria-expanded", String(!panel.hidden));
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !panel.hidden) { panel.hidden = true; btn.setAttribute("aria-expanded", "false"); btn.focus(); }
    });
    document.addEventListener("click", (e) => {
      if (!panel.hidden && !wrap.contains(e.target)) { panel.hidden = true; btn.setAttribute("aria-expanded", "false"); }
    });
    wrap.append(btn, panel);
    return wrap;
  }

  function mountVLibras() {
    if (document.querySelector("[vw]")) return;
    const box = document.createElement("div");
    box.setAttribute("vw", "");
    box.className = "enabled";
    const access = document.createElement("div");
    access.setAttribute("vw-access-button", "");
    access.className = "active";
    const wrapper = document.createElement("div");
    wrapper.setAttribute("vw-plugin-wrapper", "");
    const top = document.createElement("div");
    top.className = "vw-plugin-top-wrapper";
    wrapper.appendChild(top);
    box.append(access, wrapper);
    document.body.appendChild(box);
    const sc = document.createElement("script");
    sc.src = "https://vlibras.gov.br/app/vlibras-plugin.js";
    sc.async = true;
    sc.onload = () => { try { new window.VLibras.Widget("https://vlibras.gov.br/app"); } catch (e) { /* VLibras indisponível */ } };
    document.body.appendChild(sc);
  }

  function mountShell() {
    const page = (location.pathname.split("/").pop() || "index.html").toLowerCase();
    const headerSlot = document.getElementById("site-header");
    if (headerSlot) {
      const header = document.createElement("header");
      header.className = "topbar";
      const wrap = document.createElement("div");
      wrap.className = "container topbar-inner";

      const brand = document.createElement("a");
      brand.className = "brand";
      brand.href = "index.html";
      const crystal = document.createElement("span");
      crystal.className = "brand-crystal";
      crystal.setAttribute("aria-hidden", "true");

      const bText = document.createElement("span");
      bText.textContent = "Kanex Snowball";
      brand.append(crystal, bText);

      const nav = document.createElement("nav");
      nav.className = "nav";
      nav.id = "main-nav";
      nav.setAttribute("aria-label", "Navegação principal");
      NAV_ITEMS.forEach(([href, label, group]) => {
        const a = document.createElement("a");
        a.href = href;
        a.textContent = label;
        if (group.includes(page)) a.className = "active";
        if (page === href) a.setAttribute("aria-current", "page");
        nav.appendChild(a);
      });

      const actions = document.createElement("div");
      actions.className = "topbar-actions";

      const themeBtn = document.createElement("button");
      themeBtn.id = "theme-toggle";
      themeBtn.type = "button";
      themeBtn.className = "btn btn-ghost btn-sm";

      const menuBtn = document.createElement("button");
      menuBtn.type = "button";
      menuBtn.className = "btn btn-ghost btn-sm nav-toggle";
      menuBtn.setAttribute("aria-expanded", "false");
      menuBtn.setAttribute("aria-controls", "main-nav");
      menuBtn.textContent = "Menu";
      menuBtn.addEventListener("click", () => {
        const open = nav.classList.toggle("open");
        menuBtn.setAttribute("aria-expanded", String(open));
        if (open) nav.querySelector("a")?.focus();
      });
      nav.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && nav.classList.contains("open")) {
          menuBtn.click();
          menuBtn.focus();
        }
      });

      actions.append(buildA11yMenu(), themeBtn, menuBtn);
      wrap.append(brand, nav, actions);
      header.appendChild(wrap);

      const subItems = SUBNAV_GROUPS.biblioteca.some(([h]) => h === page)
        ? SUBNAV_GROUPS.biblioteca
        : SUBNAV_GROUPS.sobre.some(([h]) => h === page)
          ? SUBNAV_GROUPS.sobre
          : null;
      if (subItems) {
        const subBar = document.createElement("nav");
        subBar.className = "subnav";
        subBar.setAttribute("aria-label", "Navegação da seção");
        const subWrap = document.createElement("div");
        subWrap.className = "container subnav-inner";
        subItems.forEach(([href, label]) => {
          const a = document.createElement("a");
          a.href = href;
          a.textContent = label;
          if (page === href) {
            a.className = "active";
            a.setAttribute("aria-current", "page");
          }
          subWrap.appendChild(a);
        });
        subBar.appendChild(subWrap);
        header.appendChild(subBar);
      }

      headerSlot.replaceWith(header);
    }

    const footerSlot = document.getElementById("site-footer");
    if (footerSlot) {
      const footer = document.createElement("footer");
      footer.className = "footer";
      const wrap = document.createElement("div");
      wrap.className = "container footer-grid";

      const left = document.createElement("div");
      const strong = document.createElement("strong");
      strong.textContent = "Kanex Snowball";
      const sub = document.createElement("p");
      sub.className = "muted";
      sub.style.margin = "0.2rem 0 0";
      sub.textContent = "Criado por um. Aprimorado por muitos. Construído para todos.";
      left.append(strong, sub);

      const right = document.createElement("div");
      right.className = "badge-row";
      [
        ["direcoes.html", "Direções visuais"],
        ["seguranca.html", "Segurança"],
        ["licencas.html", "Licenças"],
        ["https://github.com/Kanexxxxx/Kanex-Snowball", "GitHub"],
      ].forEach(([href, label]) => {
        const a = document.createElement("a");
        a.href = href;
        a.className = "btn btn-ghost btn-sm";
        a.textContent = label;
        if (href.startsWith("http")) { a.target = "_blank"; a.rel = "noopener noreferrer"; }
        right.appendChild(a);
      });
      wrap.append(left, right);
      footer.appendChild(wrap);
      footerSlot.replaceWith(footer);
    }

    // Tema claro/escuro persistido
    const root = document.documentElement;
    const saved = localStorage.getItem("snowball-theme");
    if (saved === "light" || saved === "dark") root.setAttribute("data-theme", saved);
    const tBtn = document.getElementById("theme-toggle");
    const syncLabel = () => {
      if (!tBtn) return;
      const dark = root.getAttribute("data-theme") !== "light";
      tBtn.textContent = dark ? "Claro" : "Escuro";
      tBtn.setAttribute("aria-label", dark ? "Ativar tema claro" : "Ativar tema escuro");
    };
    syncLabel();
    if (tBtn) {
      tBtn.addEventListener("click", () => {
        const next = root.getAttribute("data-theme") !== "light" ? "light" : "dark";
        root.setAttribute("data-theme", next);
        localStorage.setItem("snowball-theme", next);
        syncLabel();
      });
    }
  }

  /* 2. Abas e botões copiar globais */
  function bindInteractiveChrome() {
    document.querySelectorAll(".tabs").forEach((group) => {
      const buttons = [...group.querySelectorAll(".tab")];
      const panels = buttons.map((button) => document.getElementById("panel-" + button.dataset.tab));
      function select(index) {
        buttons.forEach((button, i) => {
          const selected = i === index;
          button.tabIndex = selected ? 0 : -1;
          button.setAttribute("aria-selected", String(selected));
          button.classList.toggle("active", selected);
          panels[i]?.classList.toggle("active", selected);
        });
      }
      buttons.forEach((button, index) => {
        const panel = panels[index];
        if (panel) {
          button.id = "tab-" + button.dataset.tab;
          button.setAttribute("aria-controls", panel.id);
          panel.setAttribute("role", "tabpanel");
          panel.setAttribute("aria-labelledby", button.id);
        }
        button.addEventListener("click", () => select(index));
      });
      select(Math.max(0, buttons.findIndex((button) => button.classList.contains("active"))));
      group.addEventListener("keydown", (event) => {
        const index = buttons.indexOf(event.target);
        if (index < 0) return;
        const next = {
          ArrowLeft: (index + buttons.length - 1) % buttons.length,
          ArrowRight: (index + 1) % buttons.length,
          Home: 0,
          End: buttons.length - 1,
        }[event.key];
        if (next === undefined) return;
        event.preventDefault();
        select(next);
        buttons[next].focus();
      });
    });

    document.querySelectorAll("[data-copy]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const el = document.getElementById(btn.dataset.copy);
        if (el) copyText(el.textContent.trim());
      });
    });
  }

  /* 3. A animação de fundo da abertura: toca sozinha, descansa no último quadro,
        some devagar e recomeça. Para fora da tela, com a aba escondida, com o botão de pausa
        ou quando a pessoa pediu menos movimento no sistema (aí fica só a imagem final). */
  /* O topo acompanha a descida: a bola rola no sulco e o topo fica mais compacto. */
  function initTopo() {
    const topo = document.querySelector(".topbar");
    if (!topo) return;
    let pedido = 0;
    const medir = () => {
      pedido = 0;
      const max = document.documentElement.scrollHeight - innerHeight;
      const y = scrollY;
      topo.style.setProperty("--progresso", max > 0 ? Math.min(1, y / max).toFixed(4) : "0");
      const limite = document.body.classList.contains("inicio") ? innerHeight * 0.55 : 8;
      topo.classList.toggle("rolando", y > limite);
    };
    addEventListener("scroll", () => { if (!pedido) pedido = requestAnimationFrame(medir); }, { passive: true });
    addEventListener("resize", medir);
    medir();
  }

  /* Blocos que aparecem ao chegar na tela. Sem JS ou com movimento reduzido, tudo já está visível. */
  function initRevela() {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window)) return;
    const alvos = [...document.querySelectorAll(
      "main > section:not(.page-hero):not(.abertura) h2, main > section:not(.page-hero):not(.abertura) .lead, main .glass-card, main .trilha-area, main blockquote, main .comecar-grade > *"
    )].slice(0, 90);
    if (!alvos.length) return;
    const vistos = new IntersectionObserver((entradas) => {
      entradas.forEach((e) => {
        if (!e.isIntersecting) return;
        e.target.classList.add("visto");
        vistos.unobserve(e.target);
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    alvos.forEach((el) => {
      const irmaos = el.parentElement ? [...el.parentElement.children].filter((c) => alvos.includes(c)) : [];
      el.style.setProperty("--atraso", Math.min(irmaos.indexOf(el), 5) * 90 + "ms");
      el.classList.add("surge");
      vistos.observe(el);
    });
    document.documentElement.classList.add("revela");
  }

  function initHeroVideo() {
    const video = document.getElementById("abertura-video");
    const botao = document.getElementById("abertura-pausa");
    if (!video) return;
    const menosMovimento = window.matchMedia("(prefers-reduced-motion: reduce)");
    let pausadoPelaPessoa = menosMovimento.matches;
    let visivel = true;
    let espera = null;

    function rotulo() {
      if (!botao) return;
      botao.textContent = pausadoPelaPessoa ? "Tocar a animação" : "Pausar a animação";
      botao.setAttribute("aria-pressed", String(pausadoPelaPessoa));
    }
    function tocar() {
      if (pausadoPelaPessoa || !visivel || document.hidden) return;
      const p = video.play();
      if (p && p.catch) p.catch(() => {});
    }
    video.addEventListener("ended", () => {
      // fica alguns segundos no quadro final, com a bola parada, e recomeça pelo céu
      clearTimeout(espera);
      espera = setTimeout(() => {
        video.classList.add("apagando");
        espera = setTimeout(() => {
          video.currentTime = 0;
          video.classList.remove("apagando");
          tocar();
        }, 900);
      }, 4500);
    });
    if (botao) {
      botao.addEventListener("click", () => {
        pausadoPelaPessoa = !pausadoPelaPessoa;
        if (pausadoPelaPessoa) { video.pause(); clearTimeout(espera); video.classList.remove("apagando"); }
        else if (video.ended) { video.currentTime = 0; tocar(); }
        else tocar();
        rotulo();
      });
    }
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([entry]) => {
        visivel = entry.isIntersecting;
        if (visivel) tocar(); else video.pause();
      }).observe(video);
    }
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) video.pause(); else tocar();
    });
    // Sem pedido de menos movimento, o vídeo só aparece quando começa a tocar: assim o pôster
    // (o quadro final) não pisca antes do floco cair.
    if (!menosMovimento.matches) {
      video.classList.add("esperando");
      video.addEventListener("playing", () => video.classList.remove("esperando"), { once: true });
    }
    rotulo();
    tocar();
  }

  /* 3a. O sulco do caminho de seis etapas: uma reta que passa pela base de cada bola
         (ajuste por mínimos quadrados), mais grossa à medida que a bola cresce.
         Redesenha quando a largura muda; abaixo de 960 px o CSS esconde o desenho. */
  function initTrilha() {
    const area = document.querySelector(".trilha-area");
    const svg = area && area.querySelector(".trilha-sulco");
    if (!svg) return;
    const NS = "http://www.w3.org/2000/svg";
    function desenhar() {
      const caixa = area.getBoundingClientRect();
      const elementos = [...area.querySelectorAll(".trilha .bola")];
      elementos.forEach((b) => { b.style.transform = ""; });
      const bolas = elementos.map((b) => {
        const r = b.getBoundingClientRect();
        return [r.left - caixa.left + r.width / 2, r.bottom - caixa.top - 1];
      });
      svg.replaceChildren();
      if (bolas.length < 2 || caixa.width < 10 || getComputedStyle(svg).display === "none") return;
      const n = bolas.length;
      const mx = bolas.reduce((s, p) => s + p[0], 0) / n, my = bolas.reduce((s, p) => s + p[1], 0) / n;
      const inc = bolas.reduce((s, p) => s + (p[0] - mx) * (p[1] - my), 0) / bolas.reduce((s, p) => s + (p[0] - mx) ** 2, 0);
      const y = (x) => my + inc * (x - mx);
      const w = caixa.width;
      // cada bola assenta exatamente na reta (afunda 2 px na neve)
      elementos.forEach((b, i) => { b.style.transform = `translateY(${(y(bolas[i][0]) - bolas[i][1] + 2).toFixed(1)}px)`; });
      svg.setAttribute("viewBox", `0 0 ${w} ${caixa.height}`);
      const forma = (nome, attrs) => { const el = document.createElementNS(NS, nome); Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v)); svg.appendChild(el); };
      const g0 = 3, g1 = 20;   // espessura no começo e no fim
      forma("polygon", { points: `0,${y(0)} ${w},${y(w)} ${w},${y(w) + g1} 0,${y(0) + g0}`, fill: "#9cb3cc" });
      forma("line", { x1: 0, y1: y(0) + 1.2, x2: w, y2: y(w) + 2, stroke: "#7690ae", "stroke-width": 2.5 });
      forma("line", { x1: 0, y1: y(0) + g0 + 1, x2: w, y2: y(w) + g1 + 1, stroke: "#ffffff", "stroke-width": 2.5 });
    }
    desenhar();
    if ("ResizeObserver" in window) new ResizeObserver(desenhar).observe(area);
    else window.addEventListener("resize", desenhar);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(desenhar);
  }

  /* 3b. Animação do Núcleo Snowball (princípios rossark-motion-skill: seeded(i), fora de fase, pausa fora da tela, reduced-motion = estático) */
  function initNucleusCanvas() {
    const canvas = document.getElementById("snowball-nucleus");
    if (!canvas || !canvas.getContext) return;
    const ctx = canvas.getContext("2d");
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const labels = ["Ideia", "Design", "Código", "Áudio", "3D", "QA", "Segurança", "Comunidade"];

    function seeded(i) {
      const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
      return x - Math.floor(x);
    }

    const nodes = labels.map((label, i) => ({
      label,
      ring: i === 0 ? 0 : 1 + (i % 2),
      angle0: (i * Math.PI * 2) / Math.max(1, labels.length - 1) + seeded(i) * 0.4,
      speed: (i % 2 === 0 ? 1 : -1) * (0.14 + seeded(i + 9) * 0.08),
      phase: seeded(i + 23) * Math.PI * 2,
      radius: i === 0 ? 22 : 6 + seeded(i + 4) * 3,
    }));

    let visible = true;
    let rafId = 0;
    let start = performance.now();

    function draw(now) {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const w = canvas.clientWidth || 380;
      const h = canvas.clientHeight || 270;
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      const t = reduced ? 0 : (now - start) / 1000;
      const cx = w / 2;
      const cy = h / 2;
      const r1 = Math.min(w, h) * 0.25;
      const r2 = Math.min(w, h) * 0.4;

      // Órbitas concêntricas
      [r1, r2].forEach((r, idx) => {
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.strokeStyle = idx === 0 ? "rgba(56,189,248,0.24)" : "rgba(165,243,252,0.13)";
        ctx.lineWidth = 1;
        ctx.stroke();
      });

      // Posições dos nós
      const pts = nodes.map((n, idx) => {
        if (idx === 0) {
          const breath = reduced ? 0 : Math.sin(t * 1.4) * 1.6;
          return { ...n, x: cx, y: cy, r: n.radius + breath };
        }
        const orbit = n.ring === 1 ? r1 : r2;
        const a = n.angle0 + t * n.speed;
        const bob = reduced ? 0 : Math.sin(t * 1.8 + n.phase) * 2.4;
        return { ...n, x: cx + Math.cos(a) * orbit, y: cy + Math.sin(a) * orbit + bob, r: n.radius };
      });

      // Conexões do núcleo para especialistas
      pts.slice(1).forEach((p) => {
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(p.x, p.y);
        ctx.strokeStyle = "rgba(56, 189, 248, 0.22)";
        ctx.lineWidth = 1.2;
        ctx.stroke();
      });

      // Núcleo central
      const grad = ctx.createRadialGradient(cx, cy, 4, cx, cy, 42);
      grad.addColorStop(0, "rgba(165, 243, 252, 0.95)");
      grad.addColorStop(0.5, "rgba(56, 189, 248, 0.35)");
      grad.addColorStop(1, "rgba(56, 189, 248, 0)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx, cy, 42, 0, Math.PI * 2);
      ctx.fill();

      ctx.beginPath();
      ctx.arc(cx, cy, pts[0].r, 0, Math.PI * 2);
      ctx.fillStyle = "#38bdf8";
      ctx.fill();
      ctx.fillStyle = "#04101c";
      ctx.font = "700 11px Inter, system-ui, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("IDEIA", cx, cy);

      // Especialistas orbitais
      pts.slice(1).forEach((p) => {
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = p.ring === 1 ? "#a5f3fc" : "#34d399";
        ctx.fill();
        ctx.fillStyle = "#d9f2ff";
        ctx.font = "600 11px Inter, system-ui, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(p.label, p.x, p.y - p.r - 8);
      });

      if (!reduced && visible && !document.hidden) {
        rafId = requestAnimationFrame(draw);
      }
    }

    if ("IntersectionObserver" in window) {
      const obs = new IntersectionObserver((entries) => {
        visible = entries[0].isIntersecting;
        if (visible && !reduced && !rafId) rafId = requestAnimationFrame(draw);
        if (!visible && rafId) { cancelAnimationFrame(rafId); rafId = 0; }
      });
      obs.observe(canvas);
    }
    document.addEventListener("visibilitychange", () => {
      if (document.hidden && rafId) { cancelAnimationFrame(rafId); rafId = 0; }
      else if (!document.hidden && visible && !reduced && !rafId) rafId = requestAnimationFrame(draw);
    });
    draw(performance.now());
  }

  /* 4. Carregadores dedicados por página */
  function initSkillsPage() {
    const grid = document.getElementById("skills-grid");
    if (!grid) return;
    const search = document.getElementById("skills-search");
    const pillsWrap = document.getElementById("skills-categories");
    const countEl = document.getElementById("skills-count");
    const backdrop = document.getElementById("skill-drawer-backdrop");
    const drawerBody = document.getElementById("skill-drawer-body");
    const closeBtn = document.getElementById("skill-drawer-close");

    let allSkills = [];
    let activeCat = "Todas";

    let previousFocus;
    const outsideDrawer = [...document.querySelectorAll("body > main, body > .topbar, body > .footer, body > .skip-link")];
    function openDetail(sk) {
      previousFocus = document.activeElement;
      if (!backdrop || !drawerBody) return;
      drawerBody.textContent = "";
      const h2 = document.createElement("h2");
      h2.textContent = sk.nome;
      const bRow = document.createElement("div");
      bRow.className = "badge-row";
      [sk.categoria_dominio, "Maturidade N" + sk.maturidade, "Licença: " + sk.licenca].forEach((t) => {
        const b = document.createElement("span");
        b.className = "badge";
        b.textContent = t;
        bRow.appendChild(b);
      });
      const desc = document.createElement("p");
      desc.textContent = sk.uso;

      const meta = document.createElement("dl");
      meta.style.margin = "0";
      [
        ["Origem", sk.origem],
        ["Compatibilidade", sk.compatibilidade],
        ["Validação", sk.validacao],
        ["Pacotes relacionados", (sk.pacotes || []).join(", ") || "Instalação avulsa"],
      ].forEach(([k, v]) => {
        const dt = document.createElement("dt");
        dt.style.fontWeight = "700";
        dt.style.marginTop = "0.6rem";
        dt.textContent = k;
        const dd = document.createElement("dd");
        dd.className = "muted";
        dd.style.margin = "0.15rem 0 0";
        dd.textContent = v;
        meta.append(dt, dd);
      });

      const cmd = document.createElement("div");
      cmd.className = "cmd-strip";
      const code = document.createElement("code");
      code.textContent = sk.comando_cli;
      const cp = document.createElement("button");
      cp.type = "button";
      cp.className = "btn btn-sm";
      cp.textContent = "Copiar";
      cp.addEventListener("click", () => copyText(sk.comando_cli));
      cmd.append(code, cp);

      const link = document.createElement("a");
      link.href = resolveSourceUrl(sk.fonte);
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.className = "btn btn-primary";
      link.textContent = "Abrir SKILL.md no GitHub";

      drawerBody.append(h2, bRow, desc, meta, cmd, link);
      backdrop.classList.add("open");
      outsideDrawer.forEach((element) => { element.inert = true; });
      if (closeBtn) closeBtn.focus();
    }

    if (closeBtn && backdrop) {
      function close() {
        backdrop.classList.remove("open");
        outsideDrawer.forEach((element) => { element.inert = false; });
        previousFocus?.focus();
      }
      closeBtn.addEventListener("click", close);
      backdrop.addEventListener("click", e => { if (e.target === backdrop) close(); });
      backdrop.addEventListener("keydown", e => {
        if (e.key === "Escape") close();
        if (e.key !== "Tab") return;
        const links = [...backdrop.querySelectorAll("button, a[href]")];
        const edge = e.shiftKey ? links[0] : links[links.length - 1];
        if (document.activeElement === edge) {
          e.preventDefault();
          (e.shiftKey ? links[links.length - 1] : links[0]).focus();
        }
      });
    }

    function render() {
      const q = search ? search.value : "";
      const base = tokenize(q);
      const syns = expandWords(base);
      const filtered = allSkills
        .map((sk) => {
          if (activeCat !== "Todas" && sk.categoria_dominio !== activeCat) return null;
          if (!base.length) return { score: 1 + (sk.maturidade || 0) * 0.1, sk };
          const nNome = norm(sk.nome);
          const nCat = norm(sk.categoria_dominio);
          const nUso = norm(sk.uso);
          const all = `${nNome} ${nCat} ${nUso}`;
          let sc = 0;
          base.forEach((w) => {
            if (nNome.includes(w)) sc += 5;
            if (nCat.includes(w)) sc += 3;
            if (nUso.includes(w)) sc += 2;
          });
          syns.forEach((s) => { if (all.includes(s)) sc += 1.2; });
          return sc > 0 ? { score: sc, sk } : null;
        })
        .filter(Boolean)
        .sort((a, b) => b.score - a.score || a.sk.nome.localeCompare(b.sk.nome));

      if (countEl) countEl.textContent = filtered.length
        ? `${filtered.length} de ${allSkills.length} skills. Selecione um nome para abrir a ficha.`
        : "Nenhuma skill encontrada. Tente outra busca ou categoria.";
      grid.textContent = "";
      filtered.forEach(({ sk }) => {
        const card = document.createElement("article");
        card.className = "glass-card";

        const badges = document.createElement("div");
        badges.className = "badge-row";
        const b1 = document.createElement("span");
        b1.className = "badge";
        b1.textContent = sk.categoria_dominio;
        const b2 = document.createElement("span");
        b2.className = "badge badge-emerald";
        b2.textContent = sk.licenca;
        badges.append(b1, b2);

        const h3 = document.createElement("h3");
        const detail = document.createElement("button");
        detail.type = "button";
        detail.className = "skill-detail";
        detail.textContent = sk.nome;
        detail.setAttribute("aria-haspopup", "dialog");
        detail.addEventListener("click", () => openDetail(sk));
        h3.appendChild(detail);
        const p = document.createElement("p");
        p.className = "muted";
        p.textContent = sk.uso.slice(0, 165) + (sk.uso.length > 165 ? "…" : "");

        const cmd = document.createElement("div");
        cmd.className = "cmd-strip";
        const code = document.createElement("code");
        code.textContent = sk.comando_cli;
        const cp = document.createElement("button");
        cp.type = "button";
        cp.className = "btn btn-sm";
        cp.textContent = "Copiar";
        cp.addEventListener("click", (e) => { e.stopPropagation(); copyText(sk.comando_cli); });
        cmd.append(code, cp);

        card.append(badges, h3, p, cmd);
        grid.appendChild(card);
      });
    }

    fetch("data/skills.json")
      .then((r) => r.json())
      .then((data) => {
        allSkills = data.skills || [];
        const categories = [...new Set(allSkills.map((s) => s.categoria_dominio))].sort((a, b) => a.localeCompare(b, "pt-BR"));
        const cats = ["Todas", ...categories];
        if (pillsWrap) {
          cats.forEach((c) => {
            const b = document.createElement("button");
            b.type = "button";
            b.className = "pill" + (c === "Todas" ? " active" : "");
            b.textContent = c;
            b.setAttribute("aria-pressed", String(c === "Todas"));
            b.addEventListener("click", () => {
              activeCat = c;
              pillsWrap.querySelectorAll(".pill").forEach((item) => {
                item.classList.toggle("active", item === b);
                item.setAttribute("aria-pressed", String(item === b));
              });
              render();
            });
            pillsWrap.appendChild(b);
          });
        }
        render();
      })
      .catch(() => { if (countEl) countEl.textContent = "Não foi possível carregar data/skills.json."; });

    if (search) search.addEventListener("input", render);
  }

  function initAgentsPage() {
    const grid = document.getElementById("agents-grid");
    if (!grid) return;
    const pills = document.getElementById("agents-archetypes");
    const countEl = document.getElementById("agents-count");
    let all = [];
    let active = "Todos";

    function render() {
      const list = active === "Todos" ? all : all.filter((a) => a.arquetipo === active);
      if (countEl) countEl.textContent = `${list.length} especialista(s) exibidos de ${all.length}.`;
      grid.textContent = "";
      list.forEach((ag) => {
        const card = document.createElement("article");
        card.className = `glass-card arch-${ag.cor || "cyan"}`;
        const bRow = document.createElement("div");
        bRow.className = "badge-row";
        const b = document.createElement("span");
        b.className = "badge";
        b.textContent = ag.arquetipo;
        bRow.appendChild(b);

        const h3 = document.createElement("h3");
        const link = document.createElement("a");
        link.href = resolveSourceUrl(ag.fonte);
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = ag.nome;
        h3.appendChild(link);

        const p = document.createElement("p");
        p.className = "muted";
        p.textContent = ag.uso;

        const lim = document.createElement("p");
        lim.className = "muted";
        lim.style.fontSize = "0.82rem";
        lim.textContent = `Pacotes: ${(ag.pacotes || []).join(", ") || "uso direto"} · Limite: papel orientador, não substitui validação humana.`;

        const cmd = document.createElement("div");
        cmd.className = "cmd-strip";
        const code = document.createElement("code");
        code.textContent = ag.comando_cli;
        const cp = document.createElement("button");
        cp.type = "button";
        cp.className = "btn btn-sm";
        cp.textContent = "Copiar";
        cp.addEventListener("click", () => copyText(ag.comando_cli));
        cmd.append(code, cp);

        card.append(bRow, h3, p, lim, cmd);
        grid.appendChild(card);
      });
    }

    fetch("data/agentes.json")
      .then((r) => r.json())
      .then((d) => {
        all = d.agentes || [];
        const groups = ["Todos", ...new Set(all.map((a) => a.arquetipo))];
        if (pills) {
          groups.forEach((g) => {
            const b = document.createElement("button");
            b.type = "button";
            b.className = "pill" + (g === "Todos" ? " active" : "");
            b.textContent = g;
            b.setAttribute("aria-pressed", String(g === "Todos"));
            b.addEventListener("click", () => {
              active = g;
              pills.querySelectorAll(".pill").forEach((item) => {
                item.classList.toggle("active", item === b);
                item.setAttribute("aria-pressed", String(item === b));
              });
              render();
            });
            pills.appendChild(b);
          });
        }
        render();
      });
  }

  function initModelsPage() {
    const grid = document.getElementById("models-grid");
    if (!grid) return;
    const vramSel = document.getElementById("filter-vram");
    const ramSel = document.getElementById("filter-ram");
    const budgetSel = document.getElementById("filter-budget");
    const countEl = document.getElementById("models-count");
    let all = [];

    function render() {
      const vram = Number(vramSel ? vramSel.value : 99);
      const ram = Number(ramSel ? ramSel.value : 99);
      const freeOnly = budgetSel && budgetSel.value === "zero";

      const list = all.filter((m) => {
        if (freeOnly && m.tipo_execucao === "api-paga") return false;
        if (m.tipo_execucao === "local" && (Number(m.vram_min_gb || 0) > vram || Number(m.ram_min_gb || 0) > ram)) return false;
        return true;
      });
      if (countEl) countEl.textContent = `${list.length} modelo(s) compatíveis com o perfil escolhido (de ${all.length} fichas técnicas).`;
      grid.textContent = "";
      list.forEach((m) => {
        const card = document.createElement("article");
        card.className = "glass-card";
        const bRow = document.createElement("div");
        bRow.className = "badge-row";
        [m.categoria, m.tipo_execucao, `VRAM >= ${m.vram_min_gb} GB`, `RAM >= ${m.ram_min_gb} GB`].forEach((t, i) => {
          const b = document.createElement("span");
          b.className = i === 1 && m.tipo_execucao === "local" ? "badge badge-emerald" : "badge";
          b.textContent = t;
          bRow.appendChild(b);
        });
        const h3 = document.createElement("h3");
        const a = document.createElement("a");
        a.href = m.fonte_oficial;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = m.nome;
        h3.appendChild(a);

        const lic = document.createElement("p");
        lic.className = "muted";
        lic.textContent = `Código: ${m.licenca_codigo} | Pesos: ${m.licenca_pesos} | Uso comercial: ${m.uso_comercial_resultados}`;

        const lim = document.createElement("p");
        lim.className = "muted";
        lim.textContent = `Limitações: ${m.limitacoes}`;

        const cmd = document.createElement("div");
        cmd.className = "cmd-strip";
        const code = document.createElement("code");
        code.textContent = m.comando_referencia || m.fonte_oficial;
        cmd.appendChild(code);

        card.append(bRow, h3, lic, lim, cmd);
        grid.appendChild(card);
      });
    }

    fetch("data/modelos.json")
      .then((r) => r.json())
      .then((d) => { all = d.modelos || []; render(); });
    [vramSel, ramSel, budgetSel].forEach((el) => el && el.addEventListener("change", render));
  }

  function initPacksPage() {
    const grid = document.getElementById("packs-grid");
    if (!grid) return;
    const search = document.getElementById("packs-search");
    const countEl = document.getElementById("packs-count");
    let all = [];

    function render() {
      const q = norm(search ? search.value : "");
      const list = !q ? all : all.filter((p) => norm(`${p.id} ${p.objetivo} ${p.skills.join(" ")} ${p.agentes.join(" ")}`).includes(q));
      if (countEl) countEl.textContent = `${list.length} pacote(s) orientados por objetivo humano.`;
      grid.textContent = "";
      list.forEach((p) => {
        const card = document.createElement("article");
        card.className = "glass-card";
        const bRow = document.createElement("div");
        bRow.className = "badge-row";
        [`${p.total_skills} skills`, `${p.total_agentes} especialistas`].forEach((t) => {
          const b = document.createElement("span");
          b.className = "badge";
          b.textContent = t;
          bRow.appendChild(b);
        });
        const h3 = document.createElement("h3");
        h3.textContent = p.id;
        const obj = document.createElement("p");
        obj.textContent = p.objetivo;
        const inc = document.createElement("p");
        inc.className = "muted";
        inc.style.fontSize = "0.82rem";
        inc.textContent = `Inclui: ${p.skills.slice(0, 6).join(", ")}${p.skills.length > 6 ? "…" : ""}`;

        const cmd = document.createElement("div");
        cmd.className = "cmd-strip";
        const code = document.createElement("code");
        code.textContent = p.comando_cli;
        const cp = document.createElement("button");
        cp.type = "button";
        cp.className = "btn btn-sm";
        cp.textContent = "Copiar";
        cp.addEventListener("click", () => copyText(p.comando_cli));
        cmd.append(code, cp);

        card.append(bRow, h3, obj, inc, cmd);
        grid.appendChild(card);
      });
    }

    fetch("data/pacotes.json").then((r) => r.json()).then((d) => { all = d.pacotes || []; render(); });
    if (search) search.addEventListener("input", render);
  }

  function initToolsPage() {
    const grid = document.getElementById("tools-grid");
    if (!grid) return;
    fetch("data/ferramentas.json").then((r) => r.json()).then((d) => {
      (d.ferramentas || []).forEach((t) => {
        const card = document.createElement("article");
        card.className = "glass-card";
        const b = document.createElement("span");
        b.className = "badge";
        b.textContent = t.categoria;
        const h3 = document.createElement("h3");
        const a = document.createElement("a");
        a.href = resolveSourceUrl(t.fonte);
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = t.nome;
        h3.appendChild(a);
        const p = document.createElement("p");
        p.className = "muted";
        p.textContent = t.uso;
        card.append(b, h3, p);
        grid.appendChild(card);
      });
    });
  }

  function initKnowledgePage() {
    const grid = document.getElementById("knowledge-grid");
    if (!grid) return;
    fetch("data/conhecimento.json").then((r) => r.json()).then((d) => {
      (d.conhecimentos || []).forEach((k) => {
        const card = document.createElement("article");
        card.className = "glass-card";
        const bRow = document.createElement("div");
        bRow.className = "badge-row";
        [`Camada ${k.camada}`, k.dominio, k.nivel_evidencia].forEach((txt) => {
          const b = document.createElement("span");
          b.className = "badge";
          b.textContent = txt;
          bRow.appendChild(b);
        });
        const h3 = document.createElement("h3");
        h3.textContent = k.titulo;
        const prob = document.createElement("p");
        prob.className = "muted";
        prob.textContent = `Problema: ${k.problema}`;
        const res = document.createElement("p");
        res.textContent = k.resumo;
        const lim = document.createElement("p");
        lim.className = "muted";
        lim.style.fontSize = "0.84rem";
        lim.textContent = `Limitações: ${k.limitacoes}`;
        card.append(bRow, h3, prob, res, lim);
        grid.appendChild(card);
      });
    });
  }

  /* 5. Métricas reais da API pública do GitHub + totais do catálogo */
  function initLiveMetrics() {
    if (document.querySelector("[data-total]")) {
      fetch("data/catalogo.json")
        .then((r) => r.json())
        .then((d) => {
          const t = d.totais || {};
          document.querySelectorAll("[data-total]").forEach((el) => {
            const k = el.dataset.total;
            if (t[k] !== undefined) el.textContent = String(t[k]);
          });
        })
        .catch(() => {});
    }

    if (document.getElementById("m-stars") || document.getElementById("m-updated")) {
      fetch(REPO_API, { headers: { Accept: "application/vnd.github+json" } })
        .then((r) => (r.ok ? r.json() : Promise.reject(new Error("HTTP " + r.status))))
        .then((repo) => {
          const set = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v); };
          set("m-stars", repo.stargazers_count ?? "—");
          set("m-forks", repo.forks_count ?? "—");
          set("m-issues", repo.open_issues_count ?? "—");
          if (repo.pushed_at) set("m-updated", `Último envio ao repositório: ${new Date(repo.pushed_at).toLocaleDateString("pt-BR")}`);
        })
        .catch(() => {
          const el = document.getElementById("m-updated");
          if (el) el.textContent = "API do GitHub indisponível no momento (nenhum número fabricado).";
        });
    }
  }

  /* 6. Demonstrador Generativo Crystallization Accretion + Seletor Vivo das 3 Direções (direcoes.html) */
  function initDirectionsDemo() {
    const canvas = document.getElementById("accretion-canvas");
    if (!canvas || !canvas.getContext) return;
    const ctx = canvas.getContext("2d");
    const dirSel = document.getElementById("demo-direction");
    const seedInput = document.getElementById("demo-seed");
    const densInput = document.getElementById("demo-density");
    const seedVal = document.getElementById("demo-seed-val");
    const densVal = document.getElementById("demo-density-val");
    const stage = document.getElementById("demo-stage");
    const titleEl = document.getElementById("demo-title");
    const subEl = document.getElementById("demo-subtitle");
    const descEl = document.getElementById("demo-desc");
    const motion = window.matchMedia("(prefers-reduced-motion: reduce)");

    const META = {
      aurora: {
        cls: "dir-preview dir-a",
        title: "Direção A — Aurora Glacial",
        sub: "Estúdio criativo escuro com vidro especular e movimento calmo",
        desc: "Estúdio escuro com contraste editorial e movimento calmo. Equilibra impacto autoral no hero com alternância imediata para modo claro.",
        bg: "#071424", ring: "rgba(56,189,248,0.22)", link: "rgba(165,243,252,0.18)", core: "#38bdf8", p1: "#a5f3fc", p2: "#34d399",
      },
      blueprint: {
        cls: "dir-preview dir-b",
        title: "Direção B — Blueprint Técnico Polar",
        sub: "Grade milimetrada, linhas técnicas precisas e foco em engenharia",
        desc: "Prioriza densidade informacional, comandos CLI e contraste de planta técnica para engenheiros e times de automação.",
        bg: "#08111e", ring: "rgba(96,165,250,0.34)", link: "rgba(96,165,250,0.28)", core: "#60a5fa", p1: "#93c5fd", p2: "#38bdf8",
      },
      editorial: {
        cls: "dir-preview dir-c",
        title: "Direção C — Papel Ártico Editorial",
        sub: "Fundo claro luminoso com contraste de revista técnica",
        desc: "Maximiza legibilidade diurna, espaço negativo e acolhimento imediato para criadores e iniciantes fora do terminal.",
        bg: "#f1f5f9", ring: "rgba(3,105,161,0.24)", link: "rgba(3,105,161,0.18)", core: "#0369a1", p1: "#0284c7", p2: "#047857",
      },
    };

    function prng(seed, i) {
      const x = Math.sin((seed * 19.17) + (i * 127.1) + 311.7) * 43758.5453;
      return x - Math.floor(x);
    }

    let raf = 0;
    let visible = true;
    const t0 = performance.now();

    function syncMeta() {
      const mode = dirSel ? dirSel.value : "aurora";
      const m = META[mode] || META.aurora;
      if (stage) stage.className = m.cls;
      if (titleEl) titleEl.textContent = m.title;
      if (subEl) subEl.textContent = m.sub;
      if (descEl) descEl.textContent = m.desc;
      if (seedVal && seedInput) seedVal.textContent = seedInput.value;
      if (densVal && densInput) densVal.textContent = densInput.value;
    }

    function draw(now) {
      raf = 0;
      const reduced = motion.matches;
      const mode = dirSel ? dirSel.value : "aurora";
      const m = META[mode] || META.aurora;
      const seed = Number(seedInput ? seedInput.value : 42);
      const count = Number(densInput ? densInput.value : 48);
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const w = canvas.clientWidth || 420;
      const h = canvas.clientHeight || 230;
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = m.bg;
      ctx.fillRect(0, 0, w, h);

      const t = reduced ? 0 : (now - t0) / 1000;
      const cx = w / 2;
      const cy = h / 2;
      const maxR = Math.min(w, h) * 0.42;

      for (let r = 1; r <= 3; r++) {
        ctx.beginPath();
        ctx.arc(cx, cy, (maxR * r) / 3, 0, Math.PI * 2);
        ctx.strokeStyle = m.ring;
        ctx.lineWidth = 1;
        ctx.stroke();
      }

      const pts = [];
      for (let i = 0; i < count; i++) {
        const ringFrac = 0.22 + prng(seed, i * 3 + 1) * 0.78;
        const a0 = prng(seed, i * 3 + 2) * Math.PI * 2;
        const speed = (i % 2 === 0 ? 1 : -1) * (0.08 + prng(seed, i * 3 + 3) * 0.14);
        const angle = a0 + t * speed;
        const r = maxR * ringFrac + (reduced ? 0 : Math.sin(t * 1.1 + i) * 2.5);
        pts.push({ x: cx + Math.cos(angle) * r, y: cy + Math.sin(angle) * r, rad: 2 + prng(seed, i * 5) * 2.5, c: i % 3 === 0 ? m.p2 : m.p1 });
      }

      ctx.strokeStyle = m.link;
      ctx.lineWidth = 0.9;
      for (let i = 0; i < pts.length; i++) {
        for (let j = i + 1; j < pts.length; j++) {
          const dx = pts[i].x - pts[j].x;
          const dy = pts[i].y - pts[j].y;
          if (dx * dx + dy * dy < 2300) {
            ctx.beginPath();
            ctx.moveTo(pts[i].x, pts[i].y);
            ctx.lineTo(pts[j].x, pts[j].y);
            ctx.stroke();
          }
        }
      }
      pts.forEach((p) => {
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.rad, 0, Math.PI * 2);
        ctx.fillStyle = p.c;
        ctx.fill();
      });

      ctx.beginPath();
      ctx.arc(cx, cy, 13, 0, Math.PI * 2);
      ctx.fillStyle = m.core;
      ctx.fill();

      if (!reduced && visible && !document.hidden) raf = requestAnimationFrame(draw);
    }

    function refresh() {
      cancelAnimationFrame(raf);
      syncMeta();
      draw(performance.now());
    }
    [dirSel, seedInput, densInput].forEach((el) => el?.addEventListener("input", refresh));
    motion.addEventListener("change", refresh);
    document.addEventListener("visibilitychange", refresh);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        refresh();
      }).observe(canvas);
    }
    refresh();
  }

  const docsSearch = document.getElementById("docs-search");
  if (docsSearch) {
    docsSearch.addEventListener("input", () => {
      const words = tokenize(docsSearch.value);
      let total = 0;
      document.querySelectorAll("#docs-guides article").forEach(card => {
        let visible = false;
        card.querySelectorAll("li").forEach(row => {
          const subject = norm(card.querySelector("h3").textContent + " " + row.textContent);
          row.hidden = !words.every(word => subject.includes(word));
          if (!row.hidden) { total++; visible = true; }
        });
        card.hidden = !visible;
      });
      document.getElementById("docs-count").textContent = total ? total + " guias encontrados." : "Nenhum guia encontrado. Tente outra palavra.";
    });
  }
  mountShell();
  mountVLibras();
  bindInteractiveChrome();
  initHeroVideo();
  initTrilha();
  initTopo();
  initRevela();
  initNucleusCanvas();
  initDirectionsDemo();
  initSkillsPage();
  initAgentsPage();
  initModelsPage();
  initPacksPage();
  initToolsPage();
  initKnowledgePage();
  initLiveMetrics();
})();
