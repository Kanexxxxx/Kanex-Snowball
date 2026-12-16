#!/usr/bin/env node
/**
 * Kanex Snowball — CLI Universal em Node.js 18+ (zero dependências externas).
 * Paridade canônica com cli/go/ e snowball_cli/:
 * init, install, remove, revert, update, verify, search, info, list, status, resume, doctor, cache, contribute, version, help.
 */
import { createHash, randomBytes } from "node:crypto";
import {
  existsSync,
  lstatSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  renameSync,
  rmSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { arch, cpus, homedir, platform, totalmem } from "node:os";
import { dirname, isAbsolute, join, posix, relative, resolve, sep } from "node:path";
import { spawnSync } from "node:child_process";
import { gunzipSync } from "node:zlib";
import { fileURLToPath } from "node:url";

const VERSION = "2.2.0";
const MAX_FILE_BYTES = 2_500_000;
const MAX_TREE_BYTES = 6_000_000;
const CACHE_TTL_MS = 24 * 3600 * 1000;
const RE_SHA40 = /^[0-9a-f]{40}$/;
const RE_HEX32 = /^[0-9a-f]{32}$/;
const RE_NOME = /^[a-z0-9][a-z0-9-]{0,79}$/;

const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const AUTO_KIT = resolve(SCRIPT_DIR, "..");

const ENV_TARGETS = {
  claude: { skillsDir: ".claude/skills", agentsDir: ".claude/agents", entryFile: "CLAUDE.md", agentExt: ".md" },
  codex: { skillsDir: ".agents/skills", agentsDir: ".codex/agents", entryFile: "AGENTS.md", agentExt: ".toml" },
  antigravity: { skillsDir: ".agents/skills", agentsDir: ".agents/agents", entryFile: "AGENTS.md", agentExt: ".md" },
  gemini: { skillsDir: ".agents/skills", agentsDir: ".gemini/agents", entryFile: "GEMINI.md", agentExt: ".md" },
  portatil: { skillsDir: "capacidades/skills", agentsDir: "capacidades/agentes", entryFile: "AGENTS.md", agentExt: ".md" },
};

const STOPWORDS = new Set([
  "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas", "um", "uma", "com", "para", "pra", "por", "que",
  "como", "quero", "preciso", "meu", "minha", "o", "a", "os", "as", "e", "ou", "se", "eu", "ela", "ele",
  "sem", "so", "nao", "tenho", "ter", "posso", "depois", "antes", "ja", "mais", "muito", "isso", "esse", "essa",
  "quando", "onde", "qual", "ao", "aos", "the", "and", "for", "to", "of", "my",
]);

const URL_REPOSITORIO = "https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/";

// Mesmas regras de snowball_cli/motor.py: intenções em linguagem do dia a dia e pontuação por cobertura.
function textoDeBusca(s) {
  return " " + foldASCII(s).split(/[^a-z0-9]+/).join(" ").trim() + " ";
}

function intencoesDaBusca(query, dados) {
  const q = textoDeBusca(query);
  return (dados.intencoes || []).filter((it) =>
    (it.quando || []).every((grupo) => grupo.some((t) => q.includes(" " + foldASCII(t)))));
}

function pontuar(base, extras, rebaixar, nome, categoria, uso) {
  const nNome = foldASCII(nome || "");
  const nCat = foldASCII(categoria || "");
  const nUso = foldASCII(uso || "");
  const tudo = `${nNome} ${nCat} ${nUso}`;
  let sc = 0;
  let cobertas = 0;
  for (const w of base) {
    let achou = false;
    if (nNome.includes(w)) { sc += 5; achou = true; }
    if (nCat.includes(w)) { sc += 3; achou = true; }
    if (nUso.includes(w)) { sc += 2; achou = true; }
    if (achou) cobertas++;
  }
  for (const s of extras) if (tudo.includes(s)) sc += 1.2;
  if (base.length) sc *= 0.5 + cobertas / base.length;
  if (rebaixar.some((r) => tudo.includes(foldASCII(r)))) sc *= 0.3;
  return sc;
}

const SINONIMOS = {
  voz: ["narracao", "tts", "audio", "fala", "locucao", "kokoro", "elevenlabs"],
  legenda: ["legendas", "srt", "transcricao", "whisper", "sincronia"],
  video: ["clipe", "montagem", "edicao", "ffmpeg", "shorts", "piloto"],
  animacao: ["animar", "motion", "personagem", "3d", "blender", "rossark", "hyperframes"],
  site: ["web", "frontend", "landing", "pagina", "html", "interface", "ui", "ux", "design"],
  jogo: ["jogos", "game", "godot", "roblox", "mecanica", "prototipo", "3d"],
  pagamento: ["checkout", "pix", "stripe", "asaas", "sandbox", "cobranca"],
  seguranca: ["licenca", "privacidade", "auditoria", "quarentena", "governanca"],
};

function defaultCacheDir() {
  if (process.env.SNOWBALL_CACHE) return resolve(process.env.SNOWBALL_CACHE);
  if (platform() === "win32" && process.env.LOCALAPPDATA) {
    return join(process.env.LOCALAPPDATA, "KanexSnowball", "cache");
  }
  return join(homedir(), ".cache", "kanex-snowball");
}

function sha256(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

function gitBlobSha1(buf) {
  const header = Buffer.from(`blob ${buf.length}\0`, "ascii");
  return createHash("sha1").update(header).update(buf).digest("hex");
}

function foldASCII(s) {
  return String(s || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

// Mostra uma família de skills (mesmo propósito, fontes diferentes) uma vez só, pela recomendada,
// na posição do membro mais bem colocado. Devolve também as outras versões de cada recomendada.
function agruparFamilias(hits, familias, porNome) {
  const familiaDe = new Map();
  for (const f of familias) {
    if (!porNome.has(f.recomendada)) continue;
    for (const m of [f.recomendada, ...(f.alternativas || [])]) familiaDe.set(m, f);
  }
  const vistas = new Set();
  const ficam = [];
  for (const h of hits) {
    const f = familiaDe.get(h.it.nome);
    if (!f) ficam.push(h);
    else if (!vistas.has(f.recomendada)) {
      vistas.add(f.recomendada);
      ficam.push({ ...h, it: porNome.get(f.recomendada) });
    }
  }
  const outras = new Map(familias.map((f) => [f.recomendada, [...(f.alternativas || [])]]));
  return { ficam, outras };
}

function tokenize(s) {
  return [...new Set(foldASCII(s).split(/[^a-z0-9]+/).filter((w) => w.length >= 2 && !STOPWORDS.has(w)))];
}

function expandSynonyms(words) {
  const base = new Set(words);
  const extra = new Set();
  for (const w of words) {
    if (SINONIMOS[w]) SINONIMOS[w].forEach((x) => { if (!base.has(x)) extra.add(x); });
    for (const [k, arr] of Object.entries(SINONIMOS)) {
      if (arr.includes(w) && !base.has(k)) extra.add(k);
    }
  }
  return [...extra];
}

function validateRelPosix(rel) {
  if (!rel || rel.startsWith("/") || rel.includes("\\") || rel.includes(":")) {
    throw new Error(`Caminho inválido na distribuição: ${rel}`);
  }
  for (const part of rel.split("/")) {
    if (!part || part === "." || part === ".." || part === ".git") {
      throw new Error(`Segmento proibido no caminho: ${rel}`);
    }
  }
}

function ensureInside(root, target) {
  const absRoot = resolve(root);
  const absTarget = resolve(target);
  const rel = relative(absRoot, absTarget);
  if (rel === ".." || rel.startsWith(".." + sep) || isAbsolute(rel)) {
    throw new Error(`Caminho escapa da raiz permitida: ${target}`);
  }
}

function rejectSymlinkChain(root, target) {
  ensureInside(root, target);
  const absRoot = resolve(root);
  const absTarget = resolve(target);
  if (existsSync(absRoot) && lstatSync(absRoot).isSymbolicLink()) {
    throw new Error(`Link simbólico não permitido na raiz: ${absRoot}`);
  }
  const rel = relative(absRoot, absTarget);
  if (!rel) return;
  let cur = absRoot;
  for (const part of rel.split(sep)) {
    cur = join(cur, part);
    if (!existsSync(cur)) break;
    if (lstatSync(cur).isSymbolicLink()) {
      throw new Error(`Link simbólico não permitido: ${cur}`);
    }
  }
}

function writeFileAtomic(target, data) {
  const dir = dirname(target);
  mkdirSync(dir, { recursive: true });
  const tmp = join(dir, `.snowball-tmp-${randomBytes(6).toString("hex")}`);
  try {
    writeFileSync(tmp, data);
    renameSync(tmp, target);
  } catch (err) {
    try { rmSync(tmp, { force: true }); } catch {}
    throw err;
  }
}

function isAllowedAdapterDir(rel) {
  const parts = rel.replace(/\\/g, "/").split("/");
  if (parts.length < 3) return false;
  const pref = `${parts[0]}/${parts[1]}`;
  return Object.values(ENV_TARGETS).some((t) => pref === t.skillsDir || pref === t.agentsDir);
}

class Source {
  constructor({ localRoot = "", cacheDir = "", revision = "", offline = false } = {}) {
    this.localRoot = localRoot ? resolve(localRoot) : "";
    this.cacheDir = cacheDir ? resolve(cacheDir) : defaultCacheDir();
    this.revision = revision || "";
    this.offline = Boolean(offline);
    this.repoApi = (process.env.SNOWBALL_API_BASE || "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball").replace(/\/+$/, "");
    this.rawBase = (process.env.SNOWBALL_RAW_BASE || "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball").replace(/\/+$/, "");
    // Caminho alternativo quando a API REST recusa (60 consultas/h por IP sem login;
    // em CGNAT o limite costuma estar esgotado): Git por HTTP + pacote .tar.gz da revisão.
    this.gitBase = (process.env.SNOWBALL_GIT_BASE ?? "https://github.com/Kanexxxxx/Kanex-Snowball").replace(/\/+$/, "");
    this.codeloadBase = (process.env.SNOWBALL_CODELOAD_BASE ?? "https://codeload.github.com/Kanexxxxx/Kanex-Snowball/tar.gz").replace(/\/+$/, "");
    const idle = Number(process.env.SNOWBALL_HTTP_IDLE_MS);
    this.idleMs = Number.isFinite(idle) && idle >= 200 && idle <= 600_000 ? idle : 25_000;
    this._tree = null;
  }

  async revisionViaGit() {
    if (!this.gitBase) throw new Error("caminho alternativo desativado");
    const advert = (await this.httpGetLimited(`${this.gitBase}/info/refs?service=git-upload-pack`, 1_000_000)).toString("utf8");
    const ref = " refs/heads/main";
    for (const line of advert.split("\n")) {
      const i = line.indexOf(ref);
      if (i < 40) continue;
      const rest = line.slice(i + ref.length);
      if (rest && rest[0] !== "\0") continue; // ex.: refs/heads/main-antiga
      const cand = line.slice(i - 40, i);
      if (RE_SHA40.test(cand)) return cand;
    }
    throw new Error("refs/heads/main não encontrada na resposta do Git");
  }

  // Extrai o pacote da revisão uma única vez no cache e passa a ler dele.
  async useSnapshot(rev) {
    if (!RE_SHA40.test(rev)) throw new Error(`Revisão inválida para o pacote: ${rev}`);
    const dest = join(this.cacheDir, "snapshots", rev);
    const marker = join(dest, ".snowball-snapshot-ok");
    if (!existsSync(marker)) {
      if (this.offline) throw new Error("Modo --offline sem cópia da biblioteca em cache.");
      if (!this.codeloadBase) throw new Error("caminho alternativo desativado");
      // O codeload às vezes não responde; uma segunda tentativa resolve. Erro 4xx não se repete.
      let gz;
      for (let tentativa = 1; ; tentativa += 1) {
        try {
          gz = await this.httpGetLimited(`${this.codeloadBase}/${rev}`, 64_000_000);
          break;
        } catch (err) {
          if (tentativa >= 2 || /HTTP 4\d\d|excedeu limite/.test(String(err?.message))) throw err;
        }
      }
      const tar = gunzipSync(gz, { maxOutputLength: 400_000_000 });
      mkdirSync(dirname(dest), { recursive: true });
      const tmp = mkdtempSync(join(dirname(dest), `${rev.slice(0, 12)}-tmp-`));
      try {
        let files = 0;
        let total = 0;
        let paxPath = "";
        for (let off = 0; off + 512 <= tar.length; ) {
          const hdr = tar.subarray(off, off + 512);
          if (hdr.every((b) => b === 0)) break;
          const field = (a, b) => hdr.subarray(a, b).toString("utf8").replace(/\0.*$/s, "");
          const size = parseInt(field(124, 136).trim() || "0", 8);
          const type = String.fromCharCode(hdr[156] || 48);
          const body = tar.subarray(off + 512, off + 512 + size);
          if (Number.isNaN(size) || size < 0 || body.length !== size) throw new Error("Pacote da biblioteca incompleto ou inválido.");
          off += 512 + Math.ceil(size / 512) * 512;
          if (type === "x") {
            const m = /(?:^|\n)\d+ path=([^\n]*)\n/.exec(body.toString("utf8"));
            paxPath = m ? m[1] : "";
            continue;
          }
          if (type === "g") continue;
          const prefix = field(345, 500);
          const name = paxPath || (prefix ? `${prefix}/${field(0, 100)}` : field(0, 100));
          paxPath = "";
          if (type !== "0" || !name.includes("/")) continue; // diretórios são recriados; links ficam de fora
          const rel = name.slice(name.indexOf("/") + 1);
          if (!rel) continue;
          validateRelPosix(rel);
          if (size > MAX_FILE_BYTES) continue; // mídia grande não é lida pela CLI
          files += 1;
          total += size;
          if (files > 40_000 || total > 200_000_000) throw new Error("Pacote da biblioteca excede os limites de segurança.");
          const target = join(tmp, ...rel.split("/"));
          const relCheck = relative(tmp, target);
          if (!relCheck || relCheck.startsWith("..") || isAbsolute(relCheck)) throw new Error(`Caminho fora da raiz no pacote: ${rel}`);
          mkdirSync(dirname(target), { recursive: true });
          writeFileSync(target, body, { flag: "wx" });
        }
        if (files === 0) throw new Error("Pacote da biblioteca vazio.");
        writeFileSync(join(tmp, ".snowball-snapshot-ok"), `${rev}\n`);
        rmSync(dest, { recursive: true, force: true });
        renameSync(tmp, dest);
      } finally {
        rmSync(tmp, { recursive: true, force: true });
      }
    }
    this.localRoot = resolve(dest);
    this.revision = rev;
    this._tree = null;
  }

  // Tempo de espera por inatividade (renovado a cada pedaço recebido) e teto total:
  // um pacote de 20 MB numa conexão lenta não é cortado, mas um servidor parado é.
  // O limite de bytes vale durante o download, não depois de tudo na memória.
  async httpGetLimited(url, limit, { idleMs = this.idleMs, totalMs = 300_000 } = {}) {
    if (this.offline) throw new Error(`Modo --offline ativo: acesso bloqueado a ${url}`);
    const ctrl = new AbortController();
    const stop = (msg) => () => ctrl.abort(new Error(msg));
    let idle = setTimeout(stop(`sem resposta por ${idleMs / 1000} s ao consultar ${url}`), idleMs);
    const total = setTimeout(stop(`tempo total de ${totalMs / 1000} s esgotado ao consultar ${url}`), totalMs);
    const touch = () => {
      clearTimeout(idle);
      idle = setTimeout(stop(`download parado por ${idleMs / 1000} s: ${url}`), idleMs);
    };
    try {
      const resp = await fetch(url, {
        headers: { "User-Agent": `Kanex-Snowball-CLI/${VERSION}` },
        signal: ctrl.signal,
      });
      if (!resp.ok) {
        try { await resp.body?.cancel(); } catch {}
        throw new Error(`HTTP ${resp.status} ao consultar ${url}`);
      }
      if (!resp.body) return Buffer.alloc(0);
      const reader = resp.body.getReader();
      const chunks = [];
      let size = 0;
      for (;;) {
        touch();
        const { done, value } = await reader.read();
        if (done) break;
        size += value.length;
        if (size > limit) {
          try { await reader.cancel(); } catch {}
          throw new Error(`Download excedeu limite de ${limit} bytes: ${url}`);
        }
        chunks.push(value);
      }
      return Buffer.concat(chunks, size);
    } catch (err) {
      if (ctrl.signal.aborted && ctrl.signal.reason instanceof Error) throw ctrl.signal.reason;
      throw err;
    } finally {
      clearTimeout(idle);
      clearTimeout(total);
    }
  }

  async resolveRevision() {
    if (this.localRoot) return this.revision || "copia-local";
    if (this.revision) {
      if (!RE_SHA40.test(this.revision)) throw new Error(`Revisão inválida (esperado SHA de 40 hex): ${this.revision}`);
      return this.revision;
    }
    const headFile = join(this.cacheDir, "head.json");
    if (existsSync(headFile)) {
      try {
        const cached = JSON.parse(readFileSync(headFile, "utf8"));
        if (RE_SHA40.test(cached.sha) && (this.offline || (Date.now() - cached.ts) < CACHE_TTL_MS)) {
          this.revision = cached.sha;
          return cached.sha;
        }
      } catch {}
    }
    if (this.offline) {
      throw new Error("Modo --offline sem revisão em cache; conecte-se uma vez ou use --fonte-local.");
    }
    let sha;
    try {
      const raw = await this.httpGetLimited(`${this.repoApi}/git/ref/heads/main`, 256 * 1024);
      sha = JSON.parse(raw.toString("utf8"))?.object?.sha || "";
    } catch (errApi) {
      try {
        sha = await this.revisionViaGit();
      } catch (errGit) {
        throw new Error(`${errApi.message}; caminho alternativo também falhou: ${errGit.message}`);
      }
    }
    if (!RE_SHA40.test(sha)) throw new Error(`Revisão inválida retornada pelo GitHub: ${sha}`);
    this.revision = sha;
    writeFileAtomic(headFile, JSON.stringify({ sha, ts: Date.now() }));
    return sha;
  }

  async loadTree() {
    if (this._tree) return this._tree;
    if (this.localRoot) {
      const entries = new Map();
      const walk = (dir) => {
        for (const ent of readdirSync(dir, { withFileTypes: true })) {
          const full = join(dir, ent.name);
          if (ent.isSymbolicLink()) throw new Error(`Link simbólico encontrado na fonte local: ${full}`);
          if (ent.isDirectory()) {
            if ([".git", "__pycache__", "node_modules", ".vscode"].includes(ent.name)) continue;
            walk(full);
          } else if (ent.isFile()) {
            const relPosix = relative(this.localRoot, full).split(sep).join("/");
            const st = statSync(full);
            entries.set(relPosix, { path: relPosix, mode: "100644", type: "blob", size: st.size, sha: "" });
          }
        }
      };
      walk(this.localRoot);
      this._tree = entries;
      return entries;
    }

    const rev = await this.resolveRevision();
    const treeFile = join(this.cacheDir, "trees", `${rev}.json`);
    let raw;
    if (existsSync(treeFile)) {
      raw = readFileSync(treeFile);
    } else if (existsSync(join(this.cacheDir, "snapshots", rev, ".snowball-snapshot-ok"))) {
      await this.useSnapshot(rev);
      return this.loadTree();
    } else {
      try {
        raw = await this.httpGetLimited(`${this.repoApi}/git/trees/${rev}?recursive=1`, MAX_TREE_BYTES);
      } catch (errApi) {
        try {
          await this.useSnapshot(rev);
        } catch (errPack) {
          throw new Error(`${errApi.message}; caminho alternativo também falhou: ${errPack.message}`);
        }
        return this.loadTree();
      }
      writeFileAtomic(treeFile, raw);
    }
    const doc = JSON.parse(raw.toString("utf8"));
    if (doc.truncated !== false) {
      throw new Error("O GitHub retornou uma árvore incompleta (truncated=true); operação abortada por segurança.");
    }
    const entries = new Map();
    for (const item of doc.tree || []) {
      if (item.type === "blob") entries.set(item.path, item);
    }
    this._tree = entries;
    return entries;
  }

  async listPrefix(prefix) {
    const tree = await this.loadTree();
    return [...tree.keys()].filter((p) => p.startsWith(prefix)).sort();
  }

  async hasFile(rel) {
    const tree = await this.loadTree();
    return tree.has(rel);
  }

  async readFile(rel) {
    validateRelPosix(rel);
    const tree = await this.loadTree();
    const entry = tree.get(rel);
    if (!entry) throw new Error(`Arquivo não encontrado na origem: ${rel}`);
    if (!["100644", "100755"].includes(entry.mode)) {
      throw new Error(`Modo de arquivo proibido (${entry.mode}) para ${rel}`);
    }
    if (entry.size < 0 || entry.size > MAX_FILE_BYTES) {
      throw new Error(`Arquivo fora do limite permitido (${entry.size} bytes): ${rel}`);
    }
    if (this.localRoot) {
      const full = join(this.localRoot, ...rel.split("/"));
      rejectSymlinkChain(this.localRoot, full);
      const buf = readFileSync(full);
      if (buf.length > MAX_FILE_BYTES) throw new Error(`Arquivo local excedeu limite: ${rel}`);
      return buf;
    }
    if (!RE_SHA40.test(entry.sha)) throw new Error(`Blob SHA inválido no manifesto para ${rel}`);
    const blobCache = join(this.cacheDir, "blobs", entry.sha);
    if (existsSync(blobCache)) {
      const cached = readFileSync(blobCache);
      if (cached.length === entry.size && gitBlobSha1(cached) === entry.sha) return cached;
    }
    const rev = await this.resolveRevision();
    const encoded = rel.split("/").map(encodeURIComponent).join("/");
    const buf = await this.httpGetLimited(`${this.rawBase}/${rev}/${encoded}`, entry.size);
    if (buf.length !== entry.size || gitBlobSha1(buf) !== entry.sha) {
      throw new Error(`Falha de integridade (blob SHA-1/tamanho divergente) em ${rel}`);
    }
    writeFileAtomic(blobCache, buf);
    return buf;
  }
}

function adaptAgent(rawBuf, ambiente, filename) {
  const text = rawBuf.toString("utf8").replace(/^\uFEFF/, "");
  if (ambiente === "claude" || ambiente === "portatil") return Buffer.from(text, "utf8");
  const idx1 = text.indexOf("---");
  const idx2 = idx1 >= 0 ? text.indexOf("---", idx1 + 3) : -1;
  if (idx1 < 0 || idx2 < 0 || text.slice(0, idx1).trim() !== "") {
    throw new Error(`Frontmatter inválido no especialista ${filename}`);
  }
  const meta = {};
  for (const line of text.slice(idx1 + 3, idx2).trim().split(/\r?\n/)) {
    const pos = line.indexOf(": ");
    if (pos > 0) meta[line.slice(0, pos).trim()] = line.slice(pos + 2).trim();
  }
  const nome = meta.name || filename.replace(/\.md$/, "");
  const desc = meta.description || "";
  const nota = "\nDevolva relatório no chat quando escrever arquivos não estiver autorizado. O ambiente anfitrião decide ferramentas disponíveis, novas permissões e delegação.";
  const body = text.slice(idx2 + 3).trim() + nota;
  if (ambiente === "codex") {
    return Buffer.from(`name = ${JSON.stringify(nome)}\ndescription = ${JSON.stringify(desc)}\ndeveloper_instructions = ${JSON.stringify(body)}\n`, "utf8");
  }
  if (ambiente === "gemini") {
    return Buffer.from(`---\nname: ${nome}\ndescription: ${JSON.stringify(desc)}\nkind: local\ntools: [read_file, grep_search, glob]\n---\n\n${body}\n`, "utf8");
  }
  return Buffer.from(`---\nname: ${nome}\ndescription: ${JSON.stringify(desc)}\nmainAgent: false\nsubagent: true\ncommandExecutionPolicy: off\ntools: [read_file]\n---\n\n${body}\n`, "utf8");
}

function readProjectEnv(projectDir) {
  if (!existsSync(join(projectDir, ".projeto-diretor"))) {
    throw new Error(`'${projectDir}' não é um projeto Kanex Snowball (ausência de .projeto-diretor).`);
  }
  const manifest = join(projectDir, "projeto.json");
  if (existsSync(manifest)) {
    const m = JSON.parse(readFileSync(manifest, "utf8"));
    if (m.ambiente) {
      if (!ENV_TARGETS[m.ambiente]) throw new Error(`Ambiente não reconhecido em projeto.json: ${m.ambiente}`);
      return m.ambiente;
    }
  }
  return "claude";
}

async function resolvePackMembers(src, pack) {
  if (!RE_NOME.test(pack)) throw new Error(`Nome de pacote inválido: ${pack}`);
  const rawTxt = (await src.readFile(`pacotes/${pack}.txt`)).toString("utf8").replace(/^\uFEFF/, "");
  const skills = rawTxt.split(/\r?\n/).map((l) => l.trim()).filter((l) => l && !l.startsWith("#"));
  for (const s of skills) {
    if (!RE_NOME.test(s)) throw new Error(`Nome de skill inválido no pacote ${pack}: ${s}`);
  }
  let agents = [];
  if (await src.hasFile("pacotes/agentes.json")) {
    const mapa = JSON.parse((await src.readFile("pacotes/agentes.json")).toString("utf8"));
    agents = mapa[pack] || [];
    for (const a of agents) {
      if (!RE_NOME.test(a)) throw new Error(`Nome de especialista inválido no pacote ${pack}: ${a}`);
    }
  }
  return { skills, agents };
}

async function collectSkillFiles(src, name) {
  if (!RE_NOME.test(name)) throw new Error(`Nome de skill inválido: ${name}`);
  const prefix = `skills/${name}/`;
  const paths = await src.listPrefix(prefix);
  if (!paths.length) throw new Error(`Skill não encontrada: ${name}`);
  let hasSkill = false;
  let hasLicense = false;
  const files = {};
  for (const p of paths) {
    const rel = p.slice(prefix.length);
    if (rel === "SKILL.md") hasSkill = true;
    if (["LICENSE", "LICENSE.txt", "LICENSE.md"].includes(rel)) hasLicense = true;
    files[rel] = await src.readFile(p);
  }
  if (!hasSkill || !hasLicense) throw new Error(`Skill incompleta (${name}): exige SKILL.md e LICENSE`);
  return files;
}

async function collectAgentFile(src, name, ambiente) {
  if (!RE_NOME.test(name)) throw new Error(`Nome de especialista inválido: ${name}`);
  const raw = await src.readFile(`recursos/agentes/${name}.md`);
  const adapted = adaptAgent(raw, ambiente, `${name}.md`);
  const t = ENV_TARGETS[ambiente];
  return { body: adapted, relDest: `${t.agentsDir}/${name}${t.agentExt}` };
}

function hashTargetTree(root, relResource) {
  const full = join(root, ...relResource.split("/"));
  rejectSymlinkChain(root, full);
  const st = lstatSync(full);
  const out = {};
  if (!st.isDirectory()) {
    out["."] = sha256(readFileSync(full));
    return out;
  }
  const walk = (dir) => {
    for (const ent of readdirSync(dir, { withFileTypes: true })) {
      const p = join(dir, ent.name);
      if (ent.isSymbolicLink()) throw new Error(`Link simbólico detectado em ${p}`);
      if (ent.isDirectory()) walk(p);
      else if (ent.isFile()) {
        const rel = relative(full, p).split(sep).join("/");
        out[rel] = sha256(readFileSync(p));
      }
    }
  };
  walk(full);
  return out;
}

function equalHashMaps(a, b) {
  const ka = Object.keys(a);
  const kb = Object.keys(b);
  if (ka.length !== kb.length) return false;
  return ka.every((k) => a[k] === b[k]);
}

function loadAllReceipts(projectDir) {
  const recDir = join(projectDir, ".agente-local", "instalacoes");
  if (!existsSync(recDir)) return [];
  const out = [];
  for (const name of readdirSync(recDir).filter((n) => n.endsWith(".json")).sort()) {
    const data = JSON.parse(readFileSync(join(recDir, name), "utf8"));
    if (!data.id) data.id = name.replace(/\.json$/, "");
    out.push(data);
  }
  out.sort((a, b) => String(a.criado_em || "").localeCompare(String(b.criado_em || "")));
  return out;
}

async function materializeResources(src, projectDir, ambiente, kind, name, { simular = false, forceOverwrite = false } = {}) {
  const t = ENV_TARGETS[ambiente];
  if (!t) throw new Error(`Ambiente inválido: ${ambiente}`);
  let skills = [];
  let agents = [];
  if (kind === "skill") skills = [name];
  else if (kind === "agent") agents = [name];
  else if (kind === "pack") ({ skills, agents } = await resolvePackMembers(src, name));
  else throw new Error(`Tipo inválido (use skill, agent ou pack): ${kind}`);

  const rev = await src.resolveRevision();
  const plan = [];
  for (const sk of skills) {
    plan.push({ relKey: `${t.skillsDir}/${sk}`, isDir: true, files: await collectSkillFiles(src, sk) });
  }
  for (const ag of agents) {
    const { body, relDest } = await collectAgentFile(src, ag, ambiente);
    plan.push({ relKey: relDest, isDir: false, files: { ".": body } });
  }

  const rec = {
    id: randomBytes(16).toString("hex"),
    recurso: name,
    tipo: kind,
    revisao: rev,
    ambiente,
    criado_em: new Date().toISOString(),
    arquivos: {},
  };

  let installedCount = 0;
  for (const item of plan) {
    const target = join(projectDir, ...item.relKey.split("/"));
    rejectSymlinkChain(projectDir, target);
    const exists = existsSync(target);
    if (simular || (exists && !forceOverwrite)) {
      console.log(`${exists ? "Existente" : "Planejado"}: ${item.relKey} (${Object.keys(item.files).length} arquivo(s))`);
      continue;
    }
    mkdirSync(dirname(target), { recursive: true });
    const hashes = {};
    if (item.isDir) {
      const stageDir = mkdtempSync(join(dirname(target), ".snowball-stage-"));
      try {
        for (const [relFile, data] of Object.entries(item.files)) {
          validateRelPosix(relFile);
          const destFile = join(stageDir, ...relFile.split("/"));
          ensureInside(stageDir, destFile);
          mkdirSync(dirname(destFile), { recursive: true });
          writeFileSync(destFile, data);
          hashes[relFile] = sha256(data);
        }
        if (exists && forceOverwrite) rmSync(target, { recursive: true, force: true });
        renameSync(stageDir, target);
      } catch (err) {
        try { rmSync(stageDir, { recursive: true, force: true }); } catch {}
        throw err;
      }
    } else {
      const data = item.files["."];
      writeFileAtomic(target, data);
      hashes["."] = sha256(data);
    }
    rec.arquivos[item.relKey] = hashes;
    installedCount++;
    console.log(`Instalado: ${item.relKey} (${Object.keys(hashes).length} arquivo(s))`);
  }

  if (!simular && installedCount > 0) {
    const recPath = join(projectDir, ".agente-local", "instalacoes", `${rec.id}.json`);
    writeFileAtomic(recPath, JSON.stringify(rec, null, 2) + "\n");
  }
  return { rec, installedCount };
}

function parseArgs(args) {
  const valueFlags = new Set(["pasta", "pack", "pacote", "tipo", "ambiente", "projeto", "limite", "cache", "revisao", "fonte-local"]);
  const positional = [];
  const values = {};
  const bools = {};
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a.startsWith("--")) {
      const key = a.slice(2);
      const eq = key.indexOf("=");
      if (eq > 0) {
        values[key.slice(0, eq)] = key.slice(eq + 1);
      } else if (valueFlags.has(key) && i + 1 < args.length) {
        values[key] = args[++i];
      } else {
        bools[key] = true;
      }
    } else {
      positional.push(a);
    }
  }
  return { positional, values, bools };
}

function hasCmd(cmd) {
  const probe = platform() === "win32" ? "where" : "which";
  return spawnSync(probe, [cmd], { stdio: "ignore" }).status === 0;
}

const SUBCOMMAND_HELP = {
  init: "snowball init <NomeDoProjeto> [--pack <pacote>] [--tipo geral|canal|jogo] [--ambiente claude|codex|gemini|antigravity|portatil] [--pasta <caminho>]\n  Cria a pasta do projeto com AGENTS.md, memória local (.agente-local/) e as skills do pacote.\n  --ambiente: onde a IA lê as skills (padrão: claude). Use portatil para qualquer outra IA.\n  --pasta: caminho completo da pasta do projeto que será criada (não a pasta-mãe).",
  install: "snowball install <skill|agent> <nome> [--projeto <dir>]\n  Instala uma skill ou um agente do catálogo no projeto atual.",
  remove: "snowball remove <skill|agent> <nome> [--projeto <dir>]\n  Remove algo instalado (guarda cópia para revert).",
  revert: "snowball revert [--projeto <dir>]\n  Desfaz a última instalação ou remoção.",
  update: "snowball update [--projeto <dir>]\n  Atualiza as skills instaladas para a versão do catálogo.",
  verify: "snowball verify [<dir>]\n  Confere o SHA-256 de tudo o que está instalado no projeto.",
  search: "snowball search \"<o que você precisa>\" [--limite N]\n  Procura skills, agentes, ferramentas e modelos no catálogo.",
  info: "snowball info <nome>\n  Mostra detalhes de um item do catálogo.",
  list: "snowball list [skills|agentes|pacotes]\n  Lista o catálogo.",
  status: "snowball status [<dir>]\n  Mostra o estado do projeto.",
  resume: "snowball resume [<dir>]\n  Mostra onde o projeto parou (PASSAGEM.md).",
  doctor: "snowball doctor [--json]\n  Diagnostica o ambiente (Git, Python, Node, acesso ao catálogo).",
  cache: "snowball cache [status|limpar]\n  Gerencia o cache local do catálogo.",
  contribute: "snowball contribute\n  Mostra como compartilhar o que você aprendeu (só conhecimento, nunca credenciais).",
};

async function main() {
  const rawArgs = process.argv.slice(2);
  const cmd = rawArgs[0] || "help";
  if (SUBCOMMAND_HELP[cmd] && rawArgs.slice(1).some((a) => a === "--help" || a === "-h")) {
    console.log(SUBCOMMAND_HELP[cmd]);
    return;
  }
  const pf = parseArgs(rawArgs.slice(1));

  const autoLocal = !pf.values["fonte-local"] && !pf.values.revisao && existsSync(join(AUTO_KIT, "recursos", "indice.json")) && existsSync(join(AUTO_KIT, "pacotes", "descoberta.txt"))
    ? AUTO_KIT
    : (pf.values["fonte-local"] || "");

  const src = new Source({
    localRoot: autoLocal,
    cacheDir: pf.values.cache || "",
    revision: pf.values.revisao || "",
    offline: Boolean(pf.bools.offline),
  });

  if (cmd === "version" || cmd === "-v" || cmd === "--version") {
    console.log(`kanex-snowball ${VERSION} (node ${process.version} ${platform()}/${arch()})`);
    return;
  }

  if (cmd === "doctor") {
    const tools = ["git", "python", "python3", "py", "node", "ffmpeg", "ffprobe", "blender", "ollama", "claude", "codex", "antigravity", "gemini", "gh", "ssh-keygen"];
    const found = {};
    for (const t of tools) found[t] = hasCmd(t);
    console.log(JSON.stringify({
      cli: "snowball-node",
      versao: VERSION,
      runtime: `Node.js ${process.version}`,
      sistema: platform(),
      arquitetura: arch(),
      cpu_logicas: cpus().length,
      ram_GiB: +(totalmem() / 1024 ** 3).toFixed(1),
      cache_dir: src.cacheDir,
      ferramentas: found,
      aviso: "Detecção de executáveis no PATH não comprova integração nativa de cada assistente.",
    }, null, 2));
    return;
  }

  if (cmd === "search") {
    const query = pf.positional.join(" ");
    const base = tokenize(query);
    let intencoes = [];
    try {
      // Pontos de partida em linguagem do dia a dia; revisões antigas não têm o arquivo.
      intencoes = intencoesDaBusca(pf.positional.join(" "), JSON.parse((await src.readFile("recursos/intencoes.json")).toString("utf8")));
    } catch {}
    if (!base.length && !intencoes.length) throw new Error("Informe ao menos uma palavra significativa para buscar.");
    const syns = expandSynonyms(base);
    for (const it of intencoes) for (const t of it.buscar || []) if (!syns.includes(foldASCII(t))) syns.push(foldASCII(t));
    const rebaixar = intencoes.flatMap((it) => it.rebaixar || []);
    const rev = await src.resolveRevision();
    const list = JSON.parse((await src.readFile("recursos/indice.json")).toString("utf8"));
    for (const extra of ["recursos/catalogo-externo.json", "recursos/acervo.json"]) {
      try {
        // Catálogo de terceiros e acervo: opcionais, revisões antigas não têm os arquivos.
        list.push(...JSON.parse((await src.readFile(extra)).toString("utf8")));
      } catch {}
    }
    const lim = Math.min(50, Math.max(1, Number(pf.values.limite || 10)));
    const hits = list
      .map((it) => {
        let sc = pontuar(base, syns, rebaixar, it.nome, it.categoria, it.uso);
        if (it.referencia) sc *= 0.6;
        return sc > 0 ? { sc: sc + (it.nivel_maturidade || 0) * 0.1, it } : null;
      })
      .filter(Boolean)
      .sort((a, b) => b.sc - a.sc || (a.it.nome < b.it.nome ? -1 : a.it.nome > b.it.nome ? 1 : 0));
    let familias = [];
    try {
      // Famílias de skills com o mesmo propósito; revisões antigas não têm o arquivo.
      familias = JSON.parse((await src.readFile("recursos/familias.json")).toString("utf8")).familias || [];
    } catch {}
    const { ficam, outras } = agruparFamilias(hits, familias, new Map(list.map((it) => [it.nome, it])));
    hits.splice(0, hits.length, ...ficam);
    for (const it of intencoes.slice(0, 2)) console.log(`Ponto de partida: ${it.titulo}\n  Guia: ${URL_REPOSITORIO}${it.guia}`);
    console.log(`Resultados (${rev.slice(0, 12)}): ${hits.length} correspondência(s)`);
    for (const { it } of hits.slice(0, lim)) {
      console.log(`- ${it.nome} [${it.categoria} · N${it.nivel_maturidade || 0}]\n  ${it.uso}\n  Fonte: ${it.fonte}`);
      if (it.instalar) console.log(`  Instalar: ${it.instalar}`);
      if (outras.get(it.nome)?.length) console.log(`  Outras versões: ${outras.get(it.nome).join(", ")}`);
    }
    return;
  }

  if (cmd === "list") {
    const group = pf.positional[0] || "packs";
    if (group === "packs") {
      const files = await src.listPrefix("pacotes/");
      files.filter((f) => f.endsWith(".txt")).forEach((f) => console.log(f.slice(8, -4)));
    } else if (group === "skills" || group === "agents") {
      const list = JSON.parse((await src.readFile("recursos/indice.json")).toString("utf8"));
      const want = group === "skills" ? "skill instalável" : "agente por pacote";
      list.filter((x) => x.categoria === want).forEach((x) => console.log(x.nome));
    } else if (group === "models") {
      const doc = JSON.parse((await src.readFile("models/catalogo.json")).toString("utf8"));
      (doc.modelos || []).forEach((m) => console.log(`${m.id} | ${m.nome} | ${m.tipo_execucao}`));
    } else {
      throw new Error(`Grupo inválido: ${group} (use skills, agents, models ou packs)`);
    }
    return;
  }

  if (cmd === "info") {
    const name = pf.positional[0];
    if (!name) throw new Error("Uso: snowball info <nome>");
    try {
      const { skills, agents } = await resolvePackMembers(src, name);
      console.log(JSON.stringify({ tipo: "pacote", nome: name, skills, agentes: agents }, null, 2));
      return;
    } catch {}
    const list = JSON.parse((await src.readFile("recursos/indice.json")).toString("utf8"));
    const item = list.find((x) => x.nome.toLowerCase() === name.toLowerCase());
    if (!item) throw new Error(`Recurso não encontrado: ${name}`);
    console.log(JSON.stringify(item, null, 2));
    return;
  }

  if (cmd === "init") {
    const dir = pf.values.pasta || pf.positional[0] || "MeuProjeto";
    const pack = pf.values.pack || pf.values.pacote || "descoberta";
    const tipo = pf.values.tipo || "geral";
    const ambiente = pf.values.ambiente || "claude";
    if (!ENV_TARGETS[ambiente]) throw new Error(`Ambiente inválido: ${ambiente}`);
    const existente = Boolean(pf.bools.existente);
    const simular = Boolean(pf.bools.simular);
    const abs = resolve(dir);

    if (src.localRoot) {
      let insideKit = false;
      try { ensureInside(src.localRoot, abs); insideKit = true; } catch {}
      if (insideKit) throw new Error("Escolha uma pasta de projeto fora da pasta do kit Snowball.");
    }
    const exists = existsSync(abs);
    if (exists && !existente) {
      throw new Error(`A pasta '${abs}' já existe; passe --existente para integrar preservando arquivos atuais.`);
    }
    if (exists && lstatSync(abs).isSymbolicLink()) {
      throw new Error(`Destino é um link simbólico não permitido: ${abs}`);
    }

    const { skills, agents } = await resolvePackMembers(src, pack);
    const rev = await src.resolveRevision();
    if (simular) {
      console.log(`Simulação init: destino=${abs} | pacote=${pack} | ambiente=${ambiente} | revisao=${rev}`);
      console.log(`Skills (${skills.length}): ${skills.join(", ")}`);
      console.log(`Especialistas (${agents.length}): ${agents.join(", ")}`);
      return;
    }

    let workDir = abs;
    let tempParent = "";
    if (!exists) {
      mkdirSync(dirname(abs), { recursive: true });
      tempParent = mkdtempSync(join(dirname(abs), ".snowball-init-"));
      workDir = join(tempParent, "projeto");
      mkdirSync(workDir, { recursive: true });
    }

    try {
      const t = ENV_TARGETS[ambiente];
      for (const sub of [".agente-local/instalacoes", t.skillsDir, t.agentsDir]) {
        mkdirSync(join(workDir, ...sub.split("/")), { recursive: true });
      }
      for (const rel of ["AGENTS.md", "LICENSE", ".gitignore", "knowledge/indice.json"]) {
        const dest = join(workDir, ...rel.split("/"));
        if (!existsSync(dest) && (await src.hasFile(rel))) {
          writeFileAtomic(dest, await src.readFile(rel));
        }
      }
      if (ambiente === "gemini" && !existsSync(join(workDir, "GEMINI.md"))) {
        writeFileAtomic(join(workDir, "GEMINI.md"), "# Kanex Snowball no Gemini CLI\n\n@./AGENTS.md\n");
      } else if (ambiente === "claude" && !existsSync(join(workDir, "CLAUDE.md"))) {
        writeFileAtomic(join(workDir, "CLAUDE.md"), "# Kanex Snowball no Claude Code\n\nLeia `AGENTS.md`, `PASSAGEM.md` e use as skills em `.claude/skills/` e especialistas em `.claude/agents/`.\n");
      }
      if (!existsSync(join(workDir, ".projeto-diretor"))) writeFileAtomic(join(workDir, ".projeto-diretor"), "");
      if (!existsSync(join(workDir, "PASSAGEM.md"))) {
        writeFileAtomic(
          join(workDir, "PASSAGEM.md"),
          `# Passagem\n\n- Tipo: ${tipo}\n- Ambiente: ${ambiente}\n- Pacote inicial: ${pack}\n- Revisão inicial: ${rev}\n- Próxima ação: definir objetivo e primeira entrega verificável.\n`
        );
      }
      if (!existsSync(join(workDir, "projeto.json"))) {
        writeFileAtomic(
          join(workDir, "projeto.json"),
          JSON.stringify({ tipo, pacote: pack, ambiente, revisao_biblioteca: rev, projeto_id: randomBytes(16).toString("hex"), cli_runtime: `node ${process.version}` }, null, 2) + "\n"
        );
      }

      const { rec, installedCount } = await materializeResources(src, workDir, ambiente, "pack", pack);
      const ativ = {
        protocolo: 2,
        ecossistema: "Kanex Snowball",
        cli_runtime: `node ${process.version}`,
        revisao: rev,
        ambiente,
        pacote_inicial: pack,
        tipo,
        skills,
        agentes: agents,
        recibo_inicial: rec.id,
        criado_em: new Date().toISOString(),
        diagnostico: { sistema: platform(), arquitetura: arch(), cpu_logicas: cpus().length, ram_GiB: +(totalmem() / 1024 ** 3).toFixed(1) },
      };
      writeFileAtomic(join(workDir, ".agente-local", "ativacao.json"), JSON.stringify(ativ, null, 2) + "\n");

      if (!exists) {
        renameSync(workDir, abs);
        rmSync(tempParent, { recursive: true, force: true });
        tempParent = "";
      }
      console.log(`Projeto Kanex Snowball pronto em: ${abs} (${installedCount} recursos materializados | Recibo: ${rec.id})`);
      if (!pf.values.ambiente) console.log("Preparado para Claude Code, o padrão. Usa Codex, Gemini CLI, Antigravity ou outra IA? Crie de novo com --ambiente codex, gemini, antigravity ou portatil.");
    } catch (err) {
      if (tempParent) try { rmSync(tempParent, { recursive: true, force: true }); } catch {}
      throw err;
    }
    return;
  }

  if (cmd === "install") {
    const [kind, name] = pf.positional;
    if (!kind || !name) throw new Error("Uso: snowball install <skill|agent|pack> <nome> [--projeto <pasta>] [--simular]");
    const proj = resolve(pf.values.projeto || ".");
    const ambiente = readProjectEnv(proj);
    const { rec, installedCount } = await materializeResources(src, proj, ambiente, kind, name, { simular: Boolean(pf.bools.simular) });
    if (!pf.bools.simular && installedCount > 0) console.log(`Recibo: ${rec.id}`);
    return;
  }

  if (cmd === "remove") {
    const [kind, name] = pf.positional;
    if (!kind || !name || !RE_NOME.test(name)) throw new Error("Uso: snowball remove <skill|agent> <nome> [--projeto <pasta>] [--forcar] [--simular]");
    const proj = resolve(pf.values.projeto || ".");
    const ambiente = readProjectEnv(proj);
    const t = ENV_TARGETS[ambiente];
    const rel = kind === "skill" ? `${t.skillsDir}/${name}` : kind === "agent" ? `${t.agentsDir}/${name}${t.agentExt}` : "";
    if (!rel) throw new Error("Tipo inválido para remove (use skill ou agent).");
    const target = join(proj, ...rel.split("/"));
    rejectSymlinkChain(proj, target);
    if (!existsSync(target)) throw new Error(`Recurso não instalado: ${rel}`);
    const receipts = loadAllReceipts(proj);
    let expected = null;
    for (const r of receipts) if (r.arquivos && r.arquivos[rel]) expected = r.arquivos[rel];
    if (expected && !pf.bools.forcar) {
      const cur = hashTargetTree(proj, rel);
      if (!equalHashMaps(cur, expected)) {
        console.log(`Preservado por ter alterações locais: ${rel} (use --forcar para remover mesmo assim)`);
        process.exit(2);
      }
    }
    if (pf.bools.simular) {
      console.log(`Removeria: ${rel}`);
      return;
    }
    rmSync(target, { recursive: true, force: true });
    for (const r of receipts) {
      if (r.arquivos && r.arquivos[rel]) {
        delete r.arquivos[rel];
        writeFileAtomic(join(proj, ".agente-local", "instalacoes", `${r.id}.json`), JSON.stringify(r, null, 2) + "\n");
      }
    }
    console.log(`Removido: ${rel}`);
    return;
  }

  if (cmd === "revert") {
    const recID = pf.positional[0] || "";
    if (!RE_HEX32.test(recID)) throw new Error("Identificador de recibo inválido (esperado 32 dígitos hex).");
    const proj = resolve(pf.values.projeto || ".");
    readProjectEnv(proj);
    const recPath = join(proj, ".agente-local", "instalacoes", `${recID}.json`);
    rejectSymlinkChain(proj, recPath);
    if (!existsSync(recPath)) throw new Error(`Recibo não encontrado: ${recID}`);
    const rec = JSON.parse(readFileSync(recPath, "utf8"));
    const simular = Boolean(pf.bools.simular);
    for (const rel of Object.keys(rec.arquivos || {}).sort()) {
      if (!isAllowedAdapterDir(rel)) throw new Error(`Recibo contém caminho fora dos diretórios permitidos: ${rel}`);
      const target = join(proj, ...rel.split("/"));
      rejectSymlinkChain(proj, target);
      if (existsSync(target)) {
        const cur = hashTargetTree(proj, rel);
        if (!equalHashMaps(cur, rec.arquivos[rel])) {
          console.log(`Preservado por ter alterações locais: ${rel}`);
          continue;
        }
        if (simular) {
          console.log(`Removeria: ${rel}`);
          continue;
        }
        rmSync(target, { recursive: true, force: true });
        console.log(`Removido: ${rel}`);
      }
      if (!simular) {
        delete rec.arquivos[rel];
        writeFileAtomic(recPath, JSON.stringify(rec, null, 2) + "\n");
      }
    }
    return;
  }

  if (cmd === "update") {
    if (!src.offline && !src.localRoot && !src.revision) {
      rmSync(join(src.cacheDir, "head.json"), { force: true });
    }
    const rev = await src.resolveRevision();
    const proj = resolve(pf.values.projeto || ".");
    let ambiente;
    try { ambiente = readProjectEnv(proj); } catch {
      await src.readFile("recursos/indice.json");
      console.log(`Índice em cache atualizado para revisão ${rev.slice(0, 12)}`);
      return;
    }
    const aplicar = Boolean(pf.bools.aplicar);
    const t = ENV_TARGETS[ambiente];
    const latest = {};
    for (const r of loadAllReceipts(proj)) {
      for (const [rel, hashes] of Object.entries(r.arquivos || {})) latest[rel] = hashes;
    }
    let atualizados = 0;
    const report = [];
    for (const rel of Object.keys(latest).sort()) {
      const expected = latest[rel];
      let cur;
      try { cur = hashTargetTree(proj, rel); } catch {
        report.push({ recurso: rel, status: "ausente" });
        continue;
      }
      if (!equalHashMaps(cur, expected)) {
        report.push({ recurso: rel, status: "modificado_localmente_preservado" });
        continue;
      }
      let kind = "";
      let name = "";
      if (rel.startsWith(`${t.skillsDir}/`)) {
        kind = "skill";
        name = rel.slice(t.skillsDir.length + 1);
      } else if (rel.startsWith(`${t.agentsDir}/`)) {
        kind = "agent";
        name = rel.slice(t.agentsDir.length + 1).replace(new RegExp(`${t.agentExt.replace(".", "\\.")}$`), "");
      } else continue;

      const remoteHashes = {};
      try {
        if (kind === "skill") {
          for (const [f, b] of Object.entries(await collectSkillFiles(src, name))) remoteHashes[f] = sha256(b);
        } else {
          const { body } = await collectAgentFile(src, name, ambiente);
          remoteHashes["."] = sha256(body);
        }
      } catch {
        report.push({ recurso: rel, status: "indisponivel_na_origem" });
        continue;
      }
      if (equalHashMaps(cur, remoteHashes)) {
        report.push({ recurso: rel, status: "atualizado" });
        continue;
      }
      if (aplicar) {
        const { installedCount } = await materializeResources(src, proj, ambiente, kind, name, { forceOverwrite: true });
        atualizados += installedCount;
        report.push({ recurso: rel, status: "atualizado_agora" });
      } else {
        report.push({ recurso: rel, status: "atualizacao_disponivel" });
      }
    }
    console.log(JSON.stringify({ revisao_alvo: rev, aplicado: aplicar, atualizados, recursos: report }, null, 2));
    return;
  }

  if (cmd === "verify") {
    const abs = resolve(pf.values.projeto || pf.positional[0] || ".");
    let ambiente = "";
    let envErr = "";
    try { ambiente = readProjectEnv(abs); } catch (e) { envErr = e.message; }
    const okFile = (p) => {
      const full = join(abs, ...p.split("/"));
      return existsSync(full) && !lstatSync(full).isSymbolicLink() && lstatSync(full).isFile();
    };
    const checks = {
      marcador_projeto: okFile(".projeto-diretor"),
      projeto_json: okFile("projeto.json"),
      ativacao_json: okFile(".agente-local/ativacao.json"),
      passagem_md: okFile("PASSAGEM.md"),
    };
    const modificados = [];
    const ausentes = [];
    const invalidos = [];
    let totalArq = 0;
    if (!envErr) {
      try {
        const latest = {};
        for (const r of loadAllReceipts(abs)) {
          for (const [rel, hashes] of Object.entries(r.arquivos || {})) latest[rel] = hashes;
        }
        for (const [rel, expected] of Object.entries(latest)) {
          if (!isAllowedAdapterDir(rel)) { invalidos.push(rel); continue; }
          try {
            const cur = hashTargetTree(abs, rel);
            totalArq += Object.keys(expected).length;
            if (!equalHashMaps(cur, expected)) modificados.push(rel);
          } catch (e) {
            if (e.code === "ENOENT") ausentes.push(rel);
            else invalidos.push(`${rel}: ${e.message}`);
          }
        }
      } catch (e) { invalidos.push(e.message); }
    }
    const integro = !envErr && Object.values(checks).every(Boolean) && !modificados.length && !ausentes.length && !invalidos.length;
    console.log(JSON.stringify({ projeto: abs, ambiente, integro, verificacoes: checks, total_arquivos_verificados: totalArq, modificados, ausentes, invalidos }, null, 2));
    if (!integro) process.exit(2);
    return;
  }

  if (cmd === "status" || cmd === "resume") {
    const abs = resolve(pf.values.projeto || pf.positional[0] || ".");
    try { readProjectEnv(abs); } catch {
      console.log("Nenhum projeto Kanex Snowball nesta pasta. Use 'snowball init' ou o modo chat sem pasta.");
      return;
    }
    const ativ = join(abs, ".agente-local", "ativacao.json");
    if (existsSync(ativ)) console.log(readFileSync(ativ, "utf8"));
    if (cmd === "resume" && existsSync(join(abs, "PASSAGEM.md"))) console.log(readFileSync(join(abs, "PASSAGEM.md"), "utf8"));
    return;
  }

  if (cmd === "cache") {
    const act = pf.positional[0] || "status";
    if (act === "clear") {
      rmSync(src.cacheDir, { recursive: true, force: true });
      console.log(`Cache limpo: ${src.cacheDir}`);
    } else if (act === "status") {
      let arquivos = 0;
      let bytes = 0;
      const walk = (d) => {
        if (!existsSync(d)) return;
        for (const e of readdirSync(d, { withFileTypes: true })) {
          const p = join(d, e.name);
          if (e.isDirectory()) walk(p);
          else if (e.isFile()) { arquivos++; bytes += statSync(p).size; }
        }
      };
      walk(src.cacheDir);
      console.log(JSON.stringify({ cache_dir: src.cacheDir, arquivos, bytes }, null, 2));
    } else {
      throw new Error(`Ação de cache inválida: ${act} (use status ou clear)`);
    }
    return;
  }

  if (cmd === "contribute") {
    console.log("Contribuição voluntária (sem exigir Git): https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml");
    return;
  }

  console.log(`Kanex Snowball CLI v${VERSION}\nComandos principais:\n  init <Nome>               cria a pasta do projeto (--ambiente para Codex, Gemini, Antigravity ou portatil)\n  search 'o que precisa'    procura no catálogo; aceita frases do dia a dia\n  install skill <nome>      instala uma skill no projeto atual\n  resume                    mostra onde o projeto parou\n  doctor                    confere a instalação\nTodos: init, install, remove, revert, update, verify, search, info, list, status, resume, doctor, cache, contribute, version.\nAjuda de um comando: snowball <comando> --help`);
}

main().catch((err) => {
  console.error(`Erro: ${err.message}`);
  process.exit(1);
});
