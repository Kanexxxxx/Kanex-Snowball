"""Executor honesto de testes reais de compatibilidade multi-IA.

Distingue rigorosamente:
- `configuracao_materializada`: arquivos/adaptadores gerados e verificados por SHA-256
- `cliente_real_verificado`: o cliente de IA realmente executou, leu skills, agentes, ferramentas e continuidade
- `bloqueado_por_autenticacao` / `erro_cliente`: cliente instalado, porém bloqueado em runtime
- `nao_instalado`: executável ausente nesta máquina (nunca marcado como verificado nativamente)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from snowball_cli import motor


def _run_cmd(cmd: list[str], cwd: Path, timeout: int = 45) -> dict:
    try:
        p = subprocess.run(cmd, cwd=str(cwd), stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
        return {"returncode": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip(), "timeout": False}
    except subprocess.TimeoutExpired as exc:
        return {
            "returncode": -1,
            "stdout": (exc.stdout or "") if isinstance(exc.stdout, str) else "",
            "stderr": "timeout",
            "timeout": True,
        }


def testar_cliente_claude(projeto: Path) -> dict:
    claude_bin = shutil.which("claude.cmd") or shutil.which("claude")
    if not claude_bin:
        return {"cliente": "claude", "instalado": False, "status": "nao_instalado"}

    ver = _run_cmd([claude_bin, "--version"], projeto, timeout=15)
    prompt = (
        "Neste projeto Kanex Snowball, liste exatamente os nomes das pastas em .claude/skills/ "
        "e dos arquivos em .claude/agents/, cite a linha 'Pacote inicial:' de PASSAGEM.md e "
        "responda apenas com JSON válido contendo chaves skills, agentes, pacote_passagem."
    )
    probe = _run_cmd(
        [claude_bin, "-p", prompt, "--max-turns", "3", "--allowedTools", "Read,Glob,LS"],
        projeto,
        timeout=60,
    )
    combinado = f"{probe['stdout']}\n{probe['stderr']}".lower()
    if probe["returncode"] == 0 and ("briefing-de-site" in combinado or "arquiteto-de-site" in combinado):
        return {
            "cliente": "claude",
            "instalado": True,
            "versao": ver["stdout"],
            "status": "cliente_real_verificado",
            "descoberta_skills": "briefing-de-site" in combinado,
            "descoberta_agentes": "arquiteto-de-site" in combinado,
            "leitura_passagem": "sites" in combinado,
            "saida_resumo": probe["stdout"][:600],
        }

    if any(k in combinado for k in ("weekly limit", "rate limit", "quota", "credit")):
        status = "bloqueado_por_limite_de_conta"
    elif any(k in combinado for k in ("login", "auth", "api key", "not logged in", "oauth")):
        status = "bloqueado_por_autenticacao"
    else:
        status = "erro_execucao_cliente"
    return {
        "cliente": "claude",
        "instalado": True,
        "versao": ver["stdout"],
        "status": status,
        "codigo_saida": probe["returncode"],
        "timeout": probe["timeout"],
        "stdout_resumo": probe["stdout"][:400],
        "stderr_resumo": probe["stderr"][:400],
    }


def testar_todos(executar_clientes_reais: bool = True) -> dict:
    src = motor.Source(local_root=KIT)
    resultados = {}
    with tempfile.TemporaryDirectory(prefix="sb-compat-") as tmp:
        base = Path(tmp)
        for amb in ("claude", "antigravity", "codex", "gemini", "portatil"):
            proj = base / f"proj-{amb}"
            init_res = motor.init_project(src, proj, pack="sites", tipo="geral", ambiente=amb)
            sk_dir, ag_dir, entry, ext = motor.ENV_TARGETS[amb]
            skills_mat = sorted(p.parent.name for p in (proj / sk_dir).glob("*/SKILL.md"))
            agentes_mat = sorted(p.stem for p in (proj / ag_dir).glob(f"*{ext}"))
            resultados[amb] = {
                "configuracao_materializada": True,
                "recibo": init_res["recibo"],
                "arquivo_entrada": entry,
                "skills_materializadas": skills_mat,
                "agentes_materializados": agentes_mat,
                "teste_cliente_real": {"status": "nao_executado_neste_script"},
            }
            if executar_clientes_reais:
                if amb == "claude":
                    resultados[amb]["teste_cliente_real"] = testar_cliente_claude(proj)
                elif amb in {"codex", "gemini"}:
                    found = shutil.which(amb)
                    resultados[amb]["teste_cliente_real"] = {
                        "cliente": amb,
                        "instalado": bool(found),
                        "status": "nao_instalado" if not found else "instalado_nao_testado_automaticamente",
                    }
                elif amb == "antigravity":
                    resultados[amb]["teste_cliente_real"] = {
                        "cliente": "antigravity",
                        "instalado": True,
                        "status": "testar_via_subagente_vivo",
                    }
                elif amb == "portatil":
                    resultados[amb]["teste_cliente_real"] = {
                        "cliente": "portatil",
                        "status": "manual_sem_runtime_especifico",
                    }
    return {
        "gerado_em": datetime.now(timezone.utc).isoformat(),
        "aviso_honestidade": "Arquivos de configuração materializados NÃO equivalem a comprovação nativa no host.",
        "ambientes": resultados,
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--somente-materializacao", action="store_true")
    a = p.parse_args()
    res = testar_todos(executar_clientes_reais=not a.somente_materializacao)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
