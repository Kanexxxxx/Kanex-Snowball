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

  const NAV_DICAS = {
    "catalogo.html": "um setor por vez, com custo e licença",
    "skills.html": "skills, especialistas, modelos e pacotes",
    "instalar.html": "uma linha no terminal",
    "documentacao.html": "guias por tipo de projeto",
    "comunidade.html": "conte como foi o seu",
    "sobre.html": "quem fez, o que mudou, licença",
  };

  const SUBNAV_GROUPS = {
    biblioteca: [
      ["catalogo.html", "Catálogo completo"],
      ["skills.html", "Skills"],
      ["agentes.html", "Especialistas"],
      ["modelos.html", "Modelos de IA"],
      ["pacotes.html", "Pacotes"],
      ["ferramentas.html", "Ferramentas externas"],
      ["conhecimento.html", "Conhecimento"],
    ],
    sobre: [
      ["sobre.html", "Quem fez e como"],
      ["atualizacoes.html", "O que mudou"],
      ["seguranca.html", "Segurança"],
      ["licencas.html", "Licenças"],
      ["direcoes.html", "Direções visuais"],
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

  const MENOS_MOVIMENTO = matchMedia("(prefers-reduced-motion: reduce)");

  /* Troca de estado com transição (View Transitions). Sem suporte ou com movimento reduzido, troca direto. */
  function transicao(trocar) {
    if (!document.startViewTransition || MENOS_MOVIMENTO.matches || document.hidden) { trocar(); return null; }
    // .vt-local: a página fica parada; só o que tem nome (fichas, gaveta) se move
    document.documentElement.classList.add("vt-local");
    const vt = document.startViewTransition(trocar);
    vt.finished.finally(() => document.documentElement.classList.remove("vt-local"));
    return vt;
  }

  /* Um punhado de flocos que saltam do botão: a confirmação visual de que algo foi copiado. */
  function soltarFlocos(origem) {
    if (MENOS_MOVIMENTO.matches || !origem || !origem.getBoundingClientRect) return;
    const r = origem.getBoundingClientRect();
    if (!r.width) return;
    const caixa = document.createElement("span");
    caixa.className = "flocos";
    caixa.setAttribute("aria-hidden", "true");
    caixa.style.left = r.left + r.width / 2 + "px";
    caixa.style.top = r.top + r.height / 2 + "px";
    for (let i = 0; i < 9; i++) {
      const f = document.createElement("i");
      const ang = (-150 + i * 15 + (i % 2 ? 6 : -6)) * Math.PI / 180;
      const dist = 26 + (i * 7) % 22;
      f.style.setProperty("--dx", (Math.cos(ang) * dist).toFixed(1) + "px");
      f.style.setProperty("--dy", (Math.sin(ang) * dist).toFixed(1) + "px");
      f.style.setProperty("--t", 520 + (i * 53) % 260 + "ms");
      f.style.setProperty("--s", (0.6 + (i % 3) * 0.25).toFixed(2));
      caixa.appendChild(f);
    }
    document.body.appendChild(caixa);
    setTimeout(() => caixa.remove(), 900);
  }

  function copyText(text) {
    const origem = document.activeElement && document.activeElement.tagName === "BUTTON" ? document.activeElement : null;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => { showToast("Copiado!"); soltarFlocos(origem); }).catch(() => showToast("Selecione e copie manualmente."));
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
      // No celular e no tablet o menu vira uma gaveta que sobe de baixo, perto do polegar;
      // cada destino ganha uma linha dizendo o que tem lá (só aparece na gaveta).
      const titulo = document.createElement("p");
      titulo.className = "nav-titulo";
      titulo.setAttribute("aria-hidden", "true");
      titulo.innerHTML = '<span class="nav-pegador"></span>Para onde?';
      nav.appendChild(titulo);
      NAV_ITEMS.forEach(([href, label, group]) => {
        const a = document.createElement("a");
        a.href = href;
        a.textContent = label;
        if (NAV_DICAS[href]) {
          const dica = document.createElement("small");
          dica.className = "nav-dica";
          dica.textContent = NAV_DICAS[href];
          a.appendChild(dica);
        }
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
      const veu = document.createElement("div");
      veu.className = "nav-veu";
      veu.setAttribute("aria-hidden", "true");
      const abrirMenu = (open) => {
        nav.classList.toggle("open", open);
        veu.classList.toggle("open", open);
        document.documentElement.classList.toggle("menu-aberto", open);
        menuBtn.setAttribute("aria-expanded", String(open));
        menuBtn.textContent = open ? "Fechar" : "Menu";
        nav.style.removeProperty("--arrasto");
        if (open) nav.querySelector("a")?.focus({ preventScroll: true });
      };
      menuBtn.addEventListener("click", () => abrirMenu(!nav.classList.contains("open")));
      veu.addEventListener("click", () => { abrirMenu(false); menuBtn.focus(); });
      document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && nav.classList.contains("open")) {
          abrirMenu(false);
          menuBtn.focus();
        }
      });
      // a gaveta desce com o dedo: arrastar para baixo mais de 70 px fecha
      let inicioY = null;
      nav.addEventListener("pointerdown", (e) => {
        if (!nav.classList.contains("open") || e.pointerType === "mouse") return;
        inicioY = e.clientY;
      });
      nav.addEventListener("pointermove", (e) => {
        if (inicioY === null) return;
        const dy = Math.max(0, e.clientY - inicioY);
        if (dy > 6) nav.style.setProperty("--arrasto", dy + "px");
      });
      const soltar = (e) => {
        if (inicioY === null) return;
        const dy = e.clientY - inicioY;
        inicioY = null;
        if (dy > 70) abrirMenu(false);
        else nav.style.removeProperty("--arrasto");
      };
      nav.addEventListener("pointerup", soltar);
      nav.addEventListener("pointercancel", soltar);
      // ao passar para a tela larga com a gaveta aberta, ela fecha sozinha
      matchMedia("(min-width: 961px)").addEventListener("change", (m) => { if (m.matches) abrirMenu(false); });

      actions.append(buildA11yMenu(), themeBtn, menuBtn);
      wrap.append(brand, nav, actions);
      header.append(wrap, veu);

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
      // Rodapé: o pé do morro. A bola chegou ao fim da descida; "Subir o morro" leva de volta ao topo.
      const footer = document.createElement("footer");
      footer.className = "footer";
      const wrap = document.createElement("div");
      wrap.className = "container rodape";

      const marca = document.createElement("div");
      marca.className = "rodape-marca";
      const nome = document.createElement("a");
      nome.className = "brand";
      nome.href = "index.html";
      const ic = document.createElement("span");
      ic.className = "brand-crystal";
      ic.setAttribute("aria-hidden", "true");
      const tn = document.createElement("span");
      tn.textContent = "Kanex Snowball";
      nome.append(ic, tn);
      const frase = document.createElement("p");
      frase.textContent = "Para a ideia que você já começou e largou no meio. A IA que você já usa pergunta antes de construir e vai junto até existir um link para mandar a alguém. De graça.";
      marca.append(nome, frase);

      const colunas = document.createElement("nav");
      colunas.className = "rodape-colunas";
      colunas.setAttribute("aria-label", "Mapa do portal");
      [
        ["Começar", [["instalar.html", "Instalação"], ["documentacao.html", "Documentação"], ["index.html#comecar", "Começar pelo chat"], ["comunidade.html", "Contar como foi"]]],
        ["Biblioteca", [["catalogo.html", "Catálogo por setores"], ["skills.html", "Skills"], ["agentes.html", "Especialistas"], ["pacotes.html", "Pacotes"], ["modelos.html", "Modelos de IA"]]],
        ["O projeto", [["sobre.html", "Quem fez e como"], ["atualizacoes.html", "O que mudou"], ["seguranca.html", "Segurança"], ["licencas.html", "Licenças e créditos"], ["https://github.com/Kanexxxxx/Kanex-Snowball", "Código no GitHub"]]],
      ].forEach(([titulo, links]) => {
        const col = document.createElement("div");
        const h = document.createElement("p");
        h.className = "rodape-titulo";
        h.textContent = titulo;
        const ul = document.createElement("ul");
        links.forEach(([href, rot]) => {
          const li = document.createElement("li");
          const a = document.createElement("a");
          a.href = href;
          a.textContent = rot;
          if (href.startsWith("http")) { a.target = "_blank"; a.rel = "noopener noreferrer"; }
          if (href === page) a.setAttribute("aria-current", "page");
          li.appendChild(a);
          ul.appendChild(li);
        });
        col.append(h, ul);
        colunas.appendChild(col);
      });
      wrap.append(marca, colunas);

      const chao = document.createElement("div");
      chao.className = "rodape-chao";
      chao.innerHTML = '<svg viewBox="0 0 1200 120" preserveAspectRatio="none" aria-hidden="true" focusable="false">' +
        '<path d="M0 34 C 260 40 520 62 820 84 S 1100 100 1200 102 V120 H0 Z" fill="#9cb3cc"/>' +
        '<path d="M0 40 C 260 46 520 68 820 90 S 1100 106 1200 108 V120 H0 Z" fill="var(--chao-rodape)"/></svg>';
      const bola = document.createElement("span");
      bola.className = "rodape-bola";
      bola.setAttribute("aria-hidden", "true");
      const lema = document.createElement("p");
      lema.className = "rodape-lema";
      lema.textContent = "Criado por Kanex. Melhorado por quem chegou até o fim e contou como foi.";
      const subir = document.createElement("button");
      subir.type = "button";
      subir.className = "rodape-subir";
      subir.textContent = "Subir o morro";
      subir.addEventListener("click", () => {
        const parado = matchMedia("(prefers-reduced-motion: reduce)").matches;
        footer.classList.add("subindo");
        setTimeout(() => {
          scrollTo({ top: 0, behavior: parado ? "auto" : "smooth" });
          (document.querySelector("main h1") || document.body).focus?.({ preventScroll: true });
        }, parado ? 0 : 650);
        setTimeout(() => footer.classList.remove("subindo"), 2200);
      });
      chao.append(bola, lema, subir);
      footer.append(wrap, chao);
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
    // a altura do topo fica disponível para o que gruda logo abaixo dele (abas, setores)
    const altura = () => document.documentElement.style.setProperty("--topo-altura", topo.offsetHeight + "px");
    altura();
    if ("ResizeObserver" in window) new ResizeObserver(altura).observe(topo);
  }

  /* Blocos que aparecem ao chegar na tela. Sem JS ou com movimento reduzido, tudo já está visível. */
  /* Fichas e crachás: um brilho de neve segue o cursor e a ficha inclina de leve na direção dele.
     Só com mouse (no toque não há "passar por cima") e sem movimento reduzido. */
  function initBrilho() {
    if (!matchMedia("(hover: hover) and (pointer: fine)").matches) return;
    const SELETOR = ".ficha-skill, .cracha, .glass-card, .comecar-grade > *, .cat-card";
    let alvo = null, pedido = 0, ev = null;
    const aplicar = () => {
      pedido = 0;
      if (!alvo || !ev) return;
      const r = alvo.getBoundingClientRect();
      const x = (ev.clientX - r.left) / r.width, y = (ev.clientY - r.top) / r.height;
      alvo.style.setProperty("--mx", (x * 100).toFixed(1) + "%");
      alvo.style.setProperty("--my", (y * 100).toFixed(1) + "%");
      if (!MENOS_MOVIMENTO.matches && alvo.matches(".ficha-skill, .cracha")) {
        alvo.style.setProperty("--ry", ((x - 0.5) * 5).toFixed(2) + "deg");
        alvo.style.setProperty("--rx", ((0.5 - y) * 4).toFixed(2) + "deg");
      }
    };
    document.addEventListener("pointermove", (e) => {
      const el = e.target.closest && e.target.closest(SELETOR);
      if (el !== alvo) {
        if (alvo) { alvo.classList.remove("brilha"); alvo.style.removeProperty("--rx"); alvo.style.removeProperty("--ry"); }
        alvo = el;
        if (alvo) alvo.classList.add("brilha");
      }
      ev = e;
      if (alvo && !pedido) pedido = requestAnimationFrame(aplicar);
    }, { passive: true });
    document.addEventListener("pointerleave", () => { if (alvo) alvo.classList.remove("brilha"); alvo = null; });
  }

  /* Na troca de página, o sulco dourado do menu desliza do item antigo para o novo. */
  function initSulcoDoMenu() {
    [[".nav a.active", "nav-sulco"], [".subnav a.active", "subnav-sulco"]].forEach(([sel, nome]) => {
      const a = document.querySelector(sel);
      if (!a || a.querySelector(".sulco-ativo")) return;
      const s = document.createElement("span");
      s.className = "sulco-ativo";
      s.setAttribute("aria-hidden", "true");
      s.style.viewTransitionName = nome;
      a.appendChild(s);
    });
  }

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

  /* Listas longas em blocos: mostra um punhado e um "Ver mais" com o sulco da bola.
     Funciona com qualquer .catalog-grid, inclusive quando um filtro remonta a lista. */
  function initMaisRolar() {
    const passo = () => (matchMedia("(max-width: 700px)").matches ? 6 : 9);
    document.querySelectorAll(".catalog-grid").forEach((grid) => {
      let mostrar = passo();
      const caixa = document.createElement("div");
      caixa.className = "mais-rolar";
      const conta = document.createElement("p");
      conta.className = "mais-conta";
      const sulco = document.createElement("span");
      sulco.className = "mais-sulco";
      sulco.setAttribute("aria-hidden", "true");
      const botao = document.createElement("button");
      botao.type = "button";
      botao.className = "mais-btn";
      caixa.append(conta, sulco, botao);
      grid.after(caixa);
      const itens = () => [...grid.children].filter((c) => !c.classList.contains("skeleton") && !c.classList.contains("empty-state"));
      const aplicar = () => {
        const todos = itens();
        todos.forEach((c, i) => { c.hidden = i >= mostrar; });
        const v = Math.min(mostrar, todos.length);
        conta.textContent = `Mostrando ${v} de ${todos.length}`;
        caixa.style.setProperty("--feito", todos.length ? (v / todos.length).toFixed(3) : "1");
        botao.textContent = `Ver mais ${Math.min(passo(), todos.length - v)}`;
        caixa.hidden = todos.length <= mostrar;
      };
      new MutationObserver(() => { mostrar = passo(); aplicar(); }).observe(grid, { childList: true });
      botao.addEventListener("click", () => {
        const antes = mostrar;
        mostrar += passo();
        aplicar();
        if (!MENOS_MOVIMENTO.matches) {
          itens().slice(antes, mostrar).forEach((c, i) => {
            c.style.setProperty("--i", i);
            c.classList.remove("nevando");
            void c.offsetWidth;
            c.classList.add("nevando");
            c.addEventListener("animationend", () => c.classList.remove("nevando"), { once: true });
          });
        }
        const novo = itens()[antes];
        if (novo) (novo.querySelector("a, button") || novo).focus({ preventScroll: false });
      });
      aplicar();
    });
  }

  /* Céu vivo: estrelas que cintilam cada uma no seu ritmo, as estrelas de quatro pontas da
     marca e, de vez em quando, uma estrela cadente. Pausa fora da tela e com movimento reduzido. */
  function initCeu() {
    const ceus = [...document.querySelectorAll(".page-hero, .anoitecer, .footer")];
    if (!ceus.length) return;
    const parado = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const sorte = (semente) => () => ((semente = (semente * 16807) % 2147483647) - 1) / 2147483646;
    ceus.forEach((alvo, k) => {
      const tela = document.createElement("canvas");
      tela.className = "ceu";
      tela.setAttribute("aria-hidden", "true");
      alvo.prepend(tela);
      const ctx = tela.getContext("2d");
      let L = 0, A = 0, dpr = 1, estrelas = [], grandes = [], cadente = null, proxima = 0, visivel = false, quadro = 0;
      let mx = 0, my = 0, alvoX = 0, alvoY = 0;
      const ehRodape = alvo.classList.contains("footer");
      function montar() {
        const r = alvo.getBoundingClientRect();
        dpr = Math.min(devicePixelRatio || 1, 2);
        L = r.width; A = r.height;
        tela.width = Math.round(L * dpr); tela.height = Math.round(A * dpr);
        const rnd = sorte(7919 + k * 101);
        const n = Math.round(Math.min(260, (L * A) / (ehRodape ? 5200 : 3400)));
        estrelas = Array.from({ length: n }, () => {
          const y = rnd() ** 1.35 * A * (ehRodape ? 1 : 0.86);
          return {
            x: rnd() * L, y, r: 0.35 + rnd() ** 3 * 1.25, fase: rnd() * 6.28, vel: 0.4 + rnd() * 1.6,
            quente: rnd() < 0.22, prof: 0.2 + rnd() * 0.8,
          };
        });
        const largo = L > 700;
        grandes = !alvo.classList.contains("page-hero") ? [] : [
          { x: L * (largo ? 0.9 : 0.86), y: A * 0.16, r: largo ? 9 : 6, fase: 0 },
          { x: L * (largo ? 0.76 : 0.7), y: A * 0.34, r: largo ? 5.5 : 4, fase: 2.1 },
          { x: L * 0.62, y: A * 0.09, r: 3.5, fase: 4.2 },
        ];
      }
      function quatroPontas(x, y, r, brilho, giro) {
        ctx.save();
        ctx.translate(x, y); ctx.rotate(giro);
        const g = ctx.createRadialGradient(0, 0, 0, 0, 0, r * 2.6);
        g.addColorStop(0, `rgba(253,246,227,${0.32 * brilho})`); g.addColorStop(1, "rgba(253,246,227,0)");
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r * 2.6, 0, 6.29); ctx.fill();
        ctx.fillStyle = `rgba(253,246,227,${0.65 + 0.35 * brilho})`;
        ctx.beginPath();
        ctx.moveTo(0, -r); ctx.quadraticCurveTo(0, 0, r, 0); ctx.quadraticCurveTo(0, 0, 0, r);
        ctx.quadraticCurveTo(0, 0, -r, 0); ctx.quadraticCurveTo(0, 0, 0, -r);
        ctx.fill();
        ctx.restore();
      }
      function desenhar(t) {
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, L, A);
        mx += (alvoX - mx) * 0.05; my += (alvoY - my) * 0.05;
        estrelas.forEach((e) => {
          const piscar = parado ? 0.8 : 0.55 + 0.45 * Math.sin(t * 0.001 * e.vel + e.fase);
          const x = e.x + mx * e.prof * 10, y = e.y + my * e.prof * 6;
          ctx.globalAlpha = Math.max(0.08, piscar) * (1 - (e.y / A) * 0.55);
          ctx.fillStyle = e.quente ? "#f4dfb0" : "#eef3f8";
          ctx.beginPath(); ctx.arc(x, y, e.r, 0, 6.29); ctx.fill();
        });
        ctx.globalAlpha = 1;
        grandes.forEach((g) => {
          const b = parado ? 0.8 : 0.6 + 0.4 * Math.sin(t * 0.0013 + g.fase);
          quatroPontas(g.x + mx * 14, g.y + my * 8, g.r * (0.9 + 0.12 * b), b, parado ? 0 : Math.sin(t * 0.0004 + g.fase) * 0.18);
        });
        if (cadente) {
          const c = cadente, p = (t - c.t0) / c.dur;
          if (p >= 1) { cadente = null; proxima = t + 5000 + Math.random() * 9000; }
          else {
            const ease = 1 - (1 - p) ** 2;
            const x = c.x0 + c.dx * ease, y = c.y0 + c.dy * ease;
            const cauda = 90 * Math.sin(Math.PI * p);
            const ang = Math.atan2(c.dy, c.dx);
            const g = ctx.createLinearGradient(x, y, x - Math.cos(ang) * cauda, y - Math.sin(ang) * cauda);
            g.addColorStop(0, `rgba(255,255,255,${0.95 * Math.sin(Math.PI * p)})`); g.addColorStop(1, "rgba(255,255,255,0)");
            ctx.strokeStyle = g; ctx.lineWidth = 1.6; ctx.lineCap = "round";
            ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - Math.cos(ang) * cauda, y - Math.sin(ang) * cauda); ctx.stroke();
          }
        } else if (!parado && t > proxima && proxima) {
          const daDireita = Math.random() < 0.7;
          const x0 = daDireita ? L * (0.55 + Math.random() * 0.4) : L * (0.1 + Math.random() * 0.3);
          cadente = { t0: t, dur: 900 + Math.random() * 500, x0, y0: A * (0.05 + Math.random() * 0.25), dx: (daDireita ? -1 : 1) * L * (0.18 + Math.random() * 0.12), dy: A * (0.18 + Math.random() * 0.14) };
        }
      }
      function laco(t) {
        quadro = 0;
        if (!visivel) return;
        if (!proxima) proxima = t + 2500 + Math.random() * 5000;
        desenhar(t);
        quadro = requestAnimationFrame(laco);
      }
      montar();
      desenhar(0);
      if ("ResizeObserver" in window) new ResizeObserver(() => { montar(); desenhar(performance.now()); }).observe(alvo);
      if (parado) return;
      new IntersectionObserver(([e]) => {
        visivel = e.isIntersecting && !document.hidden;
        if (visivel && !quadro) quadro = requestAnimationFrame(laco);
      }).observe(alvo);
      document.addEventListener("visibilitychange", () => {
        if (document.hidden) visivel = false;
        else if (alvo.getBoundingClientRect().bottom > 0) { visivel = true; if (!quadro) quadro = requestAnimationFrame(laco); }
      });
      if (matchMedia("(pointer: fine)").matches) {
        alvo.addEventListener("pointermove", (e) => {
          const r = alvo.getBoundingClientRect();
          alvoX = (e.clientX - r.left) / r.width - 0.5; alvoY = (e.clientY - r.top) / r.height - 0.5;
        });
      }
    });
  }

  /* Páginas com várias partes viram abas: uma parte por vez, e a bola rola até a aba escolhida.
     O endereço guarda a aba (#nome), então dá para mandar o link direto para uma parte. */
  function initAbasSecoes() {
    if (document.body.classList.contains("inicio")) return;
    const main = document.querySelector("main");
    if (!main) return;
    const partes = [...main.querySelectorAll(":scope > section:not(.page-hero)")].filter((sec) => sec.dataset.aba || sec.querySelector("h2"));
    if (partes.length < 2) return;
    const slug = (t) => t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40);
    const barra = document.createElement("nav");
    barra.className = "abas-secoes";
    barra.setAttribute("aria-label", "Partes desta página");
    const dentro = document.createElement("div");
    dentro.className = "container abas-dentro";
    const lista = document.createElement("div");
    lista.className = "abas-lista";
    lista.setAttribute("role", "tablist");
    const bola = document.createElement("span");
    bola.className = "abas-bola";
    bola.setAttribute("aria-hidden", "true");
    const botoes = partes.map((sec, i) => {
      const h2 = sec.querySelector("h2");
      const rotulo = sec.dataset.aba || (h2 && (h2.dataset.aba || h2.textContent.trim())) || "Parte " + (i + 1);
      if (!sec.id) sec.id = slug(rotulo) || "parte-" + (i + 1);
      const b = document.createElement("button");
      b.type = "button";
      b.className = "aba";
      b.setAttribute("role", "tab");
      b.id = "aba-" + sec.id;
      b.setAttribute("aria-controls", sec.id);
      const n = document.createElement("span");
      n.className = "aba-n";
      n.textContent = String(i + 1);
      const t = document.createElement("span");
      t.textContent = rotulo;
      b.append(n, t);
      sec.setAttribute("role", "tabpanel");
      sec.setAttribute("aria-labelledby", b.id);
      sec.tabIndex = -1;
      lista.appendChild(b);
      return b;
    });
    lista.appendChild(bola);
    dentro.appendChild(lista);
    barra.appendChild(dentro);
    partes[0].before(barra);

    let atual = -1;
    function moverBola() {
      const b = botoes[atual];
      if (!b) return;
      bola.style.setProperty("--x", b.offsetLeft + b.offsetWidth / 2 + "px");
      bola.style.setProperty("--w", b.offsetWidth + "px");
    }
    function abrir(i, foco) {
      if (i === atual) return;
      const antes = atual;
      atual = i;
      partes.forEach((sec, k) => { sec.hidden = k !== i; });
      botoes.forEach((b, k) => {
        b.setAttribute("aria-selected", String(k === i));
        b.tabIndex = k === i ? 0 : -1;
      });
      bola.style.setProperty("--giro", (i - Math.max(antes, 0)) * 360 + "deg");
      moverBola();
      partes[i].classList.remove("aba-entrando");
      void partes[i].offsetWidth;
      partes[i].classList.add("aba-entrando");
      if (lista.scrollWidth > lista.clientWidth) lista.scrollTo({ left: botoes[i].offsetLeft - 24, behavior: "smooth" });
      if (foco) botoes[i].focus();
      if (antes >= 0) {
        history.replaceState(null, "", "#" + partes[i].id);
        const topo = barra.getBoundingClientRect().top;
        if (topo < 0) barra.scrollIntoView({ block: "start", behavior: "smooth" });
      }
      dispatchEvent(new Event("resize"));
    }
    botoes.forEach((b, i) => b.addEventListener("click", () => abrir(i)));
    lista.addEventListener("keydown", (e) => {
      const passo = { ArrowRight: 1, ArrowLeft: -1, Home: -atual, End: botoes.length - 1 - atual }[e.key];
      if (passo === undefined) return;
      e.preventDefault();
      abrir((atual + passo + botoes.length) % botoes.length, true);
    });
    const doEndereco = () => {
      const alvo = decodeURIComponent(location.hash.slice(1));
      const i = partes.findIndex((sec) => sec.id === alvo || sec.querySelector("#" + CSS.escape(alvo || "_")));
      return i;
    };
    abrir(Math.max(0, doEndereco()));
    addEventListener("hashchange", () => { const i = doEndereco(); if (i >= 0) abrir(i); });
    if ("ResizeObserver" in window) new ResizeObserver(moverBola).observe(lista);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(moverBola);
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
      forma("line", { class: "feito", x1: 0, y1: y(0) + 1.5, x2: 0, y2: y(0) + 1.5, stroke: "#f4dfb0", "stroke-width": 3, "stroke-linecap": "round" });
      const viva = document.createElementNS(NS, "g");
      viva.setAttribute("class", "viva");
      viva.dataset.y0 = String(y(0));
      viva.dataset.inc = String(inc);
      viva.innerHTML = '<circle cx="0" cy="0" r="6" fill="url(#bola-viva)"/><circle cx="-2" cy="-2.5" r="1.6" fill="#fff"/>';
      const defs = document.createElementNS(NS, "defs");
      defs.innerHTML = '<radialGradient id="bola-viva" cx=".36" cy=".3" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#e6edf4"/><stop offset="1" stop-color="#9cb3cc"/></radialGradient>';
      svg.append(defs, viva);
    }
    // A bola que desce com a leitura: o sulco vai sendo marcado, ela cresce e cada etapa
    // que ela alcança acende. No celular a descida é vertical, pela linha à esquerda.
    const lista = area.querySelector(".trilha");
    const passos = [...area.querySelectorAll(".trilha li")];
    const parado = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let pedido = 0;
    function rolar() {
      pedido = 0;
      const caixa = area.getBoundingClientRect();
      const vertical = getComputedStyle(svg).display === "none";
      const bruto = vertical ? (innerHeight * 0.62 - caixa.top) / caixa.height : (innerHeight * 0.88 - caixa.top) / (innerHeight * 0.62);
      const p = parado ? 1 : Math.max(0, Math.min(1, bruto));
      area.style.setProperty("--feito", p.toFixed(4));
      passos.forEach((li) => {
        const b = li.querySelector(".bola").getBoundingClientRect();
        const ponto = vertical ? (b.top + b.height / 2 - caixa.top) / caixa.height : (b.left + b.width / 2 - caixa.left) / caixa.width;
        li.classList.toggle("alcancada", p >= ponto - 0.01);
      });
      const viva = svg.querySelector(".viva");
      if (viva && !vertical) {
        const w = caixa.width, x = Math.max(8, p * w);
        const r = 5 + p * 13;
        const y0 = +viva.dataset.y0, inc = +viva.dataset.inc;
        const yy = y0 + inc * x;
        viva.setAttribute("transform", `translate(${x.toFixed(1)} ${(yy - r + 1).toFixed(1)}) rotate(${(x * 2.2).toFixed(0)})`);
        viva.querySelector("circle").setAttribute("r", r.toFixed(1));
        svg.querySelector(".feito").setAttribute("x2", x.toFixed(1));
        svg.querySelector(".feito").setAttribute("y2", (yy + 1.5).toFixed(1));
      }
    }
    addEventListener("scroll", () => { if (!pedido) pedido = requestAnimationFrame(rolar); }, { passive: true });
    lista && lista.classList.add("com-rolagem");

    desenhar();
    rolar();
    if ("ResizeObserver" in window) new ResizeObserver(() => { desenhar(); rolar(); }).observe(area);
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

  /* Nome legível a partir do identificador (o identificador continua no comando de instalação). */
  const ACENTOS = { automacao: "automação", comentarios: "comentários", critica: "crítica", metricas: "métricas", titulos: "títulos", publico: "público", acao: "ação", reacao: "reação", animacao: "animação", episodio: "episódio", diagnostico: "diagnóstico", generico: "genérico", direcao: "direção", consequencia: "consequência", documentacao: "documentação", referencia: "referência", referencias: "referências", licenca: "licença", nivel: "nível", economica: "econômica", prototipo: "protótipo", narracao: "narração", revisao: "revisão", proposito: "propósito", simulacao: "simulação", estrategia: "estratégia", transcricao: "transcrição", creditos: "créditos", vocabulario: "vocabulário", edicao: "edição", video: "vídeo", contribuicoes: "contribuições", seguranca: "segurança", comunitaria: "comunitária", dependencias: "dependências", orcamento: "orçamento", mecanica: "mecânica", psicologia: "psicologia", conteudo: "conteúdo", estrategista: "estrategista", pagina: "página", grafico: "gráfico", audio: "áudio", musica: "música", ia: "IA", qa: "QA", api: "API", cli: "CLI", crm: "CRM", seo: "SEO", gpu: "GPU", uv: "UV", "3d": "3D" };

  // Cada área tem um tom e um sinal desenhado à mão, para os cards não parecerem todos iguais.
  // Níveis de ferramentas/calcular_maturidade.py, em palavras de quem não programa
  const NIVEIS = ["Só referência", "Analisado", "Pronto para instalar", "Com instruções completas", "Testado no projeto"];
  const AREAS = {
    "Animação & 3D": { tom: "#e6a57e", sinal: "M4 17l8 4 8-4V7l-8-4-8 4z M4 7l8 4 8-4 M12 11v10" },
    "Design & UI/UX": { tom: "#f4dfb0", sinal: "M4 20l4-1 11-11-3-3L5 16z M14 7l3 3" },
    "Desenvolvimento & Web": { tom: "#8fd0c4", sinal: "M8 7l-5 5 5 5 M16 7l5 5-5 5 M13.5 5l-3 14" },
    "Produção Audiovisual": { tom: "#f2948a", sinal: "M3 7h12v10H3z M15 10l6-3v10l-6-3" },
    "Produtividade & Métodos": { tom: "#a9c1dc", sinal: "M5 6h14 M5 12h14 M5 18h9 M3 6h0 M3 12h0" },
    "Automação & IA": { tom: "#b9c6ff", sinal: "M12 3v4 M12 17v4 M3 12h4 M17 12h4 M7 7l2 2 M15 15l2 2 M7 17l2-2 M15 9l2-2 M12 9a3 3 0 1 0 0 6a3 3 0 1 0 0-6" },
    "Segurança & Licenças": { tom: "#e8c35a", sinal: "M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z M9 12l2 2 4-4" },
    "Marketing & Negócios": { tom: "#a6dc8f", sinal: "M4 19V11 M10 19V7 M16 19v-5 M3 19h18" },
    "Jogos": { tom: "#ffb86b", sinal: "M6 9h12a3 3 0 0 1 3 3v2a3 3 0 0 1-5 2l-1-1H9l-1 1a3 3 0 0 1-5-2v-2a3 3 0 0 1 3-3z M8 11v3 M6.5 12.5h3" },
  };
  const ARQUETIPOS = {
    sky: { tom: "#9cc7ec", lema: "lê, separa e organiza" },
    indigo: { tom: "#b9c6ff", lema: "monta e mantém de pé" },
    cyan: { tom: "#f2948a", lema: "dirige o que vai para a tela" },
    emerald: { tom: "#a6dc8f", lema: "descobre para quem é" },
    amber: { tom: "#e8c35a", lema: "confere antes de soltar" },
  };
  function sinalSvg(d) {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("class", "sinal");
    const path = document.createElementNS(ns, "path");
    path.setAttribute("d", d);
    svg.appendChild(path);
    return svg;
  }
  // "Agente / Kanex" vira "Feita aqui"; um link do GitHub vira o nome de quem publicou, para dar o crédito.
  function origemCurta(origem) {
    const m = /github\.com\/([^/]+)/.exec(origem || "");
    return m ? `Trazida de ${m[1]}` : "Feita no Kanex Snowball";
  }
  // Texto em português com um botão que mostra o original em inglês, quando ele existe.
  function textoBilingue(pt, en, classe, limite) {
    const wrap = document.createElement("div");
    wrap.className = "bilingue";
    const p = document.createElement("p");
    if (classe) p.className = classe;
    const corta = (t) => (limite && t.length > limite ? t.slice(0, limite) + "…" : t);
    p.textContent = corta(pt);
    wrap.appendChild(p);
    if (!en) return wrap;
    p.lang = "pt-BR";
    const b = document.createElement("button");
    b.type = "button";
    b.className = "troca-lingua";
    b.setAttribute("aria-pressed", "false");
    b.textContent = "Ver original em inglês";
    b.addEventListener("click", (e) => {
      e.stopPropagation();
      const ingles = b.getAttribute("aria-pressed") !== "true";
      b.setAttribute("aria-pressed", String(ingles));
      p.textContent = corta(ingles ? en : pt);
      p.lang = ingles ? "en" : "pt-BR";
      b.textContent = ingles ? "Voltar ao português" : "Ver original em inglês";
      wrap.classList.toggle("em-ingles", ingles);
    });
    wrap.appendChild(b);
    return wrap;
  }
  const nomeHumano = (slug) => {
    const t = String(slug || "").split("-").map((w) => ACENTOS[w] || w).join(" ");
    return t.charAt(0).toUpperCase() + t.slice(1);
  };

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
    const drawer = backdrop && backdrop.querySelector(".drawer");
    let fichaAberta = null;
    function openDetail(sk, ficha) {
      if (!backdrop || !drawerBody) return;
      // a ficha clicada cresce até virar a gaveta (e volta para o lugar ao fechar)
      fichaAberta = ficha && ficha.isConnected ? ficha : null;
      if (fichaAberta && drawer && document.startViewTransition && !MENOS_MOVIMENTO.matches) {
        fichaAberta.style.viewTransitionName = "ficha-aberta";
        backdrop.classList.add("com-transicao");
        const vt = transicao(() => {
          fichaAberta.style.viewTransitionName = "";
          drawer.style.viewTransitionName = "ficha-aberta";
          preencherDetalhe(sk);
        });
        if (vt) vt.finished.finally(() => { drawer.style.viewTransitionName = ""; });
        return;
      }
      preencherDetalhe(sk);
    }
    function preencherDetalhe(sk) {
      previousFocus = previousFocus && backdrop.classList.contains("open") ? previousFocus : document.activeElement;
      drawerBody.textContent = "";
      const h2 = document.createElement("h2");
      h2.textContent = nomeHumano(sk.nome);
      const bRow = document.createElement("div");
      bRow.className = "badge-row";
      [sk.categoria_dominio, NIVEIS[sk.maturidade] || "", "Licença: " + sk.licenca].filter(Boolean).forEach((t) => {
        const b = document.createElement("span");
        b.className = "badge";
        b.textContent = t;
        bRow.appendChild(b);
      });
      const desc = textoBilingue(sk.uso, sk.uso_en, "", 0);

      const meta = document.createElement("dl");
      meta.style.margin = "0";
      [
        ["Origem", sk.origem === "Agente / Kanex" ? "Feita no Kanex Snowball" : sk.origem],
        ["Compatibilidade", sk.compatibilidade],
        ["Validação", sk.validacao],
        ["Pacotes relacionados", (sk.pacotes || []).join(", ") || "Instalação avulsa"],
        ...(sk.outras_versoes?.length ? [["Outras versões do mesmo trabalho", `${sk.outras_versoes.join(", ")}. Esta é a recomendada para ${sk.familia.toLowerCase()}.`]] : []),
        ...(sk.versao_de ? [["Versão alternativa", `Faz o mesmo que ${sk.versao_de}, a recomendada para ${sk.familia.toLowerCase()}. Continua instalável para quem já usa este estilo.`]] : []),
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
      function fecharJa() {
        backdrop.classList.remove("open");
        outsideDrawer.forEach((element) => { element.inert = false; });
        previousFocus?.focus();
        previousFocus = null;
      }
      function close() {
        const volta = fichaAberta && fichaAberta.isConnected && !fichaAberta.hidden ? fichaAberta : null;
        if (!volta || !drawer || !document.startViewTransition || MENOS_MOVIMENTO.matches) { fecharJa(); return; }
        drawer.style.viewTransitionName = "ficha-aberta";
        const vt = transicao(() => {
          drawer.style.viewTransitionName = "";
          volta.style.viewTransitionName = "ficha-aberta";
          fecharJa();
        });
        if (vt) vt.finished.finally(() => { volta.style.viewTransitionName = ""; backdrop.classList.remove("com-transicao"); });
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
          const nNome = norm(sk.nome);
          // versão alternativa fica atrás da recomendada, a não ser que a busca peça pelo nome dela
          if (sk.versao_de && !(base.length && base.every((w) => nNome.includes(w)))) return null;
          if (!base.length) return { score: 1 + (sk.maturidade || 0) * 0.1, sk };
          const nCat = norm(sk.categoria_dominio);
          const nUso = norm(sk.uso + " " + (sk.uso_en || ""));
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

      const agrupadas = allSkills.filter((s) => s.versao_de).length;
      if (countEl) countEl.textContent = filtered.length
        ? `${filtered.length} de ${allSkills.length} skills (${agrupadas} versões parecidas ficam dentro da recomendada). Selecione um nome para abrir a ficha.`
        : "Nenhuma skill encontrada. Tente outra busca ou categoria.";
      grid.textContent = "";
      filtered.forEach(({ sk }) => {
        const area = AREAS[sk.categoria_dominio] || { tom: "#a9c1dc", sinal: "M12 4a8 8 0 1 0 0 16a8 8 0 1 0 0-16" };
        const card = document.createElement("article");
        card.className = "ficha-skill";
        card.style.setProperty("--tom", area.tom);
        if (grid.children.length < 18) card.style.viewTransitionName = "f-" + sk.nome.replace(/[^a-z0-9-]/gi, "-");

        const topo = document.createElement("div");
        topo.className = "ficha-topo";
        const cat = document.createElement("span");
        cat.className = "ficha-area";
        cat.append(sinalSvg(area.sinal), document.createTextNode(sk.categoria_dominio));
        const orig = document.createElement("span");
        orig.className = "ficha-origem" + (sk.origem === "Agente / Kanex" ? " casa" : "");
        orig.textContent = origemCurta(sk.origem);
        topo.append(cat, orig);

        const h3 = document.createElement("h3");
        const detail = document.createElement("button");
        detail.type = "button";
        detail.className = "skill-detail";
        detail.textContent = nomeHumano(sk.nome);
        detail.setAttribute("aria-haspopup", "dialog");
        detail.addEventListener("click", () => openDetail(sk, card));
        h3.appendChild(detail);
        const texto = textoBilingue(sk.uso, sk.uso_en, "ficha-texto", 170);

        const pe = document.createElement("div");
        pe.className = "ficha-pe";
        const code = document.createElement("code");
        code.textContent = sk.comando_cli;
        const cp = document.createElement("button");
        cp.type = "button";
        cp.className = "btn btn-sm";
        cp.textContent = "Copiar";
        cp.setAttribute("aria-label", `Copiar o comando que instala ${nomeHumano(sk.nome)}`);
        cp.addEventListener("click", (e) => { e.stopPropagation(); copyText(sk.comando_cli); });
        const lic = document.createElement("span");
        lic.className = "ficha-lic";
        lic.textContent = sk.licenca === "MIT + Commons Clause" ? "MIT + Commons Clause (grátis, sem revenda)" : sk.licenca;
        pe.append(code, cp);

        card.append(topo, h3, texto, lic);
        if (sk.outras_versoes?.length || sk.versao_de) {
          const fam = document.createElement("p");
          fam.className = "ficha-familia";
          const nomes = sk.versao_de ? [sk.versao_de] : sk.outras_versoes;
          fam.append(document.createTextNode(sk.versao_de ? "Versão alternativa de " : "Outras versões: "));
          nomes.forEach((n, i) => {
            const alvo = allSkills.find((s) => s.nome === n);
            if (!alvo) return;
            const b = document.createElement("button");
            b.type = "button";
            b.className = "ficha-familia-link";
            b.textContent = n;
            b.addEventListener("click", (e) => { e.stopPropagation(); openDetail(alvo); });
            if (i) fam.append(document.createTextNode(" · "));
            fam.append(b);
          });
          card.append(fam);
        }
        card.append(pe);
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
              transicao(render);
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
      if (countEl) countEl.textContent = `${list.length} de ${all.length} especialistas. Cada um orienta a IA num papel; a decisão final continua sendo sua.`;
      grid.textContent = "";
      list.forEach((ag) => {
        const arq = ARQUETIPOS[ag.cor] || ARQUETIPOS.sky;
        const card = document.createElement("article");
        card.className = "cracha";
        card.style.setProperty("--tom", arq.tom);

        const nome = nomeHumano(ag.nome);
        const mono = document.createElement("span");
        mono.className = "cracha-mono";
        mono.setAttribute("aria-hidden", "true");
        mono.textContent = ag.nome.split("-").filter((w) => w.length > 2).slice(0, 2).map((w) => w[0].toUpperCase()).join("");

        const cab = document.createElement("div");
        cab.className = "cracha-cab";
        const h3 = document.createElement("h3");
        const link = document.createElement("a");
        link.href = resolveSourceUrl(ag.fonte);
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = nome;
        h3.appendChild(link);
        const papel = document.createElement("p");
        papel.className = "cracha-papel";
        papel.textContent = `${ag.arquetipo} · ${arq.lema}`;
        cab.append(h3, papel);

        const p = document.createElement("p");
        p.className = "cracha-faz";
        p.textContent = ag.uso;

        const onde = document.createElement("p");
        onde.className = "cracha-onde";
        const pac = (ag.pacotes || []).map(nomeHumano);
        onde.textContent = pac.length ? `Já vem nos pacotes: ${pac.join(", ")}.` : "Instala sozinho, fora de pacote.";

        const cmd = document.createElement("div");
        cmd.className = "ficha-pe";
        const code = document.createElement("code");
        code.textContent = ag.comando_cli;
        const cp = document.createElement("button");
        cp.type = "button";
        cp.className = "btn btn-sm";
        cp.textContent = "Copiar";
        cp.setAttribute("aria-label", `Copiar o comando que instala ${nome}`);
        cp.addEventListener("click", () => copyText(ag.comando_cli));
        cmd.append(code, cp);

        card.append(mono, cab, p, onde, cmd);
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
      if (countEl) countEl.textContent = (list.length === 1 ? `1 modelo cabe no perfil que você escolheu` : `${list.length} modelos cabem no perfil que você escolheu`) + ` (de ${all.length} fichas). Cada ficha diz quanto custa e o que pede da sua máquina.`;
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
      if (countEl) countEl.textContent = `${list.length} pacotes, cada um montado a partir de um objetivo, como abrir uma loja ou gravar o primeiro vídeo.`;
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
  initAbasSecoes();
  initSulcoDoMenu();
  initRevela();
  initMaisRolar();
  initBrilho();
  initCeu();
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
