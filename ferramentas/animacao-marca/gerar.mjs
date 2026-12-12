// Renderiza a animação da marca (cena.html) e gera os arquivos usados no README e no portal.
//
// Uso: node ferramentas/animacao-marca/gerar.mjs [--previa]
// Precisa de: Node 18+, o pacote playwright com Chromium e ffmpeg no PATH.
// --previa fotografa só os quadros 0, 60, 118 e 149 (em PREVIA_DIR ou na pasta temporária) para conferir antes.
//
// Saídas:
//   assets/brand/bola-de-neve.mp4, .gif (README) e .jpg (último quadro, também fundo do banner)
//   site/media/bola-de-neve.mp4, .webm e .webp (abertura do portal)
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
const navegador = await chromium.launch();
const pagina = await navegador.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
await pagina.goto(pathToFileURL(join(AQUI, "cena.html")).href + "?parado");
const total = await pagina.evaluate(() => window.QUADROS);
const lista = previa ? [0, 60, 118, total - 1] : [...Array(total).keys()];
for (const q of lista) {
  await pagina.evaluate(n => window.desenhar(n), q);
  await pagina.screenshot({ path: join(pasta, `q${String(q).padStart(4, "0")}.png`) });
}
await navegador.close();

if (previa) {
  const destino = process.env.PREVIA_DIR || join(tmpdir(), "bola-de-neve-previa");
  mkdirSync(destino, { recursive: true });
  for (const q of lista) copyFileSync(join(pasta, `q${String(q).padStart(4, "0")}.png`), join(destino, `previa-${q}.png`));
  console.log(`Prévia em ${destino}`);
} else {
  const entrada = ["-framerate", "24", "-i", join(pasta, "q%04d.png")];
  const brand = join(RAIZ, "assets/brand"), media = join(RAIZ, "site/media");
  ff(...entrada, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-preset", "slow", "-movflags", "+faststart", join(brand, "bola-de-neve.mp4"));
  copyFileSync(join(brand, "bola-de-neve.mp4"), join(media, "bola-de-neve.mp4"));
  ff(...entrada, "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "36", "-row-mt", "1", join(media, "bola-de-neve.webm"));
  // GIF do README: 640 px, 12 quadros por segundo e paleta própria da cena.
  ff(...entrada, "-vf", "fps=12,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a", join(brand, "bola-de-neve.gif"));
  const ultimo = join(pasta, `q${String(total - 1).padStart(4, "0")}.png`);
  ff("-i", ultimo, "-q:v", "3", join(brand, "bola-de-neve.jpg"));
  ff("-i", ultimo, "-vf", "scale=960:-1", "-quality", "82", join(media, "bola-de-neve.webp"));
  // Banner social do GitHub (1280x640): o quadro final em versão larga, com a frase no céu.
  const nav2 = await chromium.launch();
  const p2 = await nav2.newPage({ viewport: { width: 1280, height: 640 }, deviceScaleFactor: 1 });
  await p2.goto(pathToFileURL(join(AQUI, "cena.html")).href + "?parado&banner");
  await p2.evaluate(n => window.desenhar(n), total - 1);
  await p2.screenshot({ path: join(pasta, "banner.png") });
  await nav2.close();
  ff("-i", join(pasta, "banner.png"), "-q:v", "2", join(brand, "banner-rastro.jpg"));
  copyFileSync(join(brand, "banner-rastro.jpg"), join(media, "banner-rastro.jpg"));
  console.log("Animação e banner gerados em assets/brand/ e site/media/.");
}
rmSync(pasta, { recursive: true, force: true });
