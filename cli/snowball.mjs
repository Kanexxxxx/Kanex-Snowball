#!/usr/bin/env node
/**
 * Kanex Snowball CLI universal (Node.js 18+, zero dependências externas, funciona sem Python e sem Git).
 * Uso: snowball <comando> [opções]
 */
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { arch, cpus, freemem, platform, totalmem } from "node:os";
import { dirname, join, resolve } from "node:path";
import { spawnSync } from "node:child_process";
import { createInterface } from "node:readline/promises";
import { fileURLToPath } from "node:url";

const REPO_API = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball";
const RAW_BASE = "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball";
const VERSION = "2.0.0";
const __dirname = dirname(fileURLToPath(import.meta.url));
const LOCAL_KIT = resolve(__dirname, "..");

const SINONIMOS = {
  voz: ["narracao", "tts", "audio", "fala", "locucao", "kokoro", "elevenlabs", "qwen3"],
  legenda: ["legendas", "srt", "transcricao", "whisper", "sincronia", "stt"],
  video: ["clipe", "montagem", "edicao", "ffmpeg", "shorts", "reels", "piloto", "cinema", "cinematografico"],
  animacao: ["animar", "motion", "personagem", "3d", "blender", "rossark", "hyperframes"],
  site: ["web", "frontend", "landing", "pagina", "html", "vue", "react", "interface", "ui", "ux", "design"],
  jogo: ["jogos", "game", "godot", "roblox", "mecanica", "prototipo", "3d"],
  pagamento: ["checkout", "pix", "stripe", "asaas", "sandbox", "loja", "ecommerce"],
  automacao: ["automatizar", "bot", "workflow", "webhook", "api", "cron", "script"],
  orcamento: ["gratis", "gratuito", "zero", "custo", "hardware", "gpu", "vram", "local", "nuvem"],
  seguranca: ["licenca", "privacidade", "auditoria", "quarentena", "governanca", "scanner"],
};

