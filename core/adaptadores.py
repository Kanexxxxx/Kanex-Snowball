"""Materializa os mesmos procedimentos no formato da ferramenta selecionada."""
import json
from pathlib import Path

ALVOS = {
    "claude": (".claude/skills", ".claude/agents", "CLAUDE.md"),
    "codex": (".agents/skills", ".codex/agents", "AGENTS.md"),
    "antigravity": (".agents/skills", ".agents/agents", "AGENTS.md"),
    "gemini": (".agents/skills", ".gemini/agents", "GEMINI.md"),
    "portatil": ("capacidades/skills", "capacidades/agentes", "AGENTE.md"),
}
DIRETORIOS = {p for skill,agente,_ in ALVOS.values() for p in (skill,agente)}
NOMES_CLI = {"claude":"claude","codex":"codex","antigravity":"agy","gemini":"gemini"}


def ambiente_do_projeto(projeto):
    manifesto = projeto / "projeto.json"
    ambiente = json.loads(manifesto.read_text(encoding="utf-8")).get("ambiente", "claude") if manifesto.is_file() else "claude"
    if ambiente not in ALVOS:
        raise ValueError("O ambiente do projeto não é reconhecido.")
    return ambiente


def destino(ambiente, relativo):
    skill, agente, _ = ALVOS[ambiente]
    if relativo.parent.name == "skills":
        return Path(skill) / relativo.name
    extensao = ".toml" if ambiente == "codex" else ".md"
    return Path(agente) / relativo.with_suffix(extensao).name


def especialista(origem, ambiente):
    texto = origem.read_text(encoding="utf-8-sig")
    if ambiente in {"claude","portatil"}:
        return texto
    marcador, campos, corpo = texto.split("---",2)
    if marcador.strip():
        raise ValueError(f"Frontmatter inválido: {origem.name}")
    metadados = dict(linha.split(": ",1) for linha in campos.strip().splitlines() if ": " in linha)
    nome, descricao = metadados["name"], metadados["description"]
    nota = ("\nDevolva relatório no chat quando escrever arquivos não estiver autorizado. "
            "O ambiente anfitrião decide ferramentas disponíveis, novas permissões e delegação.")
    if ambiente == "codex":
        return (f"name = {texto_entre_aspas(nome)}\ndescription = {texto_entre_aspas(descricao)}\n"
                f"developer_instructions = {texto_entre_aspas(corpo.strip() + nota)}\n")
    if ambiente == "gemini":
        toolset = "\nkind: local\ntools: [read_file, grep_search, glob]"
    else:
        toolset = "\nmainAgent: false\nsubagent: true\ncommandExecutionPolicy: off\ntools: [read_file]"
    return f"---\nname: {nome}\ndescription: {texto_entre_aspas(descricao)}{toolset}\n---\n\n{corpo.strip()}{nota}\n"


def texto_entre_aspas(texto):
    return json.dumps(texto,ensure_ascii=False)


def preparar_entrada(projeto, ambiente):
    if ambiente == "gemini":
        (projeto/"GEMINI.md").write_text("# Kanex Snowball no Gemini CLI\n\n@./AGENTE.md\n",encoding="utf-8")


def recursos_locais(projeto, ambiente):
    skill, agente, entrada = ALVOS[ambiente]
    return {"ambiente":ambiente,"instrucao":entrada,"caminhos":{"skills":skill,"agentes":agente},
            "skills":sorted(p.parent.name for p in (projeto/skill).glob("*/SKILL.md")),
            "agentes":sorted(p.stem for p in (projeto/agente).glob("*.toml" if ambiente=="codex" else "*.md")),
            "descoberta_no_host":"pendente" if ambiente!="portatil" else "manual"}
