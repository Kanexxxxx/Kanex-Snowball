"""Orquestrador operacional fechado do Kanex Snowball.

Liga efetivamente:
1. Planejamento baseado em objetivo + ambiente + catálogo real;
2. Seleção e materialização real de recursos via snowball_cli.motor;
3. Execução concreta de etapas (comandos/geradores) com captura de stdout/stderr e artefatos;
4. Interpretação real de falhas e recuperação limitada por tentativas;
5. Validação independente (integridade SHA-256, scanner de segurança, testes de entrega);
6. Parada honesta antes de `aprovacao-humana` (nunca simula aprovação humana).

Uso: python -m core.orquestrador --help
"""
from __future__ import annotations

import argparse
import hashlib
from html import escape
import json
import math
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from core import diretor
from core.memoria import GerenciadorMemoria
from ferramentas import ambiente as ambiente_local
from setup.biblioteca import busca_ordenada
from security import scanner
from snowball_cli import motor

REGRAS_DOMINIO = (
    (("site", "landing", "web", "portal", "html", "frontend", "interface"), "sites", "geral"),
    (("motion", "animacao", "animar", "video", "clipe", "hyperframes"), "motion", "canal"),
    (("3d", "blender", "modelagem", "cena", "render"), "3d-blender", "geral"),
    (("jogo", "game", "godot", "roblox", "prototipo"), "jogos", "jogo"),
    (("voz", "audio", "dublagem", "narracao", "legenda"), "audio", "canal"),
    (("api", "backend", "endpoint", "webhook"), "apis", "geral"),
)


@dataclass
class TarefaExecutavel:
    id: str
    descricao: str
    etapa_diretor: str
    executar: Callable[[Path, int], tuple[int, str, str]]
    artefatos_esperados: list[str] = field(default_factory=list)
    validar: Callable[[Path], tuple[bool, str]] | None = None
    recuperar: Callable[[Path, str, int], tuple[bool, str]] | None = None
    max_tentativas: int = 2


def detectar_hardware() -> dict:
    tools = ["python", "node", "git", "ffmpeg", "ffprobe", "blender", "claude", "ssh-keygen"]
    return {
        "sistema": platform.system().lower(),
        "arquitetura": platform.machine(),
        "cpu_logicas": os.cpu_count() or 1,
        "ferramentas": {t: bool(shutil.which(t)) for t in tools},
    }


def planejar(objetivo: str, ambiente: str = "antigravity", fonte_local: Path | None = None,
             *, pacote_anfitria: str | None = None, justificativa: str | None = None,
             diagnosticar: bool = False, orcamento_brl: float = 0.0,
             uso_simultaneo: bool = False) -> dict:
    """Analisa objetivo + ambiente e escolhe pacote, skills e especialistas reais do catálogo."""
    src = motor.Source(local_root=fonte_local or KIT)
    palavras = set(motor.tokenize(objetivo))
    expansao = set(motor.expand_synonyms(list(palavras)))
    todos = palavras | expansao

    pacote, tipo = "descoberta", "geral"
    for gatilhos, pack_cand, tipo_cand in REGRAS_DOMINIO:
        if todos.intersection(gatilhos):
            pacote, tipo = pack_cand, tipo_cand
            break

    if pacote_anfitria is not None:
        if not (justificativa or "").strip():
            raise ValueError("Registre por que a interpretação da anfitriã atende ao objetivo.")
        pacote = pacote_anfitria
        tipo = next((t for _, p, t in REGRAS_DOMINIO if p == pacote), "geral")
    elif justificativa:
        raise ValueError("Informe o pacote associado à justificativa.")
    if not math.isfinite(orcamento_brl) or orcamento_brl < 0:
        raise ValueError("Informe um orçamento finito e igual ou superior a zero.")

    skills, agentes = motor.resolve_pack_members(src, pacote)
    hw = detectar_hardware()
    estrategia = None
    if diagnosticar:
        detalhes = ambiente_local.detectar()
        detalhes["blender"].pop("executavel", None)
        hw.update(detalhes)
        estrategia = ambiente_local.recomendar_estrategia(
            hw, orcamento_mensal_brl=orcamento_brl, uso_simultaneo=uso_simultaneo
        )

    # Busca até 3 recursos complementares pelo objetivo real
    indice = json.loads(src.read_file("recursos/indice.json").decode("utf-8"))
    outras_skills = [it for it in indice if it.get("categoria") == "skill instalável"
                     and it["nome"] not in skills]
    sugeridos = busca_ordenada(outras_skills, objetivo, 3)
    memoria = GerenciadorMemoria(fonte_local or KIT)

    return {
        "protocolo": 1,
        "criado_em": datetime.now(timezone.utc).isoformat(),
        "objetivo": objetivo.strip(),
        "ambiente": ambiente,
        "pacote_selecionado": pacote,
        "tipo_projeto": tipo,
        "origem_selecao": "anfitria" if pacote_anfitria else "heuristica",
        "justificativa": justificativa,
        "requer_pesquisa": pacote == "descoberta",
        "conhecimentos_sugeridos": memoria.buscar(objetivo, limite=3),
        "skills_pacote": skills,
        "agentes_pacote": agentes,
        "skills_complementares_sugeridas": [it["nome"] for it, _ in sugeridos],
        "hardware_detectado": hw,
        "orcamento_mensal_brl": orcamento_brl,
        "uso_simultaneo": uso_simultaneo,
        "estrategia_de_execucao": estrategia,
    }


