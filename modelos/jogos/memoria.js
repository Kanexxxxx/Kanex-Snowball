const alvos = document.querySelector("#alvos");
const placar = document.querySelector("#placar");
let estado, primeira, espera;
function novoJogo() {
  clearTimeout(espera);
  espera = null;
  primeira = null;
  estado = iniciar([{ id: "pares", quantidade: 3 }]);
  const cartas = ["Lua", "Sol", "Mar", "Lua", "Sol", "Mar"];
  for (let i = cartas.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [cartas[i], cartas[j]] = [cartas[j], cartas[i]];
  }
  alvos.replaceChildren();
  placar.textContent = "0 de 3 pares";
  cartas.forEach((valor, i) => {
    const botao = document.createElement("button");
    const esconder = () => { botao.textContent = "Casa " + (i + 1); botao.disabled = false; };
    esconder();
    botao.onclick = () => {
      if (espera) return;
      botao.textContent = valor;
      botao.disabled = true;
      if (!primeira) { primeira = { valor, esconder }; return; }
      const anterior = primeira;
      primeira = null;
      if (anterior.valor === valor) {
        registrar(estado, "pares", valor);
        placar.textContent = estado.concluido ? "Você encontrou todos os pares!" : estado.metas[0].atual + " de 3 pares";
      } else {
        espera = setTimeout(() => { anterior.esconder(); esconder(); espera = null; }, 800);
      }
    };
    alvos.append(botao);
  });
}
document.querySelector("#reiniciar").onclick = novoJogo;
novoJogo();
