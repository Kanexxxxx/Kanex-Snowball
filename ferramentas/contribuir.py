"""Interface acessível para preparar e sanitizar contribuições voluntárias sem exigir Git.

Nunca envia dados automaticamente: gera uma prévia local sanitizada, mostra exatamente o que
será compartilhado e o que foi removido, e orienta o envio voluntário por Issue ou Pull Request.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from security.scanner import escanear_texto, sanitizar_texto, verificar_licenca  # noqa: E402


def slugify(texto: str) -> str:
    limpo = re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")
    return (limpo[:64] or "contribuicao-snowball").strip("-")


def preparar_contribuicao(
    titulo: str,
    autor: str,
    categoria: str,
    contexto: str,
    problema: str,
    objetivo: str,
    solucao: str,
    resultado_observado: str,
    evidencias: list[str],
    limitacoes: list[str],
    licenca: str = "MIT",
    nivel_evidencia: str = "experiencia_pessoal",
    ferramentas: list[str] | None = None,
    alternativas: list[str] | None = None,
    erros_encontrados: list[str] | None = None,
    correcoes: list[str] | None = None,
    ambiente_tecnico: str = "",
    custos: str = "R$ 0",
    autoriza_credito: bool = False,
) -> dict[str, Any]:
    """Sanitiza entradas, estrutura conforme schemas/contribution.schema.json e devolve prévia."""
    remocoes: list[str] = []

    def limpar(val: str) -> str:
        txt, alt = sanitizar_texto(val)
        remocoes.extend(alt)
        return txt

    payload = {
        "id": slugify(titulo),
        "titulo": limpar(titulo),
        "autor": {"identificacao": limpar(autor) if autoriza_credito else "contribuidor-anonimo",
                 "autoriza_credito": autoriza_credito is True},
        "categoria": categoria,
        "camada": "C",
        "estado_validacao": "em_quarentena",
        "nivel_evidencia": nivel_evidencia,
        "classificacao": "estudo_de_caso" if nivel_evidencia in {"experiencia_pessoal", "observacao"} else "dominio_especifico",
        "contexto": limpar(contexto),
        "problema": limpar(problema),
        "objetivo": limpar(objetivo),
        "solucao": limpar(solucao),
        "ferramentas_envolvidas": [limpar(x) for x in (ferramentas or [])],
        "alternativas_consideradas": [limpar(x) for x in (alternativas or [])],
        "resultado_observado": limpar(resultado_observado),
        "erros_encontrados": [limpar(x) for x in (erros_encontrados or [])],
        "correcoes_realizadas": [limpar(x) for x in (correcoes or [])],
        "evidencias": [limpar(x) for x in evidencias if x.strip()],
        "limitacoes": [limpar(x) for x in limitacoes if x.strip()],
        "contraindicacoes": [],
        "ambiente_tecnico": limpar(ambiente_tecnico),
        "custos": limpar(custos),
        "licenca": licenca,
        "dependencias": [],
        "aplicabilidade": "Verifique contexto e limitações antes de replicar em outro projeto.",
        "tags": [categoria],
        "declaracoes": {
            "dados_privados_removidos": False,
            "possui_autorizacao_compartilhar": False,
            "compreende_decisao_fundador": False,
            "sem_remuneracao_ou_poder_administrativo": False,
            "dco_assinado": False,
        },
        "data_criacao": datetime.now(timezone.utc).isoformat(),
        "data_revisao": None,
        "sha_avaliado": None,
    }

    scan = escanear_texto(json.dumps(payload, ensure_ascii=False), nome_arquivo=f"{payload['id']}.json")
    lic_ok, lic_msg = verificar_licenca(licenca)
    return {
        "contribuicao": payload,
        "sanitizacao_aplicada": sorted(set(remocoes)),
        "scanner": scan,
        "licenca_valida": lic_ok,
        "licenca_mensagem": lic_msg,
        "envio_automatico": False,
        "aviso_publico": (
            "Nada foi enviado. Revise a prévia abaixo antes de abrir uma Issue em "
            "https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml ou enviar um Pull Request. "
            "Lembre-se de que conteúdos publicados em repositório público podem ser copiados em forks."
        ),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--entrada-json", type=Path, required=True, help="Arquivo JSON rascunho da experiência")
    p.add_argument("--saida-previa", type=Path, help="Salva a prévia sanitizada localmente")
    a = p.parse_args()
    bruto = json.loads(a.entrada_json.read_text(encoding="utf-8-sig"))
    previa = preparar_contribuicao(
        titulo=bruto["titulo"],
        autor=bruto.get("autor", "contribuidor-anonimo"),
        categoria=bruto.get("categoria", "experiencia-humana"),
        contexto=bruto["contexto"],
        problema=bruto["problema"],
        objetivo=bruto["objetivo"],
        solucao=bruto["solucao"],
        resultado_observado=bruto["resultado_observado"],
        evidencias=bruto.get("evidencias", []),
        limitacoes=bruto.get("limitacoes", []),
        licenca=bruto.get("licenca", "MIT"),
        nivel_evidencia=bruto.get("nivel_evidencia", "experiencia_pessoal"),
        ferramentas=bruto.get("ferramentas_envolvidas"),
        alternativas=bruto.get("alternativas_consideradas"),
        erros_encontrados=bruto.get("erros_encontrados"),
        correcoes=bruto.get("correcoes_realizadas"),
        ambiente_tecnico=bruto.get("ambiente_tecnico", ""),
        custos=bruto.get("custos", "R$ 0"),
    )
    if previa["scanner"]["bloqueado"]:
        if a.saida_previa:
            p.error("A triagem encontrou conteúdo sensível. Revise a entrada antes de exportar a prévia.")
        print(json.dumps({"scanner": previa["scanner"], "envio_automatico": False}, ensure_ascii=True, indent=2))
        raise SystemExit(2)
    if a.saida_previa:
        with a.saida_previa.open("x", encoding="utf-8") as destino:
            json.dump(previa["contribuicao"], destino, ensure_ascii=False, indent=2)
    print(json.dumps(previa, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