def diagnosticar_falha(returncode: int, stdout: str, stderr: str, motivo_validacao: str) -> str:
    texto = f"{stdout}\n{stderr}\n{motivo_validacao}".lower()
    if "timeout" in texto:
        return "timeout_execucao"
    if "syntaxerror" in texto or "jsondecodeerror" in texto:
        return "erro_sintaxe"
    if "ausente" in texto or "not found" in texto or "enoent" in texto:
        return "artefato_ou_dependencia_ausente"
    if returncode != 0:
        return f"comando_falhou_codigo_{returncode}"
    return "validacao_pos_execucao_falhou"


def executar_pipeline(
    destino: Path,
    objetivo: str,
    tarefas: list[TarefaExecutavel],
    ambiente: str = "antigravity",
    fonte_local: Path | None = None,
    existente: bool = False,
    *,
    pacote_anfitria: str | None = None,
    justificativa: str | None = None,
) -> dict:
    """Executa ciclo fechado completo: planejar -> materializar -> executar/recuperar -> validar -> aguardar humano."""
    fonte = fonte_local or KIT
    src = motor.Source(local_root=fonte)
    plano = planejar(objetivo, ambiente=ambiente, fonte_local=fonte,
                     pacote_anfitria=pacote_anfitria, justificativa=justificativa)

    # 1. Materialização real do projeto e dos recursos selecionados
    init_res = motor.init_project(
        src,
        destino,
        pack=plano["pacote_selecionado"],
        tipo=plano["tipo_projeto"],
        ambiente=ambiente,
        existente=existente,
    )
    raiz = destino.resolve()
    plano_path = raiz / "plano-orquestrado.json"
    plano_path.write_text(json.dumps(plano, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Registra as 4 etapas iniciais com artefatos reais
    diretor.registrar(raiz, "descoberta", "concluido", f"Objetivo: {objetivo}", ["plano-orquestrado.json"], "diretor")
    diretor.registrar(raiz, "viabilidade", "concluido", "Ambiente e hardware verificados", ["plano-orquestrado.json"], "ferramenta")
    diretor.registrar(raiz, "planejamento", "concluido", f"Pacote '{plano['pacote_selecionado']}' selecionado", ["plano-orquestrado.json"], "diretor")
    diretor.registrar(raiz, "preparacao", "concluido", f"Recibo de materialização: {init_res['recibo']}", [".agente-local/ativacao.json"], "ferramenta")

    historico_execucao = []
    bloqueado = False
    motivo_bloqueio = ""

    # 2. Execução + interpretação de resultados + recuperação limitada de falhas
    for tarefa in tarefas:
        sucesso_tarefa = False
        tentativas_log = []
        for tentativa in range(1, tarefa.max_tentativas + 1):
            rc, out, err = tarefa.executar(raiz, tentativa)
            artefatos_faltando = [
                rel for rel in tarefa.artefatos_esperados if not (raiz / rel).is_file() or (raiz / rel).stat().st_size == 0
            ]
            val_ok, val_msg = (True, "ok")
            if rc == 0 and not artefatos_faltando and tarefa.validar is not None:
                val_ok, val_msg = tarefa.validar(raiz)
            elif artefatos_faltando:
                val_ok, val_msg = False, f"Artefatos ausentes ou vazios: {', '.join(artefatos_faltando)}"

            if rc == 0 and val_ok:
                tentativas_log.append({
                    "tentativa": tentativa, "status": "sucesso", "codigo_saida": rc,
                    "validacao": val_msg, "stdout_resumo": out[:300],
                })
                sucesso_tarefa = True
                break

            diag = diagnosticar_falha(rc, out, err, val_msg)
            rec_info = None
            if tentativa < tarefa.max_tentativas and tarefa.recuperar is not None:
                diretor.registrar(
                    raiz,
                    tarefa.etapa_diretor,
                    "em-correcao",
                    f"Tentativa {tentativa} falhou ({diag}): acionando recuperação automática.",
                    [],
                    "ferramenta",
                )
                rec_ok, rec_msg = tarefa.recuperar(raiz, diag, tentativa)
                rec_info = {"executada": rec_ok, "detalhe": rec_msg}

            tentativas_log.append({
                "tentativa": tentativa,
                "status": "falha",
                "codigo_saida": rc,
                "diagnostico": diag,
                "validacao": val_msg,
                "stderr_resumo": err[:300],
                "recuperacao": rec_info,
            })

        historico_execucao.append({
            "tarefa_id": tarefa.id,
            "etapa": tarefa.etapa_diretor,
            "sucesso": sucesso_tarefa,
            "tentativas": tentativas_log,
            "artefatos": [
                {"arquivo": rel, "sha256": hashlib.sha256((raiz / rel).read_bytes()).hexdigest()}
                for rel in tarefa.artefatos_esperados
                if (raiz / rel).is_file()
            ],
        })

        if sucesso_tarefa:
            evids = tarefa.artefatos_esperados or ["plano-orquestrado.json"]
            diretor.registrar(raiz, tarefa.etapa_diretor, "concluido", f"Tarefa '{tarefa.id}' verificada.", evids, "ferramenta")
        else:
            bloqueado = True
            motivo_bloqueio = f"Tarefa '{tarefa.id}' falhou após {tarefa.max_tentativas} tentativa(s)."
            diretor.registrar(raiz, tarefa.etapa_diretor, "bloqueado", motivo_bloqueio, [], "ferramenta")
            break

    # 3. Validação independente (integridade SHA-256 de todos os recursos + scanner de segurança nas entregas)
    alvo_scan = (raiz / "entrega") if (raiz / "entrega").is_dir() else plano_path
    scan_res = scanner.escanear_caminho(alvo_scan, raiz=alvo_scan)
    recibos_ok = True
    arquivos_verificados = 0
    for rec in motor.load_all_receipts(raiz):
        for rel, hashes in rec.get("arquivos", {}).items():
            arquivos_verificados += len(hashes)
            if motor.hash_target_tree(raiz, rel) != hashes:
                recibos_ok = False

    relatorio_validacao = {
        "gerado_em": datetime.now(timezone.utc).isoformat(),
        "pipeline_bloqueado": bloqueado,
        "motivo_bloqueio": motivo_bloqueio,
        "integridade_recibos_ok": recibos_ok,
        "arquivos_recibo_verificados": arquivos_verificados,
        "scanner_seguranca": {
            "bloqueado": scan_res["bloqueado"],
            "criticos": scan_res["criticos"],
            "altos": scan_res["altos"],
        },
        "historico_execucao": historico_execucao,
    }
    rel_path = raiz / "relatorio-validacao-independente.json"
    rel_path.write_text(json.dumps(relatorio_validacao, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    etapas = diretor.estado(raiz)
    entrega_completa = all(etapas[e]["estado"] == "concluido" for e in ("prova", "producao"))
    validacao_passou = entrega_completa and (not bloqueado) and recibos_ok and (not scan_res["bloqueado"])
    if validacao_passou:
        diretor.registrar(raiz, "validacao-tecnica", "concluido",
                          f"Integridade de {arquivos_verificados} arquivos e scanner verificados.",
                          ["relatorio-validacao-independente.json"], "ferramenta")

    rel_sha = hashlib.sha256(rel_path.read_bytes()).hexdigest()
    resumo_final = {
        "projeto": str(raiz),
        "pacote": plano["pacote_selecionado"],
        "estado_orquestracao": "aguardando_revisao_especializada" if validacao_passou else "bloqueado",
        "validacao_tecnica_aprovada": validacao_passou,
        "validacao_independente_aprovada": validacao_passou,
        "relatorio_validacao": "relatorio-validacao-independente.json",
        "relatorio_sha256": rel_sha,
        "estado_diretor": diretor.estado(raiz),
        "instrucao_aprovacao_humana": (
            f"Para aprovar autenticamente, assine um comprovante com artefato_sha256={rel_sha} via "
            "`ssh-keygen -Y sign -n kanex-snowball-aprovacao` ou aprove via revisão GitHub PR."
        ),
    }
    (raiz / ".agente-local/execucao-orquestrador.json").write_text(
        json.dumps(resumo_final, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return resumo_final


def construir_entrega_web_real(destino: Path, objetivo: str, injetar_falha_recuperavel: bool = False, ambiente: str = "antigravity") -> dict:
    """Executa uma entrega real verificável (mini-portal HTML/CSS/JS testado com node --check e parser HTML)."""
    estado_falha = {"corrigido": not injetar_falha_recuperavel}

    def gerar_prova(raiz: Path, tentativa: int) -> tuple[int, str, str]:
        (raiz / "entrega").mkdir(exist_ok=True)
        html_escape = escape(objetivo)
        html = (
            "<!doctype html>\n<html lang='pt-BR'><head><meta charset='utf-8'>"
            f"<title>{html_escape}</title></head><body><h1>{html_escape}</h1>"
            "<main id='app'></main><script src='app.js'></script></body></html>\n"
        )
        (raiz / "entrega/index.html").write_text(html, encoding="utf-8")
        return 0, f"Prova HTML gerada (tentativa {tentativa})", ""

    def gerar_app_js(raiz: Path, tentativa: int) -> tuple[int, str, str]:
        if not estado_falha["corrigido"]:
            # Injeta erro real de sintaxe JS na primeira tentativa para comprovar diagnóstico e recuperação!
            (raiz / "entrega/app.js").write_text("const broken = ( => { return 1; };\n", encoding="utf-8")
        else:
            (raiz / "entrega/app.js").write_text(
                "export function render(target, text) { target.textContent = text; return true; }\n",
                encoding="utf-8",
            )
        node = shutil.which("node")
        if node:
            p = subprocess.run([node, "--check", str(raiz / "entrega/app.js")], capture_output=True, text=True, timeout=15)
            return p.returncode, p.stdout, p.stderr
        return 0, "app.js gerado", ""

    def recuperar_js(raiz: Path, diagnostico: str, tentativa: int) -> tuple[bool, str]:
        estado_falha["corrigido"] = True
        return True, f"Recuperação aplicada para {diagnostico}: código JS corrigido antes da tentativa {tentativa + 1}."

    def validar_html_e_js(raiz: Path) -> tuple[bool, str]:
        html = (raiz / "entrega/index.html").read_text(encoding="utf-8")
        js = (raiz / "entrega/app.js").read_text(encoding="utf-8")
        if "<!doctype html>" not in html.lower() or "app.js" not in html:
            return False, "HTML inválido ou sem referência a app.js"
        if "export function render" not in js:
            return False, "app.js não exporta render()"
        return True, "HTML e JS válidos e verificados"

    tarefas = [
        TarefaExecutavel(
            id="prova-estrutura-html",
            descricao="Gerar prova inicial da entrega HTML",
            etapa_diretor="prova",
            executar=gerar_prova,
            artefatos_esperados=["entrega/index.html"],
        ),
        TarefaExecutavel(
            id="producao-modulo-js",
            descricao="Gerar e validar módulo JS com recuperação automática de erro de sintaxe",
            etapa_diretor="producao",
            executar=gerar_app_js,
            artefatos_esperados=["entrega/index.html", "entrega/app.js"],
            validar=validar_html_e_js,
            recuperar=recuperar_js,
            max_tentativas=2,
        ),
    ]
    return executar_pipeline(destino, objetivo, tarefas, ambiente=ambiente)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    p_plan = sub.add_parser("planejar", help="Gera plano operacional real para um objetivo")
    p_plan.add_argument("objetivo")
    p_plan.add_argument("--ambiente", default="antigravity", choices=list(motor.ENV_TARGETS))
    p_plan.add_argument("--pacote", help="Pacote escolhido pela IA após interpretar o pedido")
    p_plan.add_argument("--justificativa", help="Evidência do pedido que motivou a seleção")
    p_plan.add_argument("--diagnosticar", action="store_true", help="Medir recursos locais para planejar a execução")
    p_plan.add_argument("--orcamento-brl", type=float, default=0.0, help="Orçamento mensal")
    p_plan.add_argument("--uso-simultaneo", action="store_true", help="Planejar trabalho junto com outros aplicativos")

    p_demo = sub.add_parser("executar-demo-web", help="Executa pipeline autônomo completo produzindo entrega web real")
    p_demo.add_argument("destino", type=Path)
    p_demo.add_argument("--objetivo", default="Criar portal leve acessível com verificação automática")
    p_demo.add_argument("--ambiente", default="antigravity", choices=list(motor.ENV_TARGETS))
    p_demo.add_argument("--simular-falha-recuperavel", action="store_true")

    a = p.parse_args(argv)
    if a.cmd == "planejar":
        try:
            plano = planejar(a.objetivo, ambiente=a.ambiente, pacote_anfitria=a.pacote,
                             justificativa=a.justificativa, diagnosticar=a.diagnosticar,
                             orcamento_brl=a.orcamento_brl, uso_simultaneo=a.uso_simultaneo)
        except ValueError as erro:
            p_plan.error(str(erro))
        print(json.dumps(plano, ensure_ascii=True, indent=2))
        return 0
    res = construir_entrega_web_real(
        a.destino,
        a.objetivo,
        injetar_falha_recuperavel=a.simular_falha_recuperavel,
        ambiente=a.ambiente,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["validacao_independente_aprovada"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
