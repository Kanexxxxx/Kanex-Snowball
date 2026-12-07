"""Cria um projeto independente multi-IA em uma pasta nova (Python 3.9+)."""
import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from adapters.plataformas import materializar_adaptadores  # noqa: E402
from core.diretor import DiretorProjeto  # noqa: E402
from recursos import componentes  # noqa: E402

PADROES = {"canal": "essencial", "jogo": "jogos", "geral": "projeto-geral"}


def copiar(nome, destino, alvo=None):
    origem = KIT / nome
    final = destino / (alvo or nome)
    final.parent.mkdir(parents=True, exist_ok=True)
    if origem.is_dir():
        shutil.copytree(origem, final, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    else:
        shutil.copy2(origem, final)


def criar(destino, pacote=None, tipo="canal", motor="indefinido", plataformas="todas"):
    destino = destino.resolve()
    if destino.exists() or destino.is_relative_to(KIT):
        raise ValueError("Escolha uma pasta nova fora do kit.")
    pacote = pacote or PADROES[tipo]
    if not re.fullmatch("[a-z0-9-]+", pacote):
        raise ValueError("Nome de pacote inválido.")
    selecionados = componentes(pacote)
    skills_origens = [(origem.name, origem) for origem, rel in selecionados if rel.parts[:2] == (".claude", "skills")]
    agentes_origens = [(origem.stem, origem) for origem, rel in selecionados if rel.parts[:2] == (".claude", "agents")]

    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destino.parent) as temp:
        projeto = Path(temp) / "projeto"
        projeto.mkdir()
        for nome in (
            "AGENTE.md", "AGENTS.md", "ATIVAR.md", "LICENSE", ".gitignore",
            ".claude/hooks", ".claude/statusline.js", ".claude/settings.exemplo.json",
            "core", "adapters",
            "setup/biblioteca.py",
            "setup/verificar-ambiente.ps1", "setup/preparar-dependencias.py",
            "ferramentas/ambiente.py", "ferramentas/ativacao.py", "ferramentas/rodar_local.py",
        ):
            if (KIT / nome).exists():
                copiar(nome, projeto)
        for nome in (
            "briefing.md", "experimento.md", "pipeline.json", "REGRAS.md",
            "validar_manifesto.py", "entregar.py", "comparar_csv.py", "curar_acervo.py",
        ):
            copiar("modelos/projetos/" + nome, projeto)
        if tipo == "canal":
            copiar("modelos/projetos/fila_render.py", projeto)
            copiar("templates/canal/docs", projeto, "docs")
            copiar("docs", projeto)
            for p in (KIT / "templates").glob("*"):
                if p.is_file():
                    copiar("templates/" + p.name, projeto)
            for nome in (
                "midia", "sfx", "eleven", "piloto_local", "piloto_gate", "projecao",
                "fruta_master", "fruta_qa", "fruta_creditos", "fruta_prompt_lint",
                "obsidian_cofre", "conectores", "qa_legendas",
            ):
                copiar("ferramentas/" + nome + ".py", projeto)
            if pacote == "quadrinhos-dublados":
                copiar("ferramentas/xinka", projeto)
            copiar("setup/instalar-windows.ps1", projeto)
            copiar("templates/canal/CLAUDE.md", projeto, "CLAUDE.md")
        else:
            copiar("templates/projeto", projeto, ".")
            modelos_por_pacote = {
                "sites": ("briefing-site.md", "contrato-api.yaml"),
                "apis": ("contrato-api.yaml", "pedidos_demo.py"),
                "automacoes": ("rascunhos_demo.py",),
                "negocio-crm": ("pedidos_demo.py",),
            }
            for nome in modelos_por_pacote.get(pacote, ()):
                copiar("modelos/projetos/" + nome, projeto)
            for guia in (
                "18-qualidade-e-gosto", "19-ia-editor-e-dispositivo",
                "21-contexto-e-rotina", "22-pesquisar-ferramentas",
                "QUALIDADE-SEM-GENERICIDADE",
            ):
                if (KIT / "docs" / f"{guia}.md").is_file():
                    copiar("docs/" + guia + ".md", projeto)

        for nome in ("perfil-criativo.md", "orcamento-e-qa.md"):
            copiar("templates/" + nome, projeto, ".agente-local/" + nome)
        copiar("templates/perfil-de-usuario.md", projeto, ".agente-local/perfil.md")
        perfil_nome = "perfil-do-canal.md" if tipo == "canal" else "perfil-do-projeto.md"
        copiar(
            ("templates/canal/docs/" if tipo == "canal" else "templates/projeto/docs/") + perfil_nome,
            projeto,
            ".agente-local/" + perfil_nome,
        )
        if tipo == "jogo":
            arquivos = {
                "web": ["index.html", "estado.js", "memoria.js"],
                "godot": ["objetivo.gd"],
                "roblox": ["Objetivo.luau"],
                "indefinido": [],
            }[motor]
            for nome in ["README.md", *arquivos]:
                copiar("modelos/jogos/" + nome, projeto)

        for nome in ("fila", "prontos", "metricas", ".obsidian"):
            (projeto / nome).mkdir(parents=True, exist_ok=True)

        # Materializa fonte canônica para todas as plataformas selecionadas (Claude, Antigravity, Codex, Gemini, Portátil)
        adaptadores = materializar_adaptadores(
            projeto,
            skills_origens=skills_origens,
            agentes_origens=agentes_origens,
            plataformas=plataformas,
            tipo=tipo,
            pacote=pacote,
        )

        (projeto / ".projeto-diretor").touch()
        if tipo == "canal":
            (projeto / ".canal-diretor").touch()
        perfil = "docs/perfil-do-canal.md" if tipo == "canal" else "docs/perfil-do-projeto.md"
        revisao = os.environ.get("AGENTE_REVISAO", "cópia local")
        (projeto / "PASSAGEM.md").write_text(
            f"# Passagem\n\nTipo: {tipo}\nPerfil local: .agente-local/{perfil_nome}\n"
            f"Modelo compartilhável: {perfil}\nRevisão inicial: {revisao}\n"
            f"Plataformas preparadas: {', '.join(adaptadores.keys())}\n"
            "Próxima ação: confirmar o primeiro resultado que o criador quer testar.\n",
            encoding="utf-8",
        )
        (projeto / "projeto.json").write_text(
            json.dumps(
                {
                    "projeto_ecossistema": "Kanex Snowball",
                    "tipo": tipo,
                    "motor": motor,
                    "pacote": pacote,
                    "plataformas": list(adaptadores.keys()),
                    "revisao_biblioteca": revisao,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        # Inicializa estado verificável do Diretor Universal
        diretor = DiretorProjeto(projeto, dominio=tipo, revisao=revisao)
        diretor.salvar()

        if destino.exists():
            raise FileExistsError(destino)
        projeto.rename(destino)
    print(f"Projeto Kanex Snowball criado em {destino} (plataformas: {', '.join(adaptadores.keys())})")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino", type=Path)
    p.add_argument("--tipo", choices=PADROES, default="canal")
    p.add_argument("--pacote")
    p.add_argument("--motor", choices=["indefinido", "web", "godot", "roblox"], default="indefinido")
    p.add_argument(
        "--plataformas",
        default="todas",
        help="Lista separada por vírgula (claude,antigravity,codex,gemini,portatil) ou 'todas'",
    )
    args = p.parse_args()
    if args.tipo != "jogo" and args.motor != "indefinido":
        p.error("--motor só se aplica a jogos.")
    criar(args.destino, args.pacote, args.tipo, args.motor, args.plataformas)


if __name__ == "__main__":
    main()