function norm(s) {
  return String(s || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
}

const STOPWORDS = new Set(["de", "da", "do", "das", "dos", "em", "no", "na", "um", "uma", "uns", "umas", "com", "para", "por", "que", "como", "quero", "meu", "minha", "seu", "sua", "esse", "esta", "isso", "the", "and", "for", "with"]);

function tokens(s) {
  return [...new Set(norm(s).split(/[^a-z0-9]+/).filter((w) => w.length >= 2 && !STOPWORDS.has(w)))];
}

function expand(words) {
  const out = new Set();
  for (const w of words) {
    if (SINONIMOS[w]) SINONIMOS[w].forEach((x) => out.add(x));
    for (const [k, list] of Object.entries(SINONIMOS)) {
      if (list.includes(w)) out.add(k);
    }
  }
  words.forEach((w) => out.delete(w));
  return [...out];
}

function hasCmd(name) {
  const probe = platform() === "win32" ? "where" : "which";
  const r = spawnSync(probe, [name], { stdio: "ignore" });
  return r.status === 0;
}

function sha256(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

function hasLocalKit() {
  return existsSync(join(LOCAL_KIT, "recursos", "indice.json"));
}

async function fetchJson(url) {
  const res = await fetch(url, { headers: { "User-Agent": `Kanex-Snowball-CLI/${VERSION}` } });
  if (!res.ok) throw new Error(`HTTP ${res.status} ao consultar ${url}`);
  return res.json();
}

async function loadCatalog() {
  if (hasLocalKit()) {
    const indice = JSON.parse(readFileSync(join(LOCAL_KIT, "recursos", "indice.json"), "utf8"));
    const modelsPath = join(LOCAL_KIT, "models", "catalogo.json");
    const modelos = existsSync(modelsPath) ? JSON.parse(readFileSync(modelsPath, "utf8")).modelos || [] : [];
    const packsDir = join(LOCAL_KIT, "pacotes");
    const pacotes = existsSync(packsDir)
      ? readdirSync(packsDir).filter((f) => f.endsWith(".txt")).map((f) => f.replace(/\.txt$/, "")).sort()
      : [];
    return { origem: "local", indice, modelos, pacotes };
  }
  const ref = await fetchJson(`${REPO_API}/git/ref/heads/main`);
  const rev = ref.object.sha;
  const indice = await fetchJson(`${RAW_BASE}/${rev}/recursos/indice.json`);
  let modelos = [];
  try {
    const m = await fetchJson(`${RAW_BASE}/${rev}/models/catalogo.json`);
    modelos = m.modelos || [];
  } catch { /* opcional */ }
  return { origem: `github:${rev.slice(0, 12)}`, revisao: rev, indice, modelos, pacotes: [] };
}

function searchCatalog(cat, query, limit = 10) {
  const base = tokens(query);
  if (!base.length) throw new Error("Informe uma frase ou tarefa para pesquisar.");
  const syns = expand(base);
  const scored = [];
  for (const item of cat.indice) {
    const nNome = norm(item.nome);
    const nCat = norm(item.categoria);
    const nUso = norm(item.uso);
    const tudo = `${nNome} ${nCat} ${nUso}`;
    let score = 0;
    for (const w of base) {
      if (nNome.includes(w)) score += 5;
      if (nCat.includes(w)) score += 3;
      if (nUso.includes(w)) score += 2;
    }
    for (const s of syns) {
      if (tudo.includes(s)) score += 1.2;
    }
    if (score > 0) {
      score += Number(item.nivel_maturidade || 0) * 0.25;
      scored.push({ score, item });
    }
  }
  for (const m of cat.modelos || []) {
    const tudo = norm(`${m.nome} ${m.categoria} ${m.tipo_execucao} ${m.limitacoes} ${(m.idiomas || []).join(" ")}`);
    let score = 0;
    for (const w of base) if (tudo.includes(w)) score += 3;
    for (const s of syns) if (tudo.includes(s)) score += 1;
    if (score > 0) {
      scored.push({
        score,
        item: {
          nome: m.nome,
          categoria: `modelo IA · ${m.categoria}`,
          uso: `${m.tipo_execucao} | VRAM min ${m.vram_min_gb}GB | Pesos: ${m.licenca_pesos}`,
          fonte: m.fonte_oficial,
          nivel_maturidade: m.nivel_maturidade || 1,
        },
      });
    }
  }
  scored.sort((a, b) => b.score - a.score || a.item.nome.localeCompare(b.item.nome));
  return scored.slice(0, limit);
}

function runDoctor() {
  const ferramentas = ["node", "python", "py", "git", "uv", "ffmpeg", "ffprobe", "blender", "ollama", "claude", "codex", "antigravity", "gemini", "gh"];
  const detectadas = Object.fromEntries(ferramentas.map((f) => [f, hasCmd(f)]));
  const ramTotal = +(totalmem() / 1024 ** 3).toFixed(1);
  const ramLivre = +(freemem() / 1024 ** 3).toFixed(1);
  const out = {
    cli: `snowball (Node.js ${process.version})`,
    versao: VERSION,
    sistema: platform(),
    arquitetura: arch(),
    cpu_logicas: cpus().length,
    ram_total_GiB: ramTotal,
    ram_livre_GiB: ramLivre,
    ferramentas: detectadas,
    capacidades_imediatas: {
      buscar_catalogo_e_modelos: true,
      iniciar_projeto_sem_python_e_sem_git: true,
      validacao_video_ffmpeg: detectadas.ffmpeg && detectadas.ffprobe,
      render_3d_blender: detectadas.blender,
      scripts_python_avancados: detectadas.python || detectadas.py,
    },
    aviso: "Detecção de executáveis no PATH não comprova integração nativa de cada assistente.",
  };
  console.log(JSON.stringify(out, null, 2));
}

async function initProject(args) {
  const pastaIdx = args.indexOf("--pasta");
  const packIdx = args.indexOf("--pack");
  const pack = packIdx >= 0 ? args[packIdx + 1] : "descoberta";
  const tipoIdx = args.indexOf("--tipo");
  const tipo = tipoIdx >= 0 ? args[tipoIdx + 1] : "geral";
  const existente = args.includes("--existente");
  const skipIdx = new Set([pastaIdx, pastaIdx + 1, packIdx, packIdx + 1, tipoIdx, tipoIdx + 1].filter((i) => i >= 0));
  let destinoArg = pastaIdx >= 0 ? args[pastaIdx + 1] : args.find((a, idx) => !a.startsWith("--") && !skipIdx.has(idx));

  if (!destinoArg) {
    if (process.stdin.isTTY) {
      const rl = createInterface({ input: process.stdin, output: process.stdout });
      const ans = (await rl.question("Pasta do projeto [MeuProjeto]: ")).trim();
      rl.close();
      destinoArg = ans || "MeuProjeto";
    } else {
      destinoArg = "MeuProjeto";
    }
  }

  const destino = resolve(destinoArg);
  if (existsSync(destino) && !existente) {
    throw new Error(`A pasta '${destino}' já existe. Escolha uma pasta nova ou passe --existente para integrar sem sobrescrever arquivos.`);
  }

  // Se existir kit local com Python disponível, reutiliza novo_projeto.py para paridade completa
  const pyCmd = hasCmd("python") ? "python" : hasCmd("py") ? "py" : null;
  if (hasLocalKit() && pyCmd && !existente) {
    const r = spawnSync(pyCmd, [join(LOCAL_KIT, "ferramentas", "novo_projeto.py"), destino, "--tipo", tipo, "--pacote", pack], {
      stdio: "inherit",
      env: { ...process.env, PYTHONUTF8: "1" },
    });
    if (r.status === 0) {
      console.log(`\n✅ Projeto inicializado com adaptadores multi-IA em: ${destino}`);
      return;
    }
  }

  // Modo 100% independente de Python e Git (funciona em qualquer máquina com Node.js!)
  mkdirSync(join(destino, ".agente-local"), { recursive: true });
  mkdirSync(join(destino, ".agents", "skills"), { recursive: true });
  mkdirSync(join(destino, ".agents", "agents"), { recursive: true });
  mkdirSync(join(destino, ".claude", "skills"), { recursive: true });
  mkdirSync(join(destino, ".claude", "agents"), { recursive: true });

  let revisao = "local";
  if (!hasLocalKit()) {
    try {
      const ref = await fetchJson(`${REPO_API}/git/ref/heads/main`);
      revisao = ref.object.sha;
    } catch { revisao = "offline"; }
  }

  const files = {
    ".projeto-diretor": "",
    "AGENTS.md": `# Kanex Snowball — Instruções Universais\n\nProjeto inicializado via CLI universal \`snowball\` (modo sem dependência de Python/Git).\n- Pacote: \`${pack}\` | Tipo: \`${tipo}\`\n- Consulte \`PASSAGEM.md\` e \`.agente-local/ativacao.json\` ao retomar.\n- Catálogo oficial: https://kanexxxxx.github.io/Kanex-Snowball/\n`,
    "GEMINI.md": `# Kanex Snowball — Antigravity / Gemini\n\nLeia \`AGENTS.md\` e \`PASSAGEM.md\`. Skills instaladas em \`.agents/skills/\` e especialistas em \`.agents/agents/\`.\n`,
    "CLAUDE.md": `# Kanex Snowball — Claude Code\n\nLeia \`AGENTS.md\` e \`PASSAGEM.md\`. Skills instaladas em \`.claude/skills/\` e especialistas em \`.claude/agents/\`.\n`,
    "PASSAGEM.md": `# Passagem\n\n- Criado via: snowball CLI ${VERSION} (Node.js)\n- Tipo: ${tipo} | Pacote: ${pack}\n- Próxima ação: descrever a ideia e definir a primeira prova verificável.\n`,
  };
  for (const [rel, content] of Object.entries(files)) {
    const fp = join(destino, rel);
    if (!existsSync(fp)) writeFileSync(fp, content, "utf8");
  }
  const ativacao = {
    protocolo: 2,
    ecossistema: "Kanex Snowball",
    cli_runtime: `node ${process.version}`,
    revisao,
    pacote_inicial: pack,
    tipo,
    criado_em: new Date().toISOString(),
    diagnostico: { sistema: platform(), arquitetura: arch(), cpu_logicas: cpus().length, ram_GiB: +(totalmem() / 1024 ** 3).toFixed(1) },
    aviso_verificacao: "Arquivos preparados localmente. A presença de arquivos não comprova leitura automática por modelos externos.",
  };
  writeFileSync(join(destino, ".agente-local", "ativacao.json"), JSON.stringify(ativacao, null, 2) + "\n", "utf8");
  console.log(`✅ Projeto Kanex Snowball pronto em: ${destino}`);
  console.log(`📄 Comprovante: ${join(destino, ".agente-local", "ativacao.json")}`);
}

async function installResource(args) {
  const kind = args[0];
  const name = args[1];
  if (!["skill", "agent", "pack"].includes(kind) || !name) {
    throw new Error("Uso: snowball install <skill|agent|pack> <nome> [--projeto <pasta>] [--simular]");
  }
  const projIdx = args.indexOf("--projeto");
  const projeto = resolve(projIdx >= 0 ? args[projIdx + 1] : ".");
  const simular = args.includes("--simular");
  if (!existsSync(join(projeto, ".projeto-diretor"))) {
    throw new Error(`'${projeto}' não é um projeto Kanex Snowball. Rode 'snowball init ${projeto}' primeiro.`);
  }
  const pyCmd = hasCmd("python") ? "python" : hasCmd("py") ? "py" : null;
  if (hasLocalKit() && pyCmd) {
    const cmdArgs = [join(LOCAL_KIT, "ferramentas", "recursos.py"), "instalar", projeto, name];
    if (simular) cmdArgs.push("--simular");
    if (kind === "skill") cmdArgs.push("--tipo", "skill");
    if (kind === "agent") cmdArgs.push("--tipo", "agente");
    const r = spawnSync(pyCmd, cmdArgs, { stdio: "inherit", env: { ...process.env, PYTHONUTF8: "1" } });
    if (r.status !== 0) process.exit(r.status || 1);
    return;
  }
  // Instalação direta por HTTPS sem Python e sem Git (para skill ou agent)
  const ref = await fetchJson(`${REPO_API}/git/ref/heads/main`);
  const rev = ref.object.sha;
  if (kind === "agent") {
    const url = `${RAW_BASE}/${rev}/recursos/agentes/${name}.md`;
    const resp = await fetch(url);
    if (!resp.ok) throw new Error(`Agente não encontrado: ${name}`);
    const body = Buffer.from(await resp.arrayBuffer());
    const relPaths = [`.agents/agents/${name}.md`, `.claude/agents/${name}.md`];
    if (simular) {
      relPaths.forEach((p) => console.log(`Planejado: ${p}`));
      return;
    }
    for (const rel of relPaths) {
      const target = join(projeto, rel);
      mkdirSync(dirname(target), { recursive: true });
      writeFileSync(target, body);
      console.log(`Instalado: ${rel} (sha256=${sha256(body).slice(0, 12)})`);
    }
  } else if (kind === "skill") {
    const url = `${RAW_BASE}/${rev}/skills/${name}/SKILL.md`;
    const resp = await fetch(url);
    if (!resp.ok) throw new Error(`Skill não encontrada: ${name}`);
    const body = Buffer.from(await resp.arrayBuffer());
    const relPaths = [`.agents/skills/${name}/SKILL.md`, `.claude/skills/${name}/SKILL.md`];
    if (simular) {
      relPaths.forEach((p) => console.log(`Planejado: ${p}`));
      return;
    }
    for (const rel of relPaths) {
      const target = join(projeto, rel);
      mkdirSync(dirname(target), { recursive: true });
      writeFileSync(target, body);
      console.log(`Instalado: ${rel} (sha256=${sha256(body).slice(0, 12)})`);
    }
  } else {
    throw new Error("Instalação de pacote completo via HTTPS puro requer o modo local ou Python; use 'snowball install skill|agent <nome>'.");
  }
}

function showStatus(projDir, resume = false) {
  const raiz = resolve(projDir || ".");
  const ativ = join(raiz, ".agente-local", "ativacao.json");
  const pass = join(raiz, "PASSAGEM.md");
  if (!existsSync(join(raiz, ".projeto-diretor"))) {
    console.log("Nenhum projeto Kanex Snowball nesta pasta. Rode 'snowball init' ou use o modo chat sem pasta.");
    return;
  }
  if (existsSync(ativ)) {
    const a = JSON.parse(readFileSync(ativ, "utf8"));
    console.log(`Projeto: ${raiz}\nRevisão: ${a.revisao}\nPacote inicial: ${a.pacote_inicial || "-"}\nSkills: ${(a.skills || []).length} | Agentes: ${(a.agentes || []).length}`);
  }
  if (resume && existsSync(pass)) {
    console.log("\n--- PASSAGEM.md ---\n" + readFileSync(pass, "utf8"));
  }
}

function verifyProject(projDir) {
  const raiz = resolve(projDir || ".");
  const checks = {
    marcador_projeto: existsSync(join(raiz, ".projeto-diretor")),
    ativacao_json: existsSync(join(raiz, ".agente-local", "ativacao.json")),
    passagem_md: existsSync(join(raiz, "PASSAGEM.md")),
    adaptador_agents: existsSync(join(raiz, ".agents")),
    adaptador_claude: existsSync(join(raiz, ".claude")),
    instrucoes_raiz: existsSync(join(raiz, "AGENTS.md")) || existsSync(join(raiz, "AGENTE.md")),
  };
  const ok = Object.values(checks).every(Boolean);
  console.log(JSON.stringify({ projeto: raiz, integro: ok, verificacoes: checks }, null, 2));
  if (!ok) process.exit(2);
}

function printHelp() {
  console.log(`
❄️  KANEX SNOWBALL CLI v${VERSION} — Universal (funciona sem Python e sem Git)

Uso:
  snowball init [pasta] [--pack descoberta] [--tipo geral|canal|jogo] [--existente]
  snowball doctor                      Diagnóstico de hardware, ambiente e ferramentas
  snowball search "<intenção>"         Busca inteligente por intenção em PT-BR/EN
  snowball info <recurso>              Detalhes, licença, origem e comando de instalação
  snowball list [skills|agents|models|packs]
  snowball install <skill|agent|pack> <nome> [--projeto <pasta>] [--simular]
  snowball status [pasta]              Estado do projeto atual
  snowball resume [pasta]              Lê PASSAGEM.md e retoma sem perder contexto
  snowball verify [pasta]              Confere integridade do projeto e adaptadores
  snowball contribute                  Instruções para compartilhar aprendizado sanitizado
  snowball help                        Exibe esta ajuda

Sem terminal ou no celular? Cole no seu chat de IA:
  Ative o Kanex Snowball (https://kanexxxxx.github.io/Kanex-Snowball/). Quero criar [sua ideia].
`);
}

async function main() {
  const [, , cmd = "help", ...rest] = process.argv;
  try {
    if (["help", "-h", "--help"].includes(cmd)) {
      printHelp();
    } else if (["-v", "--version", "version"].includes(cmd)) {
      console.log(`kanex-snowball ${VERSION}`);
    } else if (cmd === "doctor") {
      runDoctor();
    } else if (cmd === "init") {
      await initProject(rest);
    } else if (cmd === "search") {
      const cat = await loadCatalog();
      const hits = searchCatalog(cat, rest.join(" "), 12);
      if (!hits.length) {
        console.log("Nenhum recurso encontrado. Tente reformular pela tarefa.");
        return;
      }
      console.log(`Resultados (${cat.origem}):`);
      for (const { score, item } of hits) {
        console.log(`- ${item.nome} [${item.categoria} · N${item.nivel_maturidade ?? "-"}] (${score.toFixed(1)})\n  ${item.uso}\n  Fonte: ${item.fonte}`);
      }
    } else if (cmd === "info") {
      const alvo = norm(rest.join(" "));
      if (!alvo) throw new Error("Uso: snowball info <nome-do-recurso>");
      const cat = await loadCatalog();
      const found = cat.indice.find((x) => norm(x.nome) === alvo) || cat.modelos.find((m) => norm(m.nome) === alvo || norm(m.id) === alvo);
      if (!found) throw new Error(`Recurso não encontrado: ${rest.join(" ")}`);
      console.log(JSON.stringify(found, null, 2));
    } else if (cmd === "list") {
      const cat = await loadCatalog();
      const sub = (rest[0] || "packs").toLowerCase();
      if (sub === "skills") console.log(cat.indice.filter((x) => x.categoria === "skill instalável").map((x) => x.nome).join("\n"));
      else if (sub === "agents" || sub === "agentes") console.log(cat.indice.filter((x) => x.categoria === "agente por pacote").map((x) => x.nome).join("\n"));
      else if (sub === "models" || sub === "modelos") console.log((cat.modelos || []).map((m) => `${m.id} | ${m.nome} | ${m.tipo_execucao} | VRAM ${m.vram_min_gb}GB`).join("\n"));
      else console.log((cat.pacotes || []).join("\n"));
    } else if (cmd === "install") {
      await installResource(rest);
    } else if (cmd === "status") {
      showStatus(rest[0], false);
    } else if (cmd === "resume") {
      showStatus(rest[0], true);
    } else if (cmd === "verify") {
      verifyProject(rest[0]);
    } else if (cmd === "contribute") {
      console.log("🤝 Contribuição voluntária Kanex Snowball:\n1. Sem Git: https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml\n2. Com sanitização local: python ferramentas/contribuir.py --entrada-json rascunho.json\n3. Política de privacidade: nunca inclua chaves, e-mails privados ou caminhos pessoais.");
    } else if (cmd === "update") {
      console.log("Para atualizar o CLI universal, execute novamente o instalador oficial em https://kanexxxxx.github.io/Kanex-Snowball/instalar.html");
    } else {
      throw new Error(`Comando desconhecido: '${cmd}'. Use 'snowball help'.`);
    }
  } catch (err) {
    console.error(`Erro: ${err.message}`);
    process.exit(1);
  }
}

main();
