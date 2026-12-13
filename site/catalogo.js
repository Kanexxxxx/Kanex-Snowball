/* Catálogo por setores: lê data/vitrine.json (gerado por ferramentas/gerar_vitrine.py) e monta os cards.
 * Sem dependências, sem rastreamento. Filtros ficam na URL (?q=&setor=&custo=&tipo=&proprio=1) para compartilhar. */
(function () {
  "use strict";

  const TIPOS = {
    skill: "Skill", agente: "Especialista", programa: "Programa", servico: "Serviço", plataforma: "Plataforma",
    biblioteca: "Biblioteca", framework: "Framework", cli: "Linha de comando", modelo: "Modelo de IA",
    mcp: "Servidor MCP", extensao: "Extensão",
  };
  const CUSTO_CLASSE = { "grátis": "c-free", "grátis com limite": "c-limit", "pago": "c-paid" };
  const LOTE = () => (matchMedia("(max-width: 700px)").matches ? 6 : 12);
  const semEmoji = (t) => String(t || "").replace(/^[^\p{L}\p{N}]+/u, "").trim();

  const $ = (id) => document.getElementById(id);
  const norm = (s) => String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };

  const lista = $("cat-lista");
  if (!lista) return;

  let dados = null;
  lista.setAttribute("role", "tabpanel");
  const estado = { q: "", setor: "", custo: "", tipo: "", proprio: false };

  function lerUrl() {
    const p = new URLSearchParams(location.search);
    estado.q = p.get("q") || "";
    estado.setor = p.get("setor") || "";
    estado.custo = p.get("custo") || "";
    estado.tipo = p.get("tipo") || "";
    estado.proprio = p.get("proprio") === "1";
  }

  function gravarUrl() {
    const p = new URLSearchParams();
    if (estado.q) p.set("q", estado.q);
    if (estado.setor) p.set("setor", estado.setor);
    if (estado.custo) p.set("custo", estado.custo);
    if (estado.tipo) p.set("tipo", estado.tipo);
    if (estado.proprio) p.set("proprio", "1");
    const qs = p.toString();
    history.replaceState(null, "", qs ? "?" + qs : location.pathname);
  }

  function copiar(texto, botao) {
    const ok = () => {
      const antes = botao.textContent;
      botao.textContent = "Copiado";
      botao.classList.add("is-done");
      setTimeout(() => { botao.textContent = antes; botao.classList.remove("is-done"); }, 1400);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(texto).then(ok, () => {});
    } else {
      const t = document.createElement("textarea");
      t.value = texto; document.body.appendChild(t); t.select();
      try { document.execCommand("copy"); ok(); } catch (e) { /* sem cópia */ }
      t.remove();
    }
  }

  function linhaComando(rotulo, comando, nome) {
    const row = el("div", "cmd-row");
    row.appendChild(el("span", "cmd-label", rotulo));
    const code = el("code", null, comando);
    row.appendChild(code);
    const ehComando = /\s/.test(comando) && !/^(site oficial|abrir no navegador|leitura|via )/i.test(comando);
    if (ehComando) {
      const b = el("button", "cmd-copy", "Copiar");
      b.type = "button";
      b.setAttribute("aria-label", `Copiar comando ${rotulo.toLowerCase()} de ${nome}`);
      b.addEventListener("click", () => copiar(comando, b));
      row.appendChild(b);
    }
    return row;
  }

  function icone(item) {
    const tile = el("div", "cat-icon");
    tile.setAttribute("aria-hidden", "true");
    if (item.origem === "kanex-snowball") {
      const img = el("img");
      img.src = "assets/rastro.svg";
      img.alt = "";
      img.width = 28; img.height = 28;
      tile.appendChild(img);
      tile.classList.add("is-own");
    } else if (item.icone) {
      const m = el("span", "cat-icon-mask");
      m.style.setProperty("--icon", `url("assets/icones/${item.icone}.svg")`);
      tile.appendChild(m);
    } else {
      const letras = item.nome.replace(/[^\p{L}\p{N} ]/gu, " ").trim().split(/[\s-]+/).slice(0, 2).map((w) => w[0]).join("");
      tile.appendChild(el("span", "cat-icon-mono", (letras || "?").toUpperCase()));
      tile.classList.add(item.origem === "kanex-snowball" ? "is-own" : "is-mono");
    }
    return tile;
  }

  function nomeVisivel(item) {
    if (item.origem !== "kanex-snowball" || /\s/.test(item.nome)) return item.nome;
    const t = item.nome.replace(/-/g, " ");
    return t.charAt(0).toUpperCase() + t.slice(1);
  }

  function card(item) {
    const art = el("article", "cat-card");
    art.dataset.setor = item.setor;
    const head = el("div", "cat-card-head");
    head.appendChild(icone(item));
    const titulo = el("div", "cat-card-title");
    const h = el("h3");
    const a = el("a", null, nomeVisivel(item));
    a.href = item.site;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.setAttribute("aria-label", `${item.nome} (abre o site oficial em nova aba)`);
    h.appendChild(a);
    titulo.appendChild(h);
    const meta = el("div", "cat-meta");
    meta.appendChild(el("span", "chip", TIPOS[item.tipo] || item.tipo));
    meta.appendChild(el("span", "chip " + (CUSTO_CLASSE[item.custo] || ""), item.custo));
    if (item.origem === "kanex-snowball") meta.appendChild(el("span", "chip c-own", "Kanex Snowball"));
    titulo.appendChild(meta);
    head.appendChild(titulo);
    art.appendChild(head);

    const desc = el("p", "cat-desc", item.descricao);
    art.appendChild(desc);
    if (item.descricao_en) {
      // descrição traduzida; o original em inglês fica a um clique, porque muita gente conhece a skill por ele
      desc.lang = "pt-BR";
      const troca = el("button", "troca-lingua", "Ver original em inglês");
      troca.type = "button";
      troca.setAttribute("aria-pressed", "false");
      troca.addEventListener("click", () => {
        const ingles = troca.getAttribute("aria-pressed") !== "true";
        troca.setAttribute("aria-pressed", String(ingles));
        desc.textContent = ingles ? item.descricao_en : item.descricao;
        desc.lang = ingles ? "en" : "pt-BR";
        troca.textContent = ingles ? "Voltar ao português" : "Ver original em inglês";
      });
      art.appendChild(troca);
    }
    const dl = el("dl", "cat-facts");
    [["Precisa de", item.requisitos], ["Licença", item.licenca]].forEach(([k, v]) => {
      if (!v) return;
      dl.appendChild(el("dt", null, k));
      dl.appendChild(el("dd", null, v));
    });
    art.appendChild(dl);

    const cmds = el("div", "cat-cmds");
    if (item.instalar && item.instalar !== item.snowball) cmds.appendChild(linhaComando("Oficial", item.instalar, item.nome));
    cmds.appendChild(linhaComando("Snowball", item.snowball, item.nome));
    art.appendChild(cmds);
    return art;
  }

  // Um setor por vez, como abas. Numa busca por texto, a busca atravessa todos os setores.
  const setorVisivel = (palavras) => estado.setor || (palavras.length ? "" : dados.setores[0].id);

  function combina(item, palavras) {
    const setor = setorVisivel(palavras);
    if (setor && item.setor !== setor) return false;
    if (estado.custo && item.custo !== estado.custo) return false;
    if (estado.tipo && item.tipo !== estado.tipo) return false;
    if (estado.proprio && item.origem !== "kanex-snowball") return false;
    if (!palavras.length) return true;
    const alvo = item._busca;
    return palavras.every((p) => alvo.includes(p));
  }

  function combinaSemSetor(item, palavras) {
    if (estado.custo && item.custo !== estado.custo) return false;
    if (estado.tipo && item.tipo !== estado.tipo) return false;
    if (estado.proprio && item.origem !== "kanex-snowball") return false;
    return palavras.every((p) => item._busca.includes(p));
  }

  function render() {
    gravarUrl();
    const palavras = norm(estado.q).split(/\s+/).filter((w) => w.length > 1);
    const porSetor = new Map();
    const contagem = new Map();
    let total = 0;
    const setorAtivo = setorVisivel(palavras);
    dados.itens.forEach((it) => {
      if (combinaSemSetor(it, palavras)) contagem.set(it.setor, (contagem.get(it.setor) || 0) + 1);
      if (!combina(it, palavras)) return;
      if (!porSetor.has(it.setor)) porSetor.set(it.setor, []);
      porSetor.get(it.setor).push(it);
      total++;
    });

    document.querySelectorAll("#cat-setores button").forEach((b) => {
      const id = b.dataset.setor;
      const n = contagem.get(id) || 0;
      b.querySelector(".n").textContent = n;
      const ativo = setorAtivo === id;
      b.setAttribute("aria-selected", String(ativo));
      b.tabIndex = ativo ? 0 : -1;
      b.disabled = n === 0 && !ativo;
      if (ativo) {
        const trilho = b.closest("ul");
        if (trilho && trilho.scrollWidth > trilho.clientWidth) trilho.scrollTo({ left: b.parentElement.offsetLeft - 16, behavior: "smooth" });
      }
    });

    lista.replaceChildren();
    if (!total) {
      const vazio = el("div", "cat-empty");
      vazio.appendChild(el("p", null, "Nada encontrado com esses filtros."));
      vazio.appendChild(el("p", "muted", "Tente descrever o problema com outras palavras, tire um filtro ou pergunte à sua IA: ela pode pesquisar e testar algo que ainda não está aqui."));
      lista.appendChild(vazio);
    }
    dados.setores.forEach((s) => {
      const itens = porSetor.get(s.id);
      if (!itens) return;
      const sec = el("section", "cat-setor");
      sec.id = "setor-" + s.id;
      sec.setAttribute("aria-labelledby", "h-" + s.id);
      const head = el("header", "cat-setor-head");
      const h2 = el("h2", null, semEmoji(s.nome));
      h2.id = "h-" + s.id;
      head.appendChild(h2);
      head.appendChild(el("p", "cat-pergunta", s.pergunta));
      if (s.cargos && s.cargos.length) head.appendChild(el("p", "muted cat-cargos", "Faz o papel de: " + s.cargos.join(", ")));
      sec.appendChild(head);
      const grid = el("div", "cat-grid");
      sec.appendChild(grid);
      const mostrar = (ate) => {
        itens.slice(grid.children.length, ate).forEach((it) => grid.appendChild(card(it)));
      };
      const limite = palavras.length ? Math.max(LOTE(), 6) : LOTE();
      mostrar(limite);
      if (itens.length > grid.children.length) {
        sec.appendChild(maisRolar(itens.length, () => grid.children.length, (passo) => {
          const primeiroNovo = grid.children.length;
          mostrar(primeiroNovo + passo);
          grid.children[primeiroNovo]?.querySelector("a")?.focus();
        }));
      }
      lista.appendChild(sec);
    });

    $("cat-status").textContent = setorAtivo
      ? `${total} ${total === 1 ? "opção" : "opções"} neste setor. Escolha outro setor na lista ou procure pelo que você precisa.`
      : `${total} ${total === 1 ? "resultado" : "resultados"} em ${porSetor.size} ${porSetor.size === 1 ? "setor" : "setores"}.`;
  }

  // "Ver mais" com o sulco: a bola avança conforme você abre mais itens.
  function maisRolar(total, visiveis, abrir) {
    const caixa = el("div", "mais-rolar");
    const conta = el("p", "mais-conta");
    const sulco = el("span", "mais-sulco");
    sulco.setAttribute("aria-hidden", "true");
    const b = el("button", "mais-btn");
    b.type = "button";
    const atualizar = () => {
      const v = visiveis();
      conta.textContent = `Mostrando ${v} de ${total}`;
      caixa.style.setProperty("--feito", (v / total).toFixed(3));
      const falta = total - v;
      b.textContent = `Ver mais ${Math.min(falta, LOTE())}`;
      caixa.hidden = falta <= 0;
    };
    b.addEventListener("click", () => { abrir(LOTE()); atualizar(); });
    caixa.append(conta, sulco, b);
    atualizar();
    return caixa;
  }

  function montarFiltros() {
    const ul = $("cat-setores");
    ul.setAttribute("role", "tablist");
    ul.setAttribute("aria-label", "Setores do catálogo");
    ul.addEventListener("keydown", (e) => {
      if (!["ArrowRight", "ArrowLeft", "ArrowDown", "ArrowUp"].includes(e.key)) return;
      const bs = [...ul.querySelectorAll("button:not(:disabled)")];
      const i = bs.indexOf(document.activeElement);
      if (i < 0) return;
      e.preventDefault();
      const prox = bs[(i + (e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : bs.length - 1)) % bs.length];
      prox.focus(); prox.click();
    });
    const mk = (id, rotulo) => {
      const li = el("li");
      li.setAttribute("role", "presentation");
      const b = el("button", "cat-rail-btn");
      b.type = "button";
      b.setAttribute("role", "tab");
      b.dataset.setor = id;
      b.appendChild(el("span", "t", rotulo));
      b.appendChild(el("span", "n", ""));
      b.addEventListener("click", () => {
        estado.setor = id;
        render();
        const topo = lista.getBoundingClientRect().top;
        if (topo < 0 || topo > innerHeight * 0.6) lista.scrollIntoView({ block: "start", behavior: "smooth" });
      });
      li.appendChild(b);
      ul.appendChild(li);
    };
    dados.setores.forEach((s) => mk(s.id, semEmoji(s.nome)));

    const tipos = [...new Set(dados.itens.map((i) => i.tipo))].sort((a, b) => (TIPOS[a] || a).localeCompare(TIPOS[b] || b, "pt"));
    tipos.forEach((t) => {
      const o = el("option", null, TIPOS[t] || t);
      o.value = t;
      $("cat-tipo").appendChild(o);
    });

    $("cat-q").value = estado.q;
    $("cat-custo").value = estado.custo;
    $("cat-tipo").value = estado.tipo;
    $("cat-proprio").checked = estado.proprio;

    let espera;
    $("cat-q").addEventListener("input", (e) => {
      clearTimeout(espera);
      espera = setTimeout(() => { estado.q = e.target.value; if (estado.q.trim()) estado.setor = ""; render(); }, 160);
    });
    $("cat-custo").addEventListener("change", (e) => { estado.custo = e.target.value; render(); });
    $("cat-tipo").addEventListener("change", (e) => { estado.tipo = e.target.value; render(); });
    $("cat-proprio").addEventListener("change", (e) => { estado.proprio = e.target.checked; render(); });
  }

  lerUrl();
  fetch("data/vitrine.json")
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then((json) => {
      dados = json;
      dados.itens.forEach((it) => {
        it._busca = norm([it.nome, it.descricao, it.descricao_en || "", it.tipo, TIPOS[it.tipo], it.requisitos, it.setor, it.id].join(" "));
      });
      $("cat-total").textContent = `${json.totais.itens} itens · ${json.totais.setores} setores · ${json.totais.proprios} do Kanex Snowball`;
      montarFiltros();
      render();
    })
    .catch(() => {
      $("cat-status").textContent = "Não foi possível carregar o catálogo. Abra pelo endereço do portal (não direto do arquivo) ou use: snowball search \"o que você precisa\".";
    });
})();
