"""Cria um projeto independente em uma pasta nova (Python 3.9+)."""
import argparse
import json
import os
import re
import shutil
import tempfile
import uuid

from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import adaptadores
from ativacao import registrar as registrar_ativacao
from recursos import componentes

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

def criar(destino, pacote=None, tipo="canal", motor="indefinido", ambiente="claude", revisao_ativacao=None):
    destino = destino.resolve()
    if destino.exists() or destino.is_relative_to(KIT):
        raise ValueError("Escolha uma pasta nova fora do kit.")
    pacote = pacote or PADROES[tipo]
    if not re.fullmatch("[a-z0-9-]+", pacote):
        raise ValueError("Nome de pacote inválido.")
    selecionados = componentes(pacote)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destino.parent) as temp:
        projeto = Path(temp) / "projeto"
        projeto.mkdir()
        for nome in ("AGENTS.md", "LICENSE", ".gitignore", "core",
                     "setup/biblioteca.py", "setup/__init__.py", "knowledge/indice.json",
                     "setup/verificar-ambiente.ps1", "setup/preparar-dependencias.py", "ferramentas/ambiente.py",
                     "ferramentas/ativacao.py", "ferramentas/rodar_local.py"):
            copiar(nome, projeto)
        if ambiente == "claude":
            for nome in (".claude/hooks",".claude/statusline.js",".claude/settings.exemplo.json"):
                copiar(nome,projeto)
        for nome in ("briefing.md", "experimento.md", "pipeline.json", "REGRAS.md", "validar_manifesto.py", "entregar.py", "comparar_csv.py", "curar_acervo.py"):
            copiar("modelos/projetos/"+nome, projeto)
        if tipo == "canal":
            copiar("modelos/projetos/fila_render.py", projeto)
            copiar("templates/canal/docs", projeto, "docs")
            copiar("docs", projeto)
            for p in (KIT / "templates").glob("*"):
                if p.is_file():
                    copiar("templates/"+p.name, projeto)
            for nome in ("midia","sfx","eleven","voz_kokoro","transcricao_local","piloto_local","piloto_gate","projecao","fruta_master","fruta_qa","fruta_creditos","fruta_prompt_lint","obsidian_cofre","conectores","qa_legendas"):
                copiar("ferramentas/"+nome+".py", projeto)
            if pacote == "quadrinhos-dublados":
                copiar("ferramentas/xinka", projeto)
            copiar("setup/instalar-windows.ps1", projeto)
            copiar("templates/canal/CLAUDE.md", projeto, "CLAUDE.md")
        else:
            copiar("templates/projeto", projeto, ".")
            for modelo in ("aprendizagem-privada.json", "contribuicao-publica.json"):
                copiar("templates/"+modelo, projeto)
            modelos_por_pacote = {
                "sites": ("briefing-site.md", "contrato-api.yaml"),
                "apis": ("contrato-api.yaml", "pedidos_demo.py"),
                "automacoes": ("rascunhos_demo.py",),
                "negocio-crm": ("pedidos_demo.py",),
            }
            for nome in modelos_por_pacote.get(pacote, ()):
                copiar("modelos/projetos/"+nome, projeto)
            for guia in ("essencia/gosto-e-identidade", "essencia/qualidade-sem-generico", "guias/ia-editor-e-dispositivo",
                         "guias/contexto-e-rotina", "guias/pesquisar-ferramentas", "guias/diretor-universal",
                         "guias/compatibilidade", "comunidade/curadoria"):
                copiar("docs/"+guia+".md", projeto)
        for nome in ("perfil-criativo.md", "orcamento-e-qa.md"):
            copiar("templates/"+nome,projeto,".agente-local/"+nome)
        copiar("templates/perfil-de-usuario.md",projeto,".agente-local/perfil.md")
        # Perfis com dados reais ficam fora do versionamento por padrão.
        perfil_nome = "perfil-do-canal.md" if tipo == "canal" else "perfil-do-projeto.md"
        copiar(("templates/canal/docs/" if tipo == "canal" else "templates/projeto/docs/")+perfil_nome,
               projeto,".agente-local/"+perfil_nome)
        if tipo == "jogo":
            arquivos = {"web":["index.html","estado.js","memoria.js"],
                        "godot":["objetivo.gd"],"roblox":["Objetivo.luau"],"indefinido":[]}[motor]
            for nome in ["README.md",*arquivos]:
                copiar("modelos/jogos/"+nome, projeto)
        for nome in ("fila", "prontos", "metricas", ".obsidian", adaptadores.ALVOS[ambiente][0]):
            (projeto / nome).mkdir(parents=True, exist_ok=True)
        for origem, relativo in selecionados:
            alvo=projeto/adaptadores.destino(ambiente,relativo)
            if origem.is_dir():
                copiar(origem.relative_to(KIT),projeto,alvo.relative_to(projeto))
            else:
                alvo.parent.mkdir(parents=True,exist_ok=True)
                alvo.write_text(adaptadores.especialista(origem,ambiente),encoding="utf-8")
        adaptadores.preparar_entrada(projeto,ambiente)
        (projeto/".projeto-diretor").touch()
        if tipo == "canal":
            (projeto/".canal-diretor").touch()
        perfil = "docs/perfil-do-canal.md" if tipo == "canal" else "docs/perfil-do-projeto.md"
        revisao = revisao_ativacao or os.environ.get("AGENTE_REVISAO", "cópia local")
        (projeto/"PASSAGEM.md").write_text(f"# Passagem\n\nTipo: {tipo}\nPerfil local: .agente-local/{perfil_nome}\n"
                                           f"Modelo compartilhável: {perfil}\nRevisão inicial: {revisao}\n"
                                           "Próxima ação: confirmar o primeiro resultado que o criador quer testar.\n",encoding="utf-8")
        (projeto/"projeto.json").write_text(json.dumps({"tipo":tipo,"motor":motor,"pacote":pacote,
                                                        "revisao_biblioteca":revisao,"ambiente":ambiente,
                                                        "projeto_id":str(uuid.uuid4())},indent=2),encoding="utf-8")
        if destino.exists():
            raise FileExistsError(destino)
        if revisao_ativacao:
            registrar_ativacao(projeto, revisao, pacote)
        projeto.rename(destino)
    print(f"Abra o ambiente {ambiente} em {destino}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino", type=Path)
    p.add_argument("--tipo", choices=PADROES, default="canal")
    p.add_argument("--pacote")
    p.add_argument("--motor", choices=["indefinido","web","godot","roblox"], default="indefinido")
    p.add_argument("--ambiente", choices=adaptadores.ALVOS, default="claude")
    p.add_argument("--revisao-ativacao", help="revisão Git informada pelo instalador")
    args=p.parse_args()
    if args.tipo != "jogo" and args.motor != "indefinido":
        p.error("--motor só se aplica a jogos.")
    criar(args.destino,args.pacote,args.tipo,args.motor,args.ambiente,args.revisao_ativacao)

if __name__ == "__main__":
    main()
