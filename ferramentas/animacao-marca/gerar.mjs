// Renderiza a animação da marca (cena.html) e gera os arquivos usados no README e no portal.
//
// Uso: node ferramentas/animacao-marca/gerar.mjs [--previa]
// Precisa de: Node 18+, o pacote playwright com Chromium e ffmpeg no PATH.
// --previa fotografa oito quadros espalhados e o banner (em PREVIA_DIR ou na pasta temporária) para conferir antes.
// A fonte do título vem de assets/fonts/Unbounded-variavel.ttf (OFL); o Chromium abre com acesso a arquivos locais para lê-la.
//
// Saídas:
//   assets/brand/bola-de-neve.mp4, .gif (README) e .jpg (último quadro, também fundo do banner)
//   site/media/bola-de-neve.mp4, .webm e .webp (fundo da abertura do portal: versão ?fundo, sem o nome)
//   assets/brand/banner-rastro.jpg e site/media/banner-rastro.jpg (prévia social do GitHub)
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, copyFileSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
// require funciona também com o playwright instalado de forma global.
const { chromium } = createRequire(import.meta.url)("playwright");
const RAIZ = resolve(AQUI, "../..");
const previa = process.argv.includes("--previa");
const ff = (...a) => execFileSync("ffmpeg", ["-y", "-loglevel", "error", ...a], { stdio: "inherit" });

const pasta = mkdtempSync(join(tmpdir(), "bola-de-neve-"));
const fundo = join(pasta, "fundo");
mkdirSync(fundo);
const abrir = () => chromium.launch({ args: ["--allow-file-access-from-files"] });

// Fotografa os quadros pedidos de uma versão da cena (parâmetros da URL) numa pasta.
async function capturar(parametros, dir, escala, quadros) {
  const nav = await abrir();
  const pagina = await nav.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: escala });
  await pagina.goto(pathToFileURL(join(AQUI, "cena.html")).href + "?parado" + parametros);
  await pagina.evaluate(() => window.pronto);
  const total = await pagina.evaluate(() => window.QUADROS);
  for (const q of quadros(total)) {
    await pagina.evaluate(n => window.desenhar(n), q);
    await pagina.screenshot({ path: join(dir, `q${String(q).padStart(4, "0")}.png`) });
  }
  await nav.close();
  return total;
}
const escolher = t => previa ? [0, .12, .18, .3, .45, .6, .78, 1].map(f => Math.round(f * (t - 1))) : [...Array(t).keys()];
const total = await capturar("", pasta, 1, escolher);

if (previa) {
  const destino = process.env.PREVIA_DIR || join(tmpdir(), "bola-de-neve-previa");
  mkdirSync(destino, { recursive: true });
  for (const q of escolher(total)) copyFileSync(join(pasta, `q${String(q).padStart(4, "0")}.png`), join(destino, `previa-${q}.png`));
  await fazerBanner(join(destino, "previa-banner.png"));
  console.log(`Prévia em ${destino}`);
} else {
  const entrada = ["-framerate", "24", "-i", join(pasta, "q%04d.png")];
  const brand = join(RAIZ, "assets/brand"), media = join(RAIZ, "site/media");
  // README: a versão com o nome no fim.
  ff(...entrada, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-preset", "slow", "-movflags", "+faststart", join(brand, "bola-de-neve.mp4"));
  // GIF do README: 640 px, 12 quadros por segundo e paleta própria da cena.
  ff(...entrada, "-vf", "fps=12,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a", join(brand, "bola-de-neve.gif"));
  const ultimo = join(pasta, `q${String(total - 1).padStart(4, "0")}.png`);
  ff("-i", ultimo, "-q:v", "3", join(brand, "bola-de-neve.jpg"));
  // Portal: a versão de fundo (sem o nome, que fica no HTML), em 1920x1080 para ocupar a tela inteira.
  await capturar("&fundo", fundo, 1.5, t => [...Array(t).keys()]);
  const entradaFundo = ["-framerate", "24", "-i", join(fundo, "q%04d.png")];
  ff(...entradaFundo, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "slow", "-movflags", "+faststart", join(media, "bola-de-neve.mp4"));
  ff(...entradaFundo, "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", "-b:v", "0", "-crf", "38", "-threads", "2", join(media, "bola-de-neve.webm"));
  ff("-i", join(fundo, `q${String(total - 1).padStart(4, "0")}.png`), "-vf", "scale=1600:-1", "-quality", "80", join(media, "bola-de-neve.webp"));
  // Banner social do GitHub (1280x640): o quadro final em versão larga, com a frase no céu.
  await fazerBanner(join(pasta, "banner.png"));
  ff("-i", join(pasta, "banner.png"), "-q:v", "2", join(brand, "banner-rastro.jpg"));
  copyFileSync(join(brand, "banner-rastro.jpg"), join(media, "banner-rastro.jpg"));
  console.log("Animação e banner gerados em assets/brand/ e site/media/.");
}
rmSync(pasta, { recursive: true, force: true });

async function fazerBanner(arquivo) {
  const nav = await abrir();
  const p = await nav.newPage({ viewport: { width: 1280, height: 640 }, deviceScaleFactor: 1 });
  await p.goto(pathToFileURL(join(AQUI, "cena.html")).href + "?parado&banner");
  await p.evaluate(() => window.pronto);
  await p.evaluate(n => window.desenhar(n), total - 1);
  await p.screenshot({ path: arquivo });
  await nav.close();
}
