"""Avalia uma contribuição comunitária em quarentena e gera o Relatório de Decisão para Kanex.

Executa:
1. Validação estrutural contra campos obrigatórios do schema.
2. Inspeção estática de segurança, privacidade, prompt injection e arquivos críticos.
3. Verificação de licença e suficiência de evidências.
4. Detecção de duplicação em relação ao conhecimento validado existente.
5. Emissão de recomendação (NUNCA executa merge nem aprova definitivamente).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from security.quarentena import calcular_sha_conteudo  # noqa: E402
from security.scanner import escanear_texto, verificar_licenca  # noqa: E402
from core.evidencias import arquivo_do_projeto  # noqa: E402

CAMPOS_OBRIGATORIOS = (
    "id", "titulo", "autor", "categoria", "contexto", "problema",
    "objetivo", "solucao", "resultado_observado", "evidencias", "limitacoes", "licenca", "declaracoes",
)


def _palavras(texto: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", texto.lower()) if len(w) >= 4}


def detectar_duplicacao(contribuicao: dict[str, Any], indice_conhecimento: list[dict[str, Any]]) -> list[dict[str, Any]]:
    alvo = _palavras(f"{contribuicao.get('titulo', '')} {contribuicao.get('problema', '')} {contribuicao.get('solucao', '')}")
    if not alvo:
        return []
    similares = []
    for item in indice_conhecimento:
        base = _palavras(f"{item.get('titulo', '')} {item.get('problema', '')} {item.get('resumo', '')}")
        if not base:
            continue
        jaccard = len(alvo & base) / len(alvo | base)
        if jaccard >= 0.45:
            similares.append({"id": item["id"], "titulo": item["titulo"], "similaridade": round(jaccard, 2)})
    similares.sort(key=lambda x: -x["similaridade"])
    return similares


def avaliar(
    contribuicao: dict[str, Any],
    arquivos_afetados: list[str] | None = None,
    indice_conhecimento: list[dict[str, Any]] | None = None,
    *,
    raiz_revisao: Path | None = None,
) -> dict[str, Any]:
    faltas = [c for c in CAMPOS_OBRIGATORIOS if not contribuicao.get(c)]
    declaracoes = contribuicao.get("declaracoes")
    for campo in ("dados_privados_removidos", "possui_autorizacao_compartilhar",
                  "compreende_decisao_fundador", "sem_remuneracao_ou_poder_administrativo"):
        if not isinstance(declaracoes, dict) or declaracoes.get(campo) is not True:
            faltas.append(f"declaracoes.{campo}")
    evidencias = contribuicao.get("evidencias") or []
    limitacoes = contribuicao.get("limitacoes") or []
    if not isinstance(evidencias, list) or not any(isinstance(e, str) and len(e.strip()) >= 8 for e in evidencias):
        faltas.append("evidencias-insuficientes")
    if not isinstance(limitacoes, list) or not any(isinstance(l, str) and len(l.strip()) >= 8 for l in limitacoes):
        faltas.append("limitacoes-insuficientes")

    lic_ok, lic_msg = verificar_licenca(str(contribuicao.get("licenca", "")))
    texto_completo = json.dumps(contribuicao, ensure_ascii=False)
    scan_conteudo = escanear_texto(texto_completo, nome_arquivo=f"{contribuicao.get('id', 'proposta')}.json")
    achados = list(scan_conteudo["achados"])
    arquivos_verificados = {}
    raiz = raiz_revisao.resolve() if raiz_revisao else None
    for arq in arquivos_afetados or []:
        res_arq = escanear_texto("", nome_arquivo=arq, verificar_codigo=False)
        achados.extend(res_arq["achados"])
        if raiz is None:
            faltas.append(f"cópia de revisão ausente para {arq}")
            continue
        try:
            caminho = arquivo_do_projeto(raiz, arq)
            with caminho.open("rb") as arquivo:
                bruto = arquivo.read(2_000_001)
            if len(bruto) > 2_000_000 or b"\x00" in bruto:
                raise ValueError("Arquivo binário ou acima do limite da análise textual.")
            texto = bruto.decode("utf-8-sig")
        except (ValueError, OSError):
            faltas.append(f"arquivo sem inspeção textual: {arq}")
            continue
        achados.extend(escanear_texto(texto, nome_arquivo=arq)["achados"])
        arquivos_verificados[arq] = hashlib.sha256(bruto).hexdigest()

    criticos = [a for a in achados if a["severidade"] == "critico"]
    altos = [a for a in achados if a["severidade"] == "alto"]
    falha_seguranca = bool(criticos or altos)

    if indice_conhecimento is None:
        idx_path = KIT / "knowledge" / "indice.json"
        indice_conhecimento = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.is_file() else []
    duplicatas = detectar_duplicacao(contribuicao, indice_conhecimento)

    bloqueios = []
    if falha_seguranca:
        bloqueios.extend(a["detalhe"] for a in criticos + altos)
    if not lic_ok:
        bloqueios.append(lic_msg)
    if faltas:
        bloqueios.append(f"Campos/evidências ausentes ou insuficientes: {', '.join(faltas)}")

    if falha_seguranca or not lic_ok:
        recomendacao = "recomendada_rejeicao"
    elif faltas:
        recomendacao = "aguardando_evidencias"
    elif duplicatas:
        recomendacao = "aguardando_correcoes"
    else:
        recomendacao = "recomendada_aprovacao"

    sha = calcular_sha_conteudo(contribuicao)
    return {
        "identificacao": contribuicao.get("id", "sem-id"),
        "titulo": contribuicao.get("titulo", ""),
        "autor": contribuicao.get("autor", {}),
        "sha_conteudo_avaliado": sha,
        "arquivos_afetados": arquivos_afetados or [],
        "arquivos_verificados_sha256": arquivos_verificados,
        "licenca": {"valida": lic_ok, "detalhe": lic_msg},
        "seguranca": {"falha_critica_ou_alta": falha_seguranca, "achados": achados},
        "duplicacao": duplicatas,
        "faltas": faltas,
        "bloqueios": bloqueios,
        "recomendacao_agentes": recomendacao,
        "decisoes_disponiveis_para_kanex": [
            "aprovar",
            "aprovar_com_correcoes",
            "solicitar_informacoes",
            "adiar",
            "recusar",
        ],
        "decisao_fundador": None,
        "aviso_governanca": "Relatório consultivo. Somente @Kanexxxxx pode aprovar e incorporar a revisão exata avaliada.",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("contribuicao_json", type=Path)
    p.add_argument("--arquivos", nargs="*", default=[])
    p.add_argument("--raiz-revisao", type=Path, help="Raiz da cópia isolada da contribuição")
    a = p.parse_args()
    dados = json.loads(a.contribuicao_json.read_text(encoding="utf-8-sig"))
    rel = avaliar(dados, arquivos_afetados=a.arquivos, raiz_revisao=a.raiz_revisao)
    print(json.dumps(rel, ensure_ascii=True, indent=2))
    raise SystemExit(2 if rel["seguranca"]["falha_critica_ou_alta"] or not rel["licenca"]["valida"] else 0)


if __name__ == "__main__":
    main()
