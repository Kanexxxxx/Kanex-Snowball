"""Registra e revalida etapas do projeto. Uso: python -m core.diretor --help."""
import argparse
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .evidencias import arquivo_do_projeto, identidade, impressao

ETAPAS = {
    "descoberta": (),
    "viabilidade": ("descoberta",),
    "planejamento": ("viabilidade",),
    "preparacao": ("planejamento",),
    "prova": ("preparacao",),
    "producao": ("prova",),
    "validacao-tecnica": ("producao",),
    "revisao-especializada": ("validacao-tecnica",),
    "aprovacao-humana": ("revisao-especializada",),
    "entrega": ("aprovacao-humana",),
    "aprendizado": ("entrega",),
}
ESTADOS = ("concluido", "em-correcao", "bloqueado")


def diario(raiz):
    raiz = raiz.resolve()
    if not (raiz / ".projeto-diretor").is_file():
        raise ValueError("Aponte para uma pasta de projeto Kanex Snowball.")
    local = raiz / ".agente-local"
    if not local.resolve().is_relative_to(raiz):
        raise ValueError("O diário precisa ficar dentro do projeto.")
    return local / "fluxo.jsonl"


def ler(raiz):
    arq = diario(raiz)
    if not arq.is_file():
        return []
    if not arq.resolve().is_relative_to(raiz.resolve()):
        raise ValueError("Diário aponta para fora do projeto.")
    eventos = []
    with arq.open(encoding="utf-8") as stream:
        for linha in stream:
            try:
                eventos.append(json.loads(linha))
            except json.JSONDecodeError as exc:
                raise ValueError("Diário inválido. Preserve-o para recuperação antes de continuar.") from exc
    return eventos


def estado(raiz, eventos=None):
    raiz = raiz.resolve()
    eventos = ler(raiz) if eventos is None else eventos
    ultimo = {ev["etapa"]: (i, ev) for i, ev in enumerate(eventos)}
    resultado = {}
    for etapa, deps in ETAPAS.items():
        registro = ultimo.get(etapa)
        pendente = next((dep for dep in deps if resultado[dep]["estado"] != "concluido"), None)
        if registro is None:
            resultado[etapa] = {"estado": "aguardando", "dependencia": pendente}
            continue
        ordem, ev = registro
        atual = {"estado": ev["estado"], "nota": ev["nota"]}
        if pendente or any(ultimo[dep][0] > ordem for dep in deps):
            atual = {"estado":"revalidar", "motivo":"Uma etapa anterior mudou ou está pendente."}
        elif ev["estado"] == "concluido":
            for ref in ev["evidencias"]:
                try:
                    igual = impressao(arquivo_do_projeto(raiz, ref["arquivo"])) == ref["sha256"]
                except (OSError, ValueError):
                    igual = False
                if not igual:
                    atual = {"estado":"revalidar","motivo":f"Evidência modificada ou removida: {ref['arquivo']}"}
                    break
        resultado[etapa] = atual
    return resultado


def registrar(raiz, etapa, situacao, nota, evidencias, responsavel):
    raiz = raiz.resolve()
    if not nota.strip():
        raise ValueError("Registre uma decisão ou impedimento.")
    arq = diario(raiz)
    arq.parent.mkdir(exist_ok=True)
    # Serializa mudanças concorrentes de estado e preserva o diário anterior se a gravação falhar.
    trava = arq.with_suffix(".lock")
    try:
        trava.touch(exist_ok=False)
    except FileExistsError as exc:
        raise ValueError("O diário está em uso. Se a sessão anterior encerrou, confira e recupere a trava local.") from exc
    try:
        eventos = ler(raiz)
        estados = estado(raiz, eventos)
        refs = []
        if situacao == "concluido":
            for dep in ETAPAS[etapa]:
                if estados[dep]["estado"] != "concluido":
                    raise ValueError(f"Pré-condição pendente: {dep}.")
            if not evidencias:
                raise ValueError("A conclusão requer ao menos um artefato verificável.")
            if etapa == "aprovacao-humana" and responsavel != "humano":
                raise ValueError("Registre a aprovação a partir de uma decisão humana documentada.")
            if etapa == "revisao-especializada" and responsavel not in {"revisor", "humano"}:
                raise ValueError("Identifique a revisão especializada.")
            for nome in dict.fromkeys(evidencias):
                arquivo = arquivo_do_projeto(raiz, nome)
                if arquivo == arq or arquivo == trava:
                    raise ValueError("O diário e a trava não servem como evidência de etapa.")
                refs.append({"arquivo":arquivo.relative_to(raiz).as_posix(),"sha256":impressao(arquivo)})
        evento = {"etapa": etapa, "estado": situacao, "nota":nota.strip(),
                  "responsavel_declarado":responsavel, "evidencias":refs,
                  "utc":datetime.now(timezone.utc).isoformat()}
        with tempfile.NamedTemporaryFile(dir=arq.parent, mode="w", encoding="utf-8", delete=False) as f:
            temp = Path(f.name)
            for item in [*eventos, evento]:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        try:
            temp.replace(arq)
        finally:
            temp.unlink(missing_ok=True)
        return evento
    finally:
        trava.unlink(missing_ok=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--projeto", type=Path, default=Path.cwd())
    comandos=p.add_subparsers(dest="comando",required=True)
    comandos.add_parser("estado")
    i=comandos.add_parser("identificar")
    i.add_argument("artefato")
    r=comandos.add_parser("registrar")
    r.add_argument("etapa",choices=ETAPAS)
    r.add_argument("estado",choices=ESTADOS)
    r.add_argument("--nota",required=True)
    r.add_argument("--evidencia",action="append",default=[])
    r.add_argument("--responsavel",choices=["diretor","ferramenta","revisor","humano"],default="diretor")
    a=p.parse_args()
    try:
        raiz=a.projeto.resolve()
        if a.comando=="identificar":
            diario(raiz)
            artefato=arquivo_do_projeto(raiz,a.artefato)
            resultado={"projeto_id":identidade(raiz),"artefato":artefato.relative_to(raiz).as_posix(),
                       "sha256":impressao(artefato)}
        elif a.comando=="estado":
            resultado=estado(raiz)
        else:
            resultado=registrar(raiz,a.etapa,a.estado,a.nota,a.evidencia,a.responsavel)
        print(json.dumps(resultado,ensure_ascii=True,indent=2))
    except (ValueError, OSError, KeyError, TypeError) as erro:
        p.error(str(erro))


if __name__=="__main__":
    main()
