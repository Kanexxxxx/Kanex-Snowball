"""Registra aprendizagens voluntárias no projeto privado, sem envio ou publicação."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import uuid

from .diretor import diario
from .evidencias import arquivo_do_projeto, impressao, objeto_json

CAMPOS = ("dominio","problema","contexto","tentativa","resultado","aprendizado","limites")
CAMPOS_PUBLICOS = (*CAMPOS,"origem_publica","licenca","exemplo_reproduzivel")
DADOS_PRIVADOS = re.compile(
    r"(?i)[a-z]:[/\\]|/(?:home|Users)/|[\w.+-]+@[\w.-]+\.[a-z]{2,}|"
    r"(?:sk-(?:proj-)?|ghp_|github_pat_|AIza|AKIA)[a-z0-9_-]{16,}|"
    r"(?:[A-Za-z0-9_-]*[A-Za-z][A-Za-z0-9_-]*)\.local\b|drive\.google\.com|\b(?:cookies?|credenciais|senha)\s*[:=]"
)


def registrar(raiz, nome):
    base = diario(raiz).parent
    caminho=arquivo_do_projeto(raiz,nome)
    origem=objeto_json(caminho)
    if origem.get("consentimento_local") is not True:
        raise ValueError("A pessoa precisa optar pelo registro privado de aprendizagem.")
    faltando=[chave for chave in CAMPOS if not isinstance(origem.get(chave),str) or not origem[chave].strip()]
    if faltando:
        raise ValueError(f"Complete os campos: {', '.join(faltando)}.")
    referencias = origem.get("evidencias", [])
    if not isinstance(referencias,list) or not referencias:
        raise ValueError("Registre ao menos uma evidência local.")
    evidencias=[]
    for item in referencias:
        arquivo=arquivo_do_projeto(raiz,item)
        evidencias.append({"arquivo":arquivo.relative_to(raiz).as_posix(),"sha256":impressao(arquivo)})
    pasta=base/"aprendizado"
    if not pasta.resolve().is_relative_to(raiz):
        raise ValueError("Diretório de aprendizagem aponta para fora do projeto.")
    pasta.mkdir(parents=True,exist_ok=True)
    ident=uuid.uuid4().hex
    resultado={"id":ident,"estado":"privado-revisao-pendente","utc":datetime.now(timezone.utc).isoformat(),
               **{campo:origem[campo].strip() for campo in CAMPOS},"evidencias":evidencias}
    with (pasta/(ident+".json")).open("x",encoding="utf-8") as arq:
        json.dump(resultado,arq,ensure_ascii=False,indent=2)
    return ident


def previa_publica(raiz, nome, exigir_consentimento=False):
    origem=objeto_json(arquivo_do_projeto(raiz,nome))
    if exigir_consentimento and origem.get("consentimento_para_propor") is not True:
        raise ValueError("Autorize explicitamente a preparação de um rascunho para contribuição.")
    if set(origem) != {*CAMPOS_PUBLICOS,"consentimento_para_propor"}:
        raise ValueError("Use os campos públicos do modelo. Dados e evidências privadas ficam no projeto.")
    dados={}
    for campo in CAMPOS_PUBLICOS:
        valor=origem[campo]
        if not isinstance(valor,str) or not valor.strip() or len(valor)>3000 or DADOS_PRIVADOS.search(valor):
            raise ValueError(f"O campo {campo} está vazio ou precisa ser sanitizado.")
        dados[campo]=valor.strip()
    return dados


def preparar_para_revisao(raiz, nome):
    dados = previa_publica(raiz, nome, exigir_consentimento=True)
    pasta=diario(raiz).parent/"contribuicoes-em-revisao"
    if not pasta.resolve().is_relative_to(raiz):
        raise ValueError("A área de contribuições precisa ficar dentro do projeto.")
    pasta.mkdir(parents=True,exist_ok=True)
    ident=uuid.uuid4().hex
    with (pasta/(ident+".json")).open("x",encoding="utf-8") as arq:
        json.dump({"id":ident,"estado":"aguarda-revisao","dados":dados},arq,ensure_ascii=False,indent=2)
    return ident


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("proposta",help="JSON voluntário dentro do projeto")
    p.add_argument("--projeto",type=Path,default=Path.cwd())
    modo = p.add_mutually_exclusive_group()
    modo.add_argument("--preparar-rascunho",action="store_true")
    modo.add_argument("--previa",action="store_true")
    a=p.parse_args()
    try:
        if a.previa:
            print(json.dumps(previa_publica(a.projeto.resolve(), a.proposta), ensure_ascii=True, indent=2))
        elif a.preparar_rascunho:
            ident=preparar_para_revisao(a.projeto.resolve(),a.proposta)
            print(f"Rascunho em revisão local: {ident}")
        else:
            ident=registrar(a.projeto.resolve(),a.proposta)
            print(f"Aprendizagem privada registrada: {ident}")
    except (OSError,ValueError,TypeError) as erro:
        p.error(str(erro))


if __name__=="__main__":
    main()
