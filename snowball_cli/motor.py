"""Motor unificado Python da CLI `snowball` com 100% de paridade com cli/go/ e cli/snowball.mjs."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import tarfile
import tempfile
import time
import unicodedata
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import quote

VERSION = "2.2.0"
MAX_FILE_BYTES = 2_500_000
MAX_TREE_BYTES = 6_000_000
CACHE_TTL_SECS = 24 * 3600

RE_SHA40 = re.compile(r"^[0-9a-f]{40}$")
RE_HEX32 = re.compile(r"^[0-9a-f]{32}$")
RE_NOME = re.compile(r"^[a-z0-9][a-z0-9-]{0,79}$")

ENV_TARGETS = {
    "claude": (".claude/skills", ".claude/agents", "CLAUDE.md", ".md"),
    "codex": (".agents/skills", ".codex/agents", "AGENTS.md", ".toml"),
    "antigravity": (".agents/skills", ".agents/agents", "AGENTS.md", ".md"),
    "gemini": (".agents/skills", ".gemini/agents", "GEMINI.md", ".md"),
    "portatil": ("capacidades/skills", "capacidades/agentes", "AGENTS.md", ".md"),
}

STOPWORDS = {
    "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas", "um", "uma", "com", "para", "pra", "por", "que",
    "como", "quero", "preciso", "meu", "minha", "o", "a", "os", "as", "e", "ou", "se", "eu", "ela", "ele",
    "sem", "so", "nao", "tenho", "ter", "posso", "depois", "antes", "ja", "mais", "muito", "isso", "esse", "essa",
    "quando", "onde", "qual", "ao", "aos", "the", "and", "for", "to", "of", "my",
}

URL_REPOSITORIO = "https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/"

SINONIMOS = {
    "voz": ["narracao", "tts", "audio", "fala", "locucao", "kokoro", "elevenlabs"],
    "legenda": ["legendas", "srt", "transcricao", "whisper", "sincronia"],
    "video": ["clipe", "montagem", "edicao", "ffmpeg", "shorts", "piloto"],
    "animacao": ["animar", "motion", "personagem", "3d", "blender", "rossark", "hyperframes"],
    "site": ["web", "frontend", "landing", "pagina", "html", "interface", "ui", "ux", "design"],
    "jogo": ["jogos", "game", "godot", "roblox", "mecanica", "prototipo", "3d"],
    "pagamento": ["checkout", "pix", "stripe", "asaas", "sandbox", "cobranca"],
    "seguranca": ["licenca", "privacidade", "auditoria", "quarentena", "governanca"],
}


def default_cache_dir() -> Path:
    if os.environ.get("SNOWBALL_CACHE"):
        return Path(os.environ["SNOWBALL_CACHE"]).resolve()
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "KanexSnowball" / "cache"
    return Path.home() / ".cache" / "kanex-snowball"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def fold_ascii(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()


def tokenize(text: str) -> list[str]:
    words = [w for w in re.split(r"[^a-z0-9]+", fold_ascii(text)) if len(w) >= 2 and w not in STOPWORDS]
    return list(dict.fromkeys(words))


def expand_synonyms(words: list[str]) -> list[str]:
    base = set(words)
    extra: set[str] = set()
    for w in words:
        for s in SINONIMOS.get(w, []):
            if s not in base:
                extra.add(s)
        for k, arr in SINONIMOS.items():
            if w in arr and k not in base:
                extra.add(k)
    return sorted(extra)


def texto_de_busca(text: str) -> str:
    """Busca normalizada com espaços nas pontas, para casar termos no começo de palavra."""
    return " " + " ".join(re.split(r"[^a-z0-9]+", fold_ascii(text))).strip() + " "


def intencoes_da_busca(query: str, dados: dict) -> list[dict]:
    """Intenções de recursos/intencoes.json que valem para a busca: cada grupo precisa de um termo presente."""
    q = texto_de_busca(query)
    achadas = []
    for it in dados.get("intencoes", []):
        if all(any(" " + fold_ascii(t) in q for t in grupo) for grupo in it.get("quando", [])):
            achadas.append(it)
    return achadas


def pontuar(base: list[str], extras: list[str], rebaixar: list[str], nome: str, categoria: str, uso: str) -> float:
    """Mesma regra nas três CLIs: nome vale mais que categoria, que vale mais que descrição.

    Itens que cobrem mais palavras da busca sobem; termos de 'rebaixar' derrubam o item.
    """
    n_nome, n_cat, n_uso = fold_ascii(nome), fold_ascii(categoria), fold_ascii(uso)
    tudo = f"{n_nome} {n_cat} {n_uso}"
    sc = 0.0
    cobertas = 0
    for w in base:
        achou = False
        if w in n_nome:
            sc += 5
            achou = True
        if w in n_cat:
            sc += 3
            achou = True
        if w in n_uso:
            sc += 2
            achou = True
        cobertas += achou
    for s in extras:
        if s in tudo:
            sc += 1.2
    if base:
        sc *= 0.5 + cobertas / len(base)
    if any(fold_ascii(r) in tudo for r in rebaixar):
        sc *= 0.3
    return sc


def validate_rel_posix(rel: str) -> None:
    if not rel or rel.startswith("/") or "\\" in rel or ":" in rel:
        raise ValueError(f"Caminho inválido na distribuição: {rel}")
    parts = PurePosixPath(rel).parts
    if not parts or any(p in {"", ".", "..", ".git"} for p in parts):
        raise ValueError(f"Segmento proibido no caminho: {rel}")


def ensure_inside(root: Path, target: Path) -> None:
    abs_root = root.resolve()
    abs_target = target.resolve()
    if not abs_target.is_relative_to(abs_root):
        raise ValueError(f"Caminho escapa da raiz permitida: {target}")


def reject_symlink_chain(root: Path, target: Path) -> None:
    abs_root = Path(os.path.abspath(root))
    abs_target = Path(os.path.abspath(target))
    if abs_root.is_symlink():
        raise ValueError(f"Link simbólico não permitido na raiz: {abs_root}")
    try:
        rel = abs_target.relative_to(abs_root)
    except ValueError as exc:
        raise ValueError(f"Caminho escapa da raiz permitida: {target}") from exc
    cur = abs_root
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            raise ValueError(f"Link simbólico não permitido: {cur}")
        if not cur.exists():
            break


def write_file_atomic(target: Path, data: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)


def is_allowed_adapter_dir(rel: str) -> bool:
    parts = rel.replace("\\", "/").split("/")
    if len(parts) < 3:
        return False
    pref = f"{parts[0]}/{parts[1]}"
    return any(pref in {s, a} for s, a, _, _ in ENV_TARGETS.values())


class Source:
    def __init__(self, local_root: Path | None = None, cache_dir: Path | None = None, revision: str = "", offline: bool = False):
        self.local_root = local_root.resolve() if local_root else None
        self.cache_dir = (cache_dir or default_cache_dir()).resolve()
        self.revision = revision
        self.offline = offline
        self.repo_api = os.environ.get("SNOWBALL_API_BASE", "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball").rstrip("/")
        self.raw_base = os.environ.get("SNOWBALL_RAW_BASE", "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball").rstrip("/")
        # Caminho alternativo quando a API REST recusa (60 consultas/h por IP sem login;
        # em CGNAT o limite costuma estar esgotado): Git por HTTP + pacote .tar.gz da revisão.
        self.git_base = os.environ.get("SNOWBALL_GIT_BASE", "https://github.com/Kanexxxxx/Kanex-Snowball").rstrip("/")
        self.codeload_base = os.environ.get("SNOWBALL_CODELOAD_BASE", "https://codeload.github.com/Kanexxxxx/Kanex-Snowball/tar.gz").rstrip("/")
        try:
            ocioso = float(os.environ.get("SNOWBALL_HTTP_IDLE_MS", ""))
        except ValueError:
            ocioso = 0.0
        self.idle_s = ocioso / 1000 if 200 <= ocioso <= 600_000 else 25.0
        self._tree: dict[str, dict] | None = None

    def _revision_via_git(self) -> str:
        if not self.git_base:
            raise ValueError("caminho alternativo desativado")
        advert = self._http_get_limited(f"{self.git_base}/info/refs?service=git-upload-pack", 1_000_000).decode("utf-8", "replace")
        for line in advert.split("\n"):
            i = line.find(" refs/heads/main")
            if i < 40:
                continue
            resto = line[i + len(" refs/heads/main"):]
            if resto and resto[0] != "\x00":
                continue
            cand = line[i - 40:i]
            if RE_SHA40.fullmatch(cand):
                return cand
        raise ValueError("refs/heads/main não encontrada na resposta do Git")

    def _use_snapshot(self, rev: str) -> None:
        """Extrai o pacote da revisão uma única vez no cache e passa a ler dele."""
        if not RE_SHA40.fullmatch(rev):
            raise ValueError(f"Revisão inválida para o pacote: {rev}")
        destino = self.cache_dir / "snapshots" / rev
        marcador = destino / ".snowball-snapshot-ok"
        if not marcador.is_file():
            if self.offline:
                raise ValueError("Modo --offline sem cópia da biblioteca em cache.")
            if not self.codeload_base:
                raise ValueError("caminho alternativo desativado")
            # O codeload às vezes não responde; uma segunda tentativa resolve. Erro HTTP não se repete.
            for tentativa in (1, 2):
                try:
                    pacote = self._http_get_limited(f"{self.codeload_base}/{rev}", 64_000_000)
                    break
                except urllib.error.HTTPError:
                    raise
                except (OSError, TimeoutError):
                    if tentativa == 2:
                        raise
            destino.parent.mkdir(parents=True, exist_ok=True)
            tmp = Path(tempfile.mkdtemp(prefix=rev[:12] + "-tmp-", dir=destino.parent))
            try:
                arquivos = total = 0
                import io
                with tarfile.open(fileobj=io.BytesIO(pacote), mode="r:gz") as tar:
                    for membro in tar:
                        if not membro.isreg() or "/" not in membro.name:
                            continue  # diretórios são recriados; links e cabeçalhos especiais ficam de fora
                        rel = membro.name.split("/", 1)[1]
                        if not rel:
                            continue
                        validate_rel_posix(rel)
                        if not 0 <= membro.size <= MAX_FILE_BYTES:
                            continue  # mídia grande não é lida pela CLI
                        arquivos += 1
                        total += membro.size
                        if arquivos > 40_000 or total > 200_000_000:
                            raise ValueError("Pacote da biblioteca excede os limites de segurança.")
                        alvo = tmp.joinpath(*rel.split("/"))
                        if tmp.resolve() not in alvo.resolve().parents:
                            raise ValueError(f"Caminho fora da raiz no pacote: {rel}")
                        alvo.parent.mkdir(parents=True, exist_ok=True)
                        dados = tar.extractfile(membro).read(membro.size + 1)
                        if len(dados) != membro.size:
                            raise ValueError(f"Arquivo truncado no pacote: {rel}")
                        with open(alvo, "xb") as f:
                            f.write(dados)
                if arquivos == 0:
                    raise ValueError("Pacote da biblioteca vazio.")
                (tmp / ".snowball-snapshot-ok").write_text(rev + "\n", encoding="utf-8")
                shutil.rmtree(destino, ignore_errors=True)
                os.replace(tmp, destino)
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
        self.local_root = destino.resolve()
        self.revision = rev
        self._tree = None

    def _http_get_limited(self, url: str, limit: int, total_s: float = 300.0) -> bytes:
        """Baixa com limite de bytes, espera máxima sem dados (idle_s) e teto total."""
        if self.offline:
            raise ValueError(f"Modo --offline ativo: acesso bloqueado a {url}")
        req = urllib.request.Request(url, headers={"User-Agent": f"Kanex-Snowball-CLI/{VERSION}"})
        inicio = time.monotonic()
        partes: list[bytes] = []
        tamanho = 0
        with urllib.request.urlopen(req, timeout=self.idle_s) as resp:
            while True:
                bloco = resp.read(min(1 << 16, limit + 1 - tamanho))
                if not bloco:
                    break
                partes.append(bloco)
                tamanho += len(bloco)
                if tamanho > limit:
                    raise ValueError(f"Download excedeu limite de {limit} bytes: {url}")
                if time.monotonic() - inicio > total_s:
                    raise TimeoutError(f"tempo total de {total_s:.0f} s esgotado ao consultar {url}")
        return b"".join(partes)

    def resolve_revision(self) -> str:
        if self.local_root:
            return self.revision or "copia-local"
        if self.revision:
            if not RE_SHA40.fullmatch(self.revision):
                raise ValueError(f"Revisão inválida (esperado SHA de 40 hex): {self.revision}")
            return self.revision
        head_file = self.cache_dir / "head.json"
        if head_file.is_file():
            try:
                cached = json.loads(head_file.read_text(encoding="utf-8"))
                if RE_SHA40.fullmatch(cached.get("sha", "")) and (self.offline or (time.time() - cached.get("ts", 0)) < CACHE_TTL_SECS):
                    self.revision = cached["sha"]
                    return self.revision
            except (OSError, ValueError):
                pass
        if self.offline:
            raise ValueError("Modo --offline sem revisão em cache; conecte-se uma vez ou use --fonte-local.")
        try:
            raw = self._http_get_limited(f"{self.repo_api}/git/ref/heads/main", 256 * 1024)
            sha = json.loads(raw.decode("utf-8")).get("object", {}).get("sha", "")
        except (OSError, ValueError) as erro_api:
            try:
                sha = self._revision_via_git()
            except (OSError, ValueError) as erro_git:
                raise ValueError(f"{erro_api}; caminho alternativo também falhou: {erro_git}") from erro_git
        if not RE_SHA40.fullmatch(sha):
            raise ValueError(f"Revisão inválida retornada pelo GitHub: {sha}")
        self.revision = sha
        write_file_atomic(head_file, json.dumps({"sha": sha, "ts": time.time()}).encode("utf-8"))
        return sha

    def load_tree(self) -> dict[str, dict]:
        if self._tree is not None:
            return self._tree
        if self.local_root:
            entries: dict[str, dict] = {}
            for dirpath, dirnames, filenames in os.walk(self.local_root):
                dirnames[:] = [d for d in dirnames if d not in {".git", "__pycache__", "node_modules", ".vscode"}]
                for name in list(dirnames) + filenames:
                    full = Path(dirpath) / name
                    if full.is_symlink():
                        raise ValueError(f"Link simbólico encontrado na fonte local: {full}")
                for fname in filenames:
                    full = Path(dirpath) / fname
                    rel = full.relative_to(self.local_root).as_posix()
                    entries[rel] = {"path": rel, "mode": "100644", "type": "blob", "size": full.stat().st_size, "sha": ""}
            self._tree = entries
            return entries

        rev = self.resolve_revision()
        tree_file = self.cache_dir / "trees" / f"{rev}.json"
        if tree_file.is_file():
            raw = tree_file.read_bytes()
        elif (self.cache_dir / "snapshots" / rev / ".snowball-snapshot-ok").is_file():
            self._use_snapshot(rev)
            return self.load_tree()
        else:
            try:
                raw = self._http_get_limited(f"{self.repo_api}/git/trees/{rev}?recursive=1", MAX_TREE_BYTES)
            except (OSError, ValueError) as erro_api:
                try:
                    self._use_snapshot(rev)
                except (OSError, ValueError, tarfile.TarError) as erro_pacote:
                    raise ValueError(f"{erro_api}; caminho alternativo também falhou: {erro_pacote}") from erro_pacote
                return self.load_tree()
            write_file_atomic(tree_file, raw)
        doc = json.loads(raw.decode("utf-8"))
        if doc.get("truncated") is not False:
            raise ValueError("O GitHub retornou uma árvore incompleta (truncated=true); operação abortada por segurança.")
        self._tree = {it["path"]: it for it in doc.get("tree", []) if it.get("type") == "blob"}
        return self._tree

    def list_prefix(self, prefix: str) -> list[str]:
        return sorted(p for p in self.load_tree() if p.startswith(prefix))

    def has_file(self, rel: str) -> bool:
        return rel in self.load_tree()

    def read_file(self, rel: str) -> bytes:
        validate_rel_posix(rel)
        tree = self.load_tree()
        entry = tree.get(rel)
        if not entry:
            raise ValueError(f"Arquivo não encontrado na origem: {rel}")
        if entry.get("mode") not in {"100644", "100755"}:
            raise ValueError(f"Modo de arquivo proibido ({entry.get('mode')}) para {rel}")
        size = int(entry.get("size", -1))
        if not 0 <= size <= MAX_FILE_BYTES:
            raise ValueError(f"Arquivo fora do limite permitido ({size} bytes): {rel}")
        if self.local_root:
            full = self.local_root.joinpath(*rel.split("/"))
            reject_symlink_chain(self.local_root, full)
            data = full.read_bytes()
            if len(data) > MAX_FILE_BYTES:
                raise ValueError(f"Arquivo local excedeu limite: {rel}")
            return data
        expected_sha = entry.get("sha", "")
        if not RE_SHA40.fullmatch(expected_sha):
            raise ValueError(f"Blob SHA inválido no manifesto para {rel}")
        blob_cache = self.cache_dir / "blobs" / expected_sha
        if blob_cache.is_file():
            cached = blob_cache.read_bytes()
            if len(cached) == size and git_blob_sha1(cached) == expected_sha:
                return cached
        rev = self.resolve_revision()
        encoded = "/".join(quote(p) for p in rel.split("/"))
        data = self._http_get_limited(f"{self.raw_base}/{rev}/{encoded}", size)
        if len(data) != size or git_blob_sha1(data) != expected_sha:
            raise ValueError(f"Falha de integridade (blob SHA-1/tamanho divergente) em {rel}")
        write_file_atomic(blob_cache, data)
        return data


def adapt_agent(raw: bytes, ambiente: str, filename: str) -> bytes:
    text = raw.decode("utf-8-sig")
    if ambiente in {"claude", "portatil"}:
        return text.encode("utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3 or parts[0].strip():
        raise ValueError(f"Frontmatter inválido no especialista {filename}")
    meta = dict(line.split(": ", 1) for line in parts[1].strip().splitlines() if ": " in line)
    nome = meta.get("name", filename[:-3]).strip()
    desc = meta.get("description", "").strip()
    nota = "\nDevolva relatório no chat quando escrever arquivos não estiver autorizado. O ambiente anfitrião decide ferramentas disponíveis, novas permissões e delegação."
    body = parts[2].strip() + nota
    if ambiente == "codex":
        return f"name = {json.dumps(nome, ensure_ascii=False)}\ndescription = {json.dumps(desc, ensure_ascii=False)}\ndeveloper_instructions = {json.dumps(body, ensure_ascii=False)}\n".encode("utf-8")
    if ambiente == "gemini":
        return f"---\nname: {nome}\ndescription: {json.dumps(desc, ensure_ascii=False)}\nkind: local\ntools: [read_file, grep_search, glob]\n---\n\n{body}\n".encode("utf-8")
    return f"---\nname: {nome}\ndescription: {json.dumps(desc, ensure_ascii=False)}\nmainAgent: false\nsubagent: true\ncommandExecutionPolicy: off\ntools: [read_file]\n---\n\n{body}\n".encode("utf-8")


def read_project_env(project_dir: Path) -> str:
    if not (project_dir / ".projeto-diretor").is_file():
        raise ValueError(f"'{project_dir}' não é um projeto Kanex Snowball (ausência de .projeto-diretor).")
    manifest = project_dir / "projeto.json"
    if manifest.is_file():
        amb = json.loads(manifest.read_text(encoding="utf-8")).get("ambiente", "claude")
        if amb not in ENV_TARGETS:
            raise ValueError(f"Ambiente não reconhecido em projeto.json: {amb}")
        return amb
    return "claude"


def resolve_pack_members(src: Source, pack: str) -> tuple[list[str], list[str]]:
    if not RE_NOME.fullmatch(pack):
        raise ValueError(f"Nome de pacote inválido: {pack}")
    txt = src.read_file(f"pacotes/{pack}.txt").decode("utf-8-sig")
    skills = [l.strip() for l in txt.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    for s in skills:
        if not RE_NOME.fullmatch(s):
            raise ValueError(f"Nome de skill inválido no pacote {pack}: {s}")
    agents: list[str] = []
    if src.has_file("pacotes/agentes.json"):
        mapa = json.loads(src.read_file("pacotes/agentes.json").decode("utf-8"))
        agents = list(mapa.get(pack, []))
        for a in agents:
            if not RE_NOME.fullmatch(a):
                raise ValueError(f"Nome de especialista inválido no pacote {pack}: {a}")
    return skills, agents


def collect_skill_files(src: Source, name: str) -> dict[str, bytes]:
    if not RE_NOME.fullmatch(name):
        raise ValueError(f"Nome de skill inválido: {name}")
    prefix = f"skills/{name}/"
    paths = src.list_prefix(prefix)
    if not paths:
        raise ValueError(f"Skill não encontrada: {name}")
    files = {p[len(prefix):]: src.read_file(p) for p in paths}
    if "SKILL.md" not in files or not any(k in files for k in ("LICENSE", "LICENSE.txt", "LICENSE.md")):
        raise ValueError(f"Skill incompleta ({name}): exige SKILL.md e LICENSE")
    return files


def collect_agent_file(src: Source, name: str, ambiente: str) -> tuple[bytes, str]:
    if not RE_NOME.fullmatch(name):
        raise ValueError(f"Nome de especialista inválido: {name}")
    raw = src.read_file(f"recursos/agentes/{name}.md")
    _, agents_dir, _, ext = ENV_TARGETS[ambiente]
    return adapt_agent(raw, ambiente, f"{name}.md"), f"{agents_dir}/{name}{ext}"


def hash_target_tree(root: Path, rel_resource: str) -> dict[str, str]:
    full = root.joinpath(*rel_resource.split("/"))
    reject_symlink_chain(root, full)
    if not full.exists():
        raise FileNotFoundError(full)
    if full.is_file():
        return {".": sha256_bytes(full.read_bytes())}
    out: dict[str, str] = {}
    for p in sorted(full.rglob("*")):
        if p.is_symlink():
            raise ValueError(f"Link simbólico detectado em {p}")
        if p.is_file():
            out[p.relative_to(full).as_posix()] = sha256_bytes(p.read_bytes())
    return out


def load_all_receipts(project_dir: Path) -> list[dict]:
    rec_dir = project_dir / ".agente-local" / "instalacoes"
    if not rec_dir.is_dir():
        return []
    out = []
    for p in sorted(rec_dir.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        data.setdefault("id", p.stem)
        out.append(data)
    out.sort(key=lambda r: str(r.get("criado_em", "")))
    return out


def materialize_resources(
    src: Source, project_dir: Path, ambiente: str, kind: str, name: str, simular: bool = False, force_overwrite: bool = False
) -> tuple[dict, int]:
    if ambiente not in ENV_TARGETS:
        raise ValueError(f"Ambiente inválido: {ambiente}")
    skills_dir = ENV_TARGETS[ambiente][0]
    if kind == "skill":
        skills, agents = [name], []
    elif kind == "agent":
        skills, agents = [], [name]
    elif kind == "pack":
        skills, agents = resolve_pack_members(src, name)
    else:
        raise ValueError(f"Tipo inválido (use skill, agent ou pack): {kind}")

    rev = src.resolve_revision()
    plan: list[tuple[str, bool, dict[str, bytes]]] = []
    for sk in skills:
        plan.append((f"{skills_dir}/{sk}", True, collect_skill_files(src, sk)))
    for ag in agents:
        body, rel_dest = collect_agent_file(src, ag, ambiente)
        plan.append((rel_dest, False, {".": body}))

    rec = {
        "id": uuid.uuid4().hex,
        "recurso": name,
        "tipo": kind,
        "revisao": rev,
        "ambiente": ambiente,
        "criado_em": datetime.now(timezone.utc).isoformat(),
        "arquivos": {},
    }
    installed = 0
    for rel_key, is_dir, files in plan:
        target = project_dir.joinpath(*rel_key.split("/"))
        reject_symlink_chain(project_dir, target)
        exists = target.exists()
        if simular or (exists and not force_overwrite):
            print(f"{'Existente' if exists else 'Planejado'}: {rel_key} ({len(files)} arquivo(s))")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        hashes: dict[str, str] = {}
        if is_dir:
            stage = Path(tempfile.mkdtemp(dir=target.parent, prefix=".snowball-stage-"))
            try:
                for rel_file, data in files.items():
                    validate_rel_posix(rel_file)
                    dest = stage.joinpath(*rel_file.split("/"))
                    ensure_inside(stage, dest)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(data)
                    hashes[rel_file] = sha256_bytes(data)
                if exists and force_overwrite:
                    shutil.rmtree(target)
                stage.rename(target)
            except BaseException:
                shutil.rmtree(stage, ignore_errors=True)
                raise
        else:
            data = files["."]
            write_file_atomic(target, data)
            hashes["."] = sha256_bytes(data)
        rec["arquivos"][rel_key] = hashes
        installed += 1
        print(f"Instalado: {rel_key} ({len(hashes)} arquivo(s))")

    if not simular and installed > 0:
        rec_path = project_dir / ".agente-local" / "instalacoes" / f"{rec['id']}.json"
        write_file_atomic(rec_path, (json.dumps(rec, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return rec, installed


def init_project(
    src: Source, destino: Path, pack: str = "descoberta", tipo: str = "geral",
    ambiente: str = "claude", existente: bool = False, simular: bool = False
) -> dict:
    if ambiente not in ENV_TARGETS:
        raise ValueError(f"Ambiente inválido: {ambiente}")
    abs_dest = Path(os.path.abspath(destino))
    if src.local_root:
        try:
            ensure_inside(src.local_root, abs_dest)
            raise ValueError("Escolha uma pasta de projeto fora da pasta do kit Snowball.")
        except ValueError as err:
            if "fora da pasta do kit" in str(err):
                raise
    exists = abs_dest.exists() or abs_dest.is_symlink()
    if exists and not existente:
        raise ValueError(f"A pasta '{abs_dest}' já existe; passe --existente para integrar preservando arquivos atuais.")
    if abs_dest.is_symlink():
        raise ValueError(f"Destino é um link simbólico não permitido: {abs_dest}")

    skills, agents = resolve_pack_members(src, pack)
    rev = src.resolve_revision()
    if simular:
        print(f"Simulação init: destino={abs_dest} | pacote={pack} | ambiente={ambiente} | revisao={rev}")
        print(f"Skills ({len(skills)}): {', '.join(skills)}")
        print(f"Especialistas ({len(agents)}): {', '.join(agents)}")
        return {"simulado": True, "skills": skills, "agentes": agents}

    temp_parent: Path | None = None
    work_dir = abs_dest
    if not exists:
        abs_dest.parent.mkdir(parents=True, exist_ok=True)
        temp_parent = Path(tempfile.mkdtemp(dir=abs_dest.parent, prefix=".snowball-init-"))
        work_dir = temp_parent / "projeto"
        work_dir.mkdir(parents=True, exist_ok=True)

    try:
        skills_dir, agents_dir, _, _ = ENV_TARGETS[ambiente]
        for sub in (".agente-local/instalacoes", skills_dir, agents_dir):
            work_dir.joinpath(*sub.split("/")).mkdir(parents=True, exist_ok=True)
        for rel in ("AGENTS.md", "LICENSE", ".gitignore", "knowledge/indice.json"):
            dest = work_dir.joinpath(*rel.split("/"))
            if not dest.exists() and src.has_file(rel):
                write_file_atomic(dest, src.read_file(rel))
        if ambiente == "gemini" and not (work_dir / "GEMINI.md").exists():
            write_file_atomic(work_dir / "GEMINI.md", b"# Kanex Snowball no Gemini CLI\n\n@./AGENTS.md\n")
        elif ambiente == "claude" and not (work_dir / "CLAUDE.md").exists():
            write_file_atomic(work_dir / "CLAUDE.md", "# Kanex Snowball no Claude Code\n\nLeia `AGENTS.md`, `PASSAGEM.md` e use as skills em `.claude/skills/` e especialistas em `.claude/agents/`.\n".encode("utf-8"))
        if not (work_dir / ".projeto-diretor").exists():
            write_file_atomic(work_dir / ".projeto-diretor", b"")
        if not (work_dir / "PASSAGEM.md").exists():
            pass_txt = f"# Passagem\n\n- Tipo: {tipo}\n- Ambiente: {ambiente}\n- Pacote inicial: {pack}\n- Revisão inicial: {rev}\n- Próxima ação: definir objetivo e primeira entrega verificável.\n"
            write_file_atomic(work_dir / "PASSAGEM.md", pass_txt.encode("utf-8"))
        if not (work_dir / "projeto.json").exists():
            manifest = {
                "tipo": tipo, "pacote": pack, "ambiente": ambiente, "revisao_biblioteca": rev,
                "projeto_id": uuid.uuid4().hex, "cli_runtime": f"python {platform.python_version()}",
            }
            write_file_atomic(work_dir / "projeto.json", (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

        rec, count = materialize_resources(src, work_dir, ambiente, "pack", pack)
        ativ = {
            "protocolo": 2, "ecossistema": "Kanex Snowball", "cli_runtime": f"python {platform.python_version()}",
            "revisao": rev, "ambiente": ambiente, "pacote_inicial": pack, "tipo": tipo,
            "skills": skills, "agentes": agents, "recibo_inicial": rec["id"],
            "criado_em": datetime.now(timezone.utc).isoformat(),
            "diagnostico": {"sistema": platform.system().lower(), "arquitetura": platform.machine(), "cpu_logicas": os.cpu_count() or 1},
        }
        write_file_atomic(work_dir / ".agente-local" / "ativacao.json", (json.dumps(ativ, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

        if not exists:
            work_dir.rename(abs_dest)
            if temp_parent:
                shutil.rmtree(temp_parent, ignore_errors=True)
                temp_parent = None
        print(f"Projeto Kanex Snowball pronto em: {abs_dest} ({count} recursos materializados | Recibo: {rec['id']})")
        return {"destino": str(abs_dest), "recibo": rec["id"], "recursos": count}
    except BaseException:
        if temp_parent:
            shutil.rmtree(temp_parent, ignore_errors=True)
        raise



def agrupar_familias(hits: list, familias: list, por_nome: dict) -> tuple[list, dict[str, list[str]]]:
    """Mostra uma família de skills (mesmo propósito, fontes diferentes) uma vez só.

    `hits` já vem ordenado; cada item tem o recurso (dict com "nome") na última posição.
    A família entra na posição do membro mais bem colocado, representada pela recomendada.
    Devolve os hits que ficam e, para cada recomendada, a lista das outras versões.
    """
    familia_de = {}
    for f in familias:
        if f.get("recomendada") in por_nome:
            for membro in [f["recomendada"], *f.get("alternativas", [])]:
                familia_de[membro] = f
    vistas, ficam = set(), []
    for h in hits:
        f = familia_de.get(h[-1].get("nome"))
        if f is None:
            ficam.append(h)
        elif f["recomendada"] not in vistas:
            vistas.add(f["recomendada"])
            ficam.append((*h[:-1], por_nome[f["recomendada"]]))
    outras = {f["recomendada"]: list(f.get("alternativas", [])) for f in familias}
    return ficam, outras
