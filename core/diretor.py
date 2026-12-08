"""Registra e revalida etapas do projeto com separação rigorosa entre:
- aprovação criptográfica real verificada (OpenSSH ssh-keygen -Y verify)
- aprovação externa em plataforma com separação de permissões (GitHub PR Review)
- aprovação declarada não autenticada (JSON local na pasta do projeto)

Uso: python -m core.diretor --help.
"""
import argparse
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .assinatura import NAMESPACE_PADRAO, verificar_assinatura_ssh, verificar_confirmacao_github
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


def _projeto_exige_autenticacao_estrita(raiz: Path) -> bool:
    manifesto = raiz / "projeto.json"
    if manifesto.is_file():
        try:
            return bool(json.loads(manifesto.read_text(encoding="utf-8")).get("aprovacao_estrita"))
        except (OSError, json.JSONDecodeError):
            return False
    return False


def _validar_comprovante_humano(
    raiz,
    caminho_comprovante,
    refs_evidencias,
    assinatura_ssh=None,
    chaves_autorizadas=None,
    confirmacao_github=None,
    exigir_autenticacao=False,
):
    """Valida comprovante de aprovação humana sem jamais aceitar assinatura falsa em JSON local."""
    if not caminho_comprovante and not confirmacao_github:
        raise ValueError(
            "Declaração '--responsavel humano' sozinha não comprova decisão humana. "
            "Forneça --comprovante-humano (com --assinatura-ssh + --chaves-autorizadas para autenticação real) "
            "ou --confirmacao-github <owner/repo#pr>."
        )

    hashes_evidencias = {r["sha256"].lower() for r in refs_evidencias}
    aprovador = ""
    origem_interacao = ""
    sha_aprovado = ""
    arquivo_rel = None
    arquivo_sha = None
    payload_bytes = b""

    if caminho_comprovante:
        arq_comp = arquivo_do_projeto(raiz, caminho_comprovante)
        payload_bytes = arq_comp.read_bytes()
        try:
            dados = json.loads(payload_bytes.decode("utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Comprovante humano precisa ser um JSON válido dentro do projeto.") from exc
        if not isinstance(dados, dict):
            raise ValueError("Comprovante humano deve ser um objeto JSON.")
        aprovador = str(dados.get("aprovador", "")).strip()
        decisao = str(dados.get("decisao", "")).strip().lower()
        sha_aprovado = str(dados.get("artefato_sha256", "")).strip().lower()
        origem_interacao = str(dados.get("origem_interacao", "")).strip()
        if not aprovador or aprovador.lower() in {"agente", "ia", "bot", "diretor", "sistema"}:
            raise ValueError("Comprovante humano exige identificação real do aprovador (não agente/bot).")
        if decisao != "aprovado":
            raise ValueError("Comprovante humano precisa conter decisao='aprovado'.")
        if not origem_interacao:
            raise ValueError("Comprovante humano deve registrar como a aprovação ocorreu.")
        if sha_aprovado not in hashes_evidencias:
            raise ValueError(
                "Comprovante humano diverge do SHA-256 das evidências atuais. "
                "Se o artefato mudou, solicite nova aprovação humana."
            )
        arquivo_rel = arq_comp.relative_to(raiz).as_posix()
        arquivo_sha = impressao(arq_comp)

    verificacao_ssh = None
    verificacao_github = None

    if assinatura_ssh or chaves_autorizadas:
        if not (caminho_comprovante and assinatura_ssh and chaves_autorizadas):
            raise ValueError(
                "Verificação criptográfica SSH exige --comprovante-humano, --assinatura-ssh e --chaves-autorizadas juntos."
            )
        verificacao_ssh = verificar_assinatura_ssh(
            payload_bytes=payload_bytes,
            assinatura_path=Path(assinatura_ssh),
            allowed_signers_path=Path(chaves_autorizadas),
            principal=aprovador,
            projeto_raiz=raiz,
            namespace=NAMESPACE_PADRAO,
        )

    if confirmacao_github:
        if len(hashes_evidencias) != 1:
            raise ValueError("Agrupe múltiplas evidências em um manifesto e aprove seu hash.")
        alvo_sha = sha_aprovado or next(iter(hashes_evidencias))
        verificacao_github = verificar_confirmacao_github(
            referencia_pr=confirmacao_github,
            artefato_sha256=alvo_sha,
            aprovador_esperado=aprovador or None,
        )
        if not aprovador:
            aprovador = verificacao_github["aprovador_github"]
        if not origem_interacao:
            origem_interacao = f"github-pr:{confirmacao_github}"
        sha_aprovado = alvo_sha

    autenticacao_criptografica = bool(verificacao_ssh and verificacao_ssh.get("verificada"))
    autenticada_externamente = bool(
        (verificacao_ssh and verificacao_ssh.get("separacao_permissoes"))
        or (verificacao_github and verificacao_github.get("verificada"))
    )

    if autenticacao_criptografica and verificacao_ssh["separacao_permissoes"]:
        nivel = "aprovacao_criptografica_verificada"
        aviso = None
    elif autenticacao_criptografica:
        nivel = "aprovacao_criptografica_chave_local_sem_separacao"
        aviso = "Assinatura SSH verificada matematicamente, mas a lista de chaves não atende à política administrativa de confiança."
    elif verificacao_github and verificacao_github.get("verificada"):
        nivel = "aprovacao_externa_github_verificada"
        aviso = None
    else:
        nivel = "aprovacao_declarada_nao_autenticada"
        aviso = (
            "Aprovação apenas declarada em JSON local na pasta controlada pelo agente; "
            "NÃO comprova identidade humana de forma independente nem possui autenticação criptográfica."
        )

    if exigir_autenticacao and nivel not in {"aprovacao_criptografica_verificada", "aprovacao_externa_github_verificada"}:
        raise ValueError(
            f"Modo estrito ativo: '{nivel}' não é aceito. "
            "Forneça assinatura SSH verificada com a lista administrativa protegida ou revisão APPROVED no GitHub."
        )

    return {
        "arquivo": arquivo_rel,
        "sha256": arquivo_sha,
        "aprovador": aprovador,
        "origem_interacao": origem_interacao,
        "artefato_sha256": sha_aprovado,
        "autenticacao_criptografica": autenticacao_criptografica,
        "autenticada_externamente": autenticada_externamente,
        "nivel_verificacao": nivel,
        "verificacao_ssh": verificacao_ssh,
        "verificacao_github": verificacao_github,
        "aviso_seguranca": aviso,
    }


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
        atual = {
            "estado": ev["estado"],
            "nota": ev["nota"],
            "nivel_verificacao": ev.get("nivel_verificacao", "declaracao_legada"),
        }
        if pendente or any(ultimo[dep][0] > ordem for dep in deps):
            atual = {"estado": "revalidar", "motivo": "Uma etapa anterior mudou ou está pendente."}
        elif ev["estado"] == "concluido":
            for ref in ev["evidencias"]:
                try:
                    igual = impressao(arquivo_do_projeto(raiz, ref["arquivo"])) == ref["sha256"]
                except (OSError, ValueError):
                    igual = False
                if not igual:
                    atual = {"estado": "revalidar", "motivo": f"Evidência modificada ou removida: {ref['arquivo']}"}
                    break
            comp = ev.get("comprovante_humano")
            if atual["estado"] == "concluido" and isinstance(comp, dict) and comp.get("arquivo"):
                try:
                    if impressao(arquivo_do_projeto(raiz, comp["arquivo"])) != comp["sha256"]:
                        atual = {"estado": "revalidar", "motivo": "Comprovante de aprovação humana foi alterado."}
                except (OSError, ValueError):
                    atual = {"estado": "revalidar", "motivo": "Comprovante de aprovação humana ausente."}
        resultado[etapa] = atual
    return resultado


def registrar(
    raiz,
    etapa,
    situacao,
    nota,
    evidencias,
    responsavel,
    comprovante_humano=None,
    assinatura_ssh=None,
    chaves_autorizadas=None,
    confirmacao_github=None,
    exigir_autenticacao=False,
):
    raiz = raiz.resolve()
    if not nota.strip():
        raise ValueError("Registre uma decisão ou impedimento.")
    arq = diario(raiz)
    arq.parent.mkdir(exist_ok=True)
    trava = arq.with_suffix(".lock")
    try:
        trava.touch(exist_ok=False)
    except FileExistsError as exc:
        raise ValueError("O diário está em uso. Se a sessão anterior encerrou, confira e recupere a trava local.") from exc
    try:
        eventos = ler(raiz)
        estados = estado(raiz, eventos)
        refs = []
        comp_validado = None
        if situacao == "concluido":
            for dep in ETAPAS[etapa]:
                if estados[dep]["estado"] != "concluido":
                    raise ValueError(f"Pré-condição pendente: {dep}.")
            if not evidencias:
                raise ValueError("A conclusão requer ao menos um artefato verificável.")
            if etapa == "revisao-especializada" and responsavel not in {"revisor", "humano"}:
                raise ValueError("Identifique a revisão especializada.")
            for nome in dict.fromkeys(evidencias):
                arquivo = arquivo_do_projeto(raiz, nome)
                if arquivo == arq or arquivo == trava:
                    raise ValueError("O diário e a trava não servem como evidência de etapa.")
                refs.append({"arquivo": arquivo.relative_to(raiz).as_posix(), "sha256": impressao(arquivo)})
            if etapa == "aprovacao-humana":
                if responsavel != "humano":
                    raise ValueError("A etapa aprovacao-humana exige decisão humana.")
                estrito = bool(exigir_autenticacao or _projeto_exige_autenticacao_estrita(raiz))
                comp_validado = _validar_comprovante_humano(
                    raiz,
                    comprovante_humano,
                    refs,
                    assinatura_ssh=assinatura_ssh,
                    chaves_autorizadas=chaves_autorizadas,
                    confirmacao_github=confirmacao_github,
                    exigir_autenticacao=estrito,
                )

        if etapa == "aprovacao-humana" and comp_validado:
            nivel = comp_validado["nivel_verificacao"]
        elif responsavel == "revisor":
            nivel = "revisao_especializada"
        elif responsavel == "ferramenta":
            nivel = "revisao_automatizada"
        else:
            nivel = "responsavel_declarado"

        evento = {
            "etapa": etapa,
            "estado": situacao,
            "nota": nota.strip(),
            "responsavel_declarado": responsavel,
            "nivel_verificacao": nivel,
            "comprovante_humano": comp_validado,
            "evidencias": refs,
            "utc": datetime.now(timezone.utc).isoformat(),
        }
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
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--projeto", type=Path, default=Path.cwd())
    comandos = p.add_subparsers(dest="comando", required=True)
    comandos.add_parser("estado")
    i = comandos.add_parser("identificar")
    i.add_argument("artefato")
    r = comandos.add_parser("registrar")
    r.add_argument("etapa", choices=ETAPAS)
    r.add_argument("estado", choices=ESTADOS)
    r.add_argument("--nota", required=True)
    r.add_argument("--evidencia", action="append", default=[])
    r.add_argument("--responsavel", choices=["diretor", "ferramenta", "revisor", "humano"], default="diretor")
    r.add_argument("--comprovante-humano", help="JSON de aprovação humana contendo aprovador, decisao, origem_interacao e artefato_sha256")
    r.add_argument("--assinatura-ssh", help="Arquivo .sig gerado com `ssh-keygen -Y sign -n kanex-snowball-aprovacao`")
    r.add_argument("--chaves-autorizadas", help="Arquivo allowed_signers (provisionado pelo administrador para modo estrito)")
    r.add_argument("--confirmacao-github", help="Pull Request no formato owner/repo#numero com revisão APPROVED contendo o SHA-256")
    r.add_argument("--exigir-autenticacao", action="store_true", help="Rejeita aprovação declarada não autenticada")
    a = p.parse_args()
    try:
        raiz = a.projeto.resolve()
        if a.comando == "identificar":
            diario(raiz)
            artefato = arquivo_do_projeto(raiz, a.artefato)
            resultado = {
                "projeto_id": identidade(raiz),
                "artefato": artefato.relative_to(raiz).as_posix(),
                "sha256": impressao(artefato),
            }
        elif a.comando == "estado":
            resultado = estado(raiz)
        else:
            resultado = registrar(
                raiz,
                a.etapa,
                a.estado,
                a.nota,
                a.evidencia,
                a.responsavel,
                comprovante_humano=a.comprovante_humano,
                assinatura_ssh=a.assinatura_ssh,
                chaves_autorizadas=a.chaves_autorizadas,
                confirmacao_github=a.confirmacao_github,
                exigir_autenticacao=a.exigir_autenticacao,
            )
        print(json.dumps(resultado, ensure_ascii=True, indent=2))
    except (ValueError, OSError, KeyError, TypeError) as erro:
        p.error(str(erro))


if __name__ == "__main__":
    main()
