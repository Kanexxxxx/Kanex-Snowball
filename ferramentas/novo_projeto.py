"""Cria um projeto independente em uma pasta nova (Python 3.9+)."""
import argparse
import json
import re
import shutil
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
PADROES = {"canal":"essencial", "jogo":"jogos", "geral":"projeto-geral"}

def copiar(nome, destino, alvo=None):
    origem = KIT / nome
    final = destino / (alvo or nome)
    final.parent.mkdir(parents=True, exist_ok=True)
    if origem.is_dir():
        shutil.copytree(origem, final, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    else:
        shutil.copy2(origem, final)

def criar(destino, pacote=None, tipo="canal", motor="indefinido"):
    destino = destino.resolve()
    if destino.exists() or destino.is_relative_to(KIT):
        raise ValueError("Escolha uma pasta nova fora do kit.")
    pacote = pacote or PADROES[tipo]
    if not re.fullmatch("[a-z0-9-]+", pacote):
        raise ValueError("Nome de pacote inválido.")
    lista = KIT / "pacotes" / (pacote + ".txt")
    if not lista.is_file():
        raise ValueError("Pacote desconhecido.")
    nomes = lista.read_text(encoding="utf-8").splitlines()
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destino.parent) as temp:
        projeto = Path(temp) / "projeto"
        projeto.mkdir()
        for nome in ("AGENTS.md", ".gitignore", ".claude/hooks", ".claude/statusline.js", ".claude/settings.exemplo.json",
                     "setup/verificar-ambiente.ps1", "ferramentas/ambiente.py"):
            copiar(nome, projeto)
        for nome in ("briefing.md", "experimento.md", "pipeline.json", "REGRAS.md", "validar_manifesto.py", "entregar.py", "comparar_csv.py", "curar_acervo.py"):
            copiar("modelos/projetos/"+nome, projeto)
        if tipo == "canal":
            copiar("modelos/projetos/fila_render.py", projeto)
            copiar("templates/canal/docs", projeto, "docs")
            copiar("docs", projeto)
            for p in (KIT / "templates").glob("*"):
                if p.is_file():
                    copiar("templates/"+p.name, projeto)
            for nome in ("midia","sfx","eleven","piloto_local","projecao","fruta_master","fruta_qa","fruta_creditos","fruta_prompt_lint","obsidian_cofre","conectores"):
                copiar("ferramentas/"+nome+".py", projeto)
            if pacote == "quadrinhos-dublados":
                copiar("ferramentas/xinka", projeto)
            copiar(".claude/agents", projeto)
            copiar("setup/instalar-windows.ps1", projeto)
            copiar("templates/canal/CLAUDE.md", projeto, "CLAUDE.md")
        else:
            copiar("templates/projeto", projeto, ".")
            if tipo == "jogo":
                arquivos = {"web":["index.html","estado.js","memoria.js"],
                            "godot":["objetivo.gd"],"roblox":["Objetivo.luau"],"indefinido":[]}[motor]
                for nome in ["README.md",*arquivos]:
                    copiar("modelos/jogos/"+nome, projeto)
        for nome in ("fila", "prontos", "metricas", ".obsidian", ".claude/skills"):
            (projeto / nome).mkdir(parents=True, exist_ok=True)
        for nome in filter(None, nomes):
            if not re.fullmatch("[a-z0-9-]+", nome):
                raise ValueError("Entrada de pacote inválida.")
            copiar("skills/"+nome, projeto, ".claude/skills/"+nome)
        (projeto/".projeto-diretor").touch()
        if tipo == "canal":
            (projeto/".canal-diretor").touch()
        perfil = "docs/perfil-do-canal.md" if tipo == "canal" else "docs/perfil-do-projeto.md"
        (projeto/"PASSAGEM.md").write_text(f"# Passagem\n\nTipo: {tipo}\nPerfil: {perfil}\nPróxima ação: confirmar o primeiro resultado que o criador quer testar.\n",encoding="utf-8")
        (projeto/"projeto.json").write_text(json.dumps({"tipo":tipo,"motor":motor,"pacote":pacote},indent=2),encoding="utf-8")
        if destino.exists():
            raise FileExistsError(destino)
        projeto.rename(destino)
    print(f"Abra o Claude Code em {destino}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino", type=Path)
    p.add_argument("--tipo", choices=PADROES, default="canal")
    p.add_argument("--pacote")
    p.add_argument("--motor", choices=["indefinido","web","godot","roblox"], default="indefinido")
    args=p.parse_args()
    if args.tipo != "jogo" and args.motor != "indefinido":
        p.error("--motor só se aplica a jogos.")
    criar(args.destino,args.pacote,args.tipo,args.motor)

if __name__ == "__main__":
    main()
