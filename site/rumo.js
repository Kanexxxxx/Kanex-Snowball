/* Rumo da troca de página. Na ordem do menu, ir adiante faz o conteúdo descer a encosta
   para a direita; voltar (ou usar o botão Voltar) faz o caminho inverso. Navegadores sem
   transição entre páginas simplesmente trocam de página, como sempre. Carrega no <head>
   porque o evento "pagereveal" acontece antes da primeira pintura. */
(function () {
  var ORDEM = ["index.html", "catalogo.html", "skills.html", "agentes.html", "modelos.html", "pacotes.html",
    "ferramentas.html", "conhecimento.html", "instalar.html", "documentacao.html", "comunidade.html",
    "sobre.html", "atualizacoes.html", "seguranca.html", "licencas.html", "direcoes.html"];
  function pos(url) {
    try {
      var nome = (new URL(url, location.href).pathname.split("/").pop() || "index.html").toLowerCase();
      var i = ORDEM.indexOf(nome);
      return i < 0 ? ORDEM.length : i;
    } catch (_) { return ORDEM.length; }
  }
  function rumo(deUrl, paraUrl, tipo, deIndice, paraIndice) {
    if (tipo === "traverse" && typeof deIndice === "number" && typeof paraIndice === "number") {
      return paraIndice < deIndice ? "tras" : "frente";
    }
    return pos(paraUrl) < pos(deUrl) ? "tras" : "frente";
  }
  addEventListener("pageswap", function (e) {
    if (!e.viewTransition || !e.activation || !e.activation.entry) return;
    var atual = window.navigation && navigation.currentEntry;
    e.viewTransition.types.add(rumo(location.href, e.activation.entry.url, e.activation.navigationType,
      atual ? atual.index : undefined, e.activation.entry.index));
  });
  addEventListener("pagereveal", function (e) {
    if (!e.viewTransition) return;
    var ativ = window.navigation && navigation.activation;
    if (!ativ || !ativ.from) { e.viewTransition.types.add("frente"); return; }
    e.viewTransition.types.add(rumo(ativ.from.url, location.href, ativ.navigationType,
      ativ.from.index, ativ.entry ? ativ.entry.index : undefined));
  });
})();
