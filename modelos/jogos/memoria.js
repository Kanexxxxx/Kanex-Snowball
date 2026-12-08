const alvos = document.querySelector("#alvos");
const placar = document.querySelector("#placar");
let estado, primeira, espera, tentativas;
function novoJogo() {
  clearTimeout(espera);
  espera = null;
  primeira = null;
  tentativas = 6;
  estado = iniciar([{ id: "pares", quantidade: 3 }]);
  const cartas = ["Sino", "Lente", "Chave", "Sino", "Lente", "Chave"];
  for (let i = cartas.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [cartas[i], cartas[j]] = [cartas[j], cartas[i]];
  }
  alvos.replaceChildren();
  placar.textContent = "0 de 3 pares · 6 tentativas";
  cartas.forEach((valor, i) => {
    const botao = document.createElement("button");
    const esconder = () => { botao.textContent = "Casa " + (i + 1); botao.disabled = false; };
    esconder();
    botao.onclick = () => {
      if (espera || tentativas === 0 || botao.disabled) return;
      botao.textContent = valor;
      botao.disabled = true;
      if (!primeira) { primeira = { valor, esconder }; return; }
      const anterior = primeira;
      primeira = null;
      tentativas--;
      if (anterior.valor === valor) {
        registrar(estado, "pares", valor);
      }
      if (estado.concluido || tentativas === 0) {
        for (const casa of alvos.children) casa.disabled = true;
        placar.textContent = estado.concluido ? "Farol aceso! Você recuperou os três sinais." : "A maré cobriu as pistas. Tente outra vez.";
        return;
      }
      placar.textContent = estado.metas[0].atual + " de 3 pares · Tentativas restantes: " + tentativas;
      if (anterior.valor !== valor) {
        espera = setTimeout(() => { anterior.esconder(); esconder(); espera = null; }, 800);
      }
    };
    alvos.append(botao);
  });
}
document.querySelector("#reiniciar").onclick = novoJogo;
novoJogo();
