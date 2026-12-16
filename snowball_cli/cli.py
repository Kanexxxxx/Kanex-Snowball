"""Ponto de entrada unificado da CLI `snowball` em Python 3.9+ (100% paridade com Go e Node.js)."""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from snowball_cli import motor


def _build_source(args: argparse.Namespace) -> motor.Source:
    auto_local: Path | None = None
    if args.fonte_local:
        auto_local = Path(args.fonte_local)
    elif not args.revisao and (KIT / "recursos/indice.json").is_file() and (KIT / "pacotes/descoberta.txt").is_file():
        auto_local = KIT
    return motor.Source(
        local_root=auto_local,
        cache_dir=Path(args.cache) if args.cache else None,
        revision=args.revisao or "",
        offline=bool(args.offline),
    )


def _cmd_doctor(src: motor.Source) -> int:
    tools = ["git", "python", "python3", "py", "node", "ffmpeg", "ffprobe", "blender", "ollama", "claude", "codex", "antigravity", "gemini", "gh", "ssh-keygen"]
    out = {
        "cli": "snowball-python",
        "versao": motor.VERSION,
        "runtime": f"Python {platform.python_version()}",
        "sistema": platform.system().lower(),
        "arquitetura": platform.machine(),
        "cpu_logicas": os.cpu_count() or 1,
        "cache_dir": str(src.cache_dir),
        "ferramentas": {t: bool(shutil.which(t)) for t in tools},
        "aviso": "Detecção de executáveis no PATH não comprova integração nativa de cada assistente.",
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def _cmd_search(src: motor.Source, query: str, limite: int) -> int:
    base = motor.tokenize(query)
    try:  # pontos de partida em linguagem do dia a dia; revisões antigas não têm o arquivo
        intencoes = motor.intencoes_da_busca(query, json.loads(src.read_file("recursos/intencoes.json").decode("utf-8")))
    except Exception:
        intencoes = []
    if not base and not intencoes:
        raise ValueError("Informe ao menos uma palavra significativa para buscar.")
    syns = motor.expand_synonyms(base)
    for it in intencoes:
        syns += [motor.fold_ascii(t) for t in it.get("buscar", []) if motor.fold_ascii(t) not in syns]
    rebaixar = [r for it in intencoes for r in it.get("rebaixar", [])]
    rev = src.resolve_revision()
    items = json.loads(src.read_file("recursos/indice.json").decode("utf-8"))
    for extra in ("recursos/catalogo-externo.json", "recursos/acervo.json"):
        try:  # catálogo de terceiros e acervo: opcionais, revisões antigas não têm os arquivos
            items += json.loads(src.read_file(extra).decode("utf-8"))
        except Exception:
            pass
    hits = []
    for it in items:
        sc = motor.pontuar(base, syns, rebaixar, it.get("nome", ""), it.get("categoria", ""), it.get("uso", ""))
        if it.get("referencia"):
            sc *= 0.6
        if sc > 0:
            hits.append((sc + float(it.get("nivel_maturidade", 0)) * 0.1, it["nome"], it))
    hits.sort(key=lambda r: (-r[0], r[1]))
    try:  # famílias de skills com o mesmo propósito; revisões antigas não têm o arquivo
        familias = json.loads(src.read_file("recursos/familias.json").decode("utf-8")).get("familias", [])
    except Exception:
        familias = []
    hits, outras = motor.agrupar_familias(hits, familias, {it.get("nome"): it for it in items})
    for it in intencoes[:2]:
        print(f"Ponto de partida: {it['titulo']}\n  Guia: {motor.URL_REPOSITORIO}{it['guia']}")
    print(f"Resultados ({rev[:12]}): {len(hits)} correspondência(s)")
    for _, _, it in hits[:limite]:
        print(f"- {it['nome']} [{it['categoria']} · N{it.get('nivel_maturidade', 0)}]\n  {it.get('uso', '')}\n  Fonte: {it.get('fonte', '')}")
        if it.get("instalar"):
            print(f"  Instalar: {it['instalar']}")
        if outras.get(it["nome"]):
            print(f"  Outras versões: {', '.join(outras[it['nome']])}")
    return 0


def _cmd_verify(pasta: Path) -> int:
    abs_dir = Path(os.path.abspath(pasta))
    env_err = ""
    ambiente = ""
    try:
        ambiente = motor.read_project_env(abs_dir)
    except ValueError as err:
        env_err = str(err)

    def ok_file(rel: str) -> bool:
        full = abs_dir.joinpath(*rel.split("/"))
        return full.is_file() and not full.is_symlink()

    checks = {
        "marcador_projeto": ok_file(".projeto-diretor"),
        "projeto_json": ok_file("projeto.json"),
        "ativacao_json": ok_file(".agente-local/ativacao.json"),
        "passagem_md": ok_file("PASSAGEM.md"),
    }
    modificados: list[str] = []
    ausentes: list[str] = []
    invalidos: list[str] = []
    total_arq = 0
    if not env_err:
        try:
            latest: dict[str, dict[str, str]] = {}
            for r in motor.load_all_receipts(abs_dir):
                for rel, hashes in r.get("arquivos", {}).items():
                    latest[rel] = hashes
            for rel, expected in latest.items():
                if not motor.is_allowed_adapter_dir(rel):
                    invalidos.append(rel)
                    continue
                try:
                    cur = motor.hash_target_tree(abs_dir, rel)
                    total_arq += len(expected)
                    if cur != expected:
                        modificados.append(rel)
                except FileNotFoundError:
                    ausentes.append(rel)
                except (OSError, ValueError) as err:
                    invalidos.append(f"{rel}: {err}")
        except (OSError, ValueError) as err:
            invalidos.append(str(err))
    integro = not env_err and all(checks.values()) and not modificados and not ausentes and not invalidos
    print(json.dumps({
        "projeto": str(abs_dir), "ambiente": ambiente, "integro": integro, "verificacoes": checks,
        "total_arquivos_verificados": total_arq, "modificados": modificados, "ausentes": ausentes, "invalidos": invalidos,
    }, ensure_ascii=False, indent=2))
    return 0 if integro else 2


def main(argv: list[str] | None = None) -> int:
    # Permite flags globais antes ou depois do subcomando
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--cache", help="Diretório de cache verificado")
    common.add_argument("--revisao", help="Fixa SHA Git de 40 caracteres")
    common.add_argument("--fonte-local", dest="fonte_local", help="Usa cópia local da biblioteca")
    common.add_argument("--offline", action="store_true", help="Não acessa rede; usa apenas cache/fonte local")

    p = argparse.ArgumentParser(
        prog="snowball",
        parents=[common],
        description="Kanex Snowball — CLI universal unificada (Go, Node.js, Python).",
    )
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("version", parents=[common], help="Exibe versão da CLI")
    sub.add_parser("doctor", parents=[common], help="Diagnóstico de ambiente e ferramentas")

    p_init = sub.add_parser("init", parents=[common], help="Cria projeto e materializa skills/especialistas")
    p_init.add_argument("pasta", nargs="?", default=None)
    p_init.add_argument("--pasta", dest="pasta_flag", default=None,
                        help="caminho completo da pasta do projeto que será criada (não a pasta-mãe)")
    p_init.add_argument("--pack", "--pacote", dest="pack", default="descoberta")
    p_init.add_argument("--tipo", choices=["geral", "canal", "jogo"], default="geral")
    p_init.add_argument("--ambiente", choices=list(motor.ENV_TARGETS), default=None,
                        help="onde a IA lê as skills (padrão: claude); use portatil para qualquer outra IA")
    p_init.add_argument("--existente", action="store_true")
    p_init.add_argument("--simular", action="store_true")

    p_search = sub.add_parser("search", parents=[common], help="Busca inteligente na biblioteca")
    p_search.add_argument("termo", nargs="+")
    p_search.add_argument("--limite", type=int, default=10)

    p_info = sub.add_parser("info", parents=[common], help="Detalhes de skill, especialista ou pacote")
    p_info.add_argument("recurso")

    p_list = sub.add_parser("list", parents=[common], help="Lista skills, agents, models ou packs")
    p_list.add_argument("grupo", nargs="?", default="packs", choices=["skills", "agents", "models", "packs"])

    p_inst = sub.add_parser("install", parents=[common], help="Instala skill, agent ou pack completo")
    p_inst.add_argument("tipo", choices=["skill", "agent", "pack"])
    p_inst.add_argument("nome")
    p_inst.add_argument("--projeto", default=".")
    p_inst.add_argument("--simular", action="store_true")

    p_rm = sub.add_parser("remove", parents=[common], help="Remove skill ou especialista com proteção de edições locais")
    p_rm.add_argument("tipo", choices=["skill", "agent"])
    p_rm.add_argument("nome")
    p_rm.add_argument("--projeto", default=".")
    p_rm.add_argument("--forcar", action="store_true")
    p_rm.add_argument("--simular", action="store_true")

    p_rev = sub.add_parser("revert", parents=[common], help="Reverte recibo de instalação preservando edições locais")
    p_rev.add_argument("recibo")
    p_rev.add_argument("--projeto", default=".")
    p_rev.add_argument("--simular", action="store_true")

    p_upd = sub.add_parser("update", parents=[common], help="Atualiza índice em cache e recursos intactos do projeto")
    p_upd.add_argument("--projeto", default=".")
    p_upd.add_argument("--simular", action="store_true")
    p_upd.add_argument("--aplicar", action="store_true")

    p_ver = sub.add_parser("verify", parents=[common], help="Verifica integridade SHA-256 de todos os arquivos instalados")
    p_ver.add_argument("pasta", nargs="?", default=".")
    p_ver.add_argument("--projeto", dest="projeto_flag", default=None)

    p_st = sub.add_parser("status", parents=[common], help="Estado do projeto")
    p_st.add_argument("pasta", nargs="?", default=".")
    p_res = sub.add_parser("resume", parents=[common], help="Retoma projeto lendo PASSAGEM.md")
    p_res.add_argument("pasta", nargs="?", default=".")

    p_cache = sub.add_parser("cache", parents=[common], help="Inspeciona ou limpa o cache local")
    p_cache.add_argument("acao", nargs="?", default="status", choices=["status", "clear"])

    sub.add_parser("contribute", parents=[common], help="Orienta contribuição voluntária")
    sub.add_parser("help", parents=[common], help="Mostra ajuda completa")

    a = p.parse_args(argv)
    if not a.cmd or a.cmd == "help":
        p.print_help()
        return 0

    try:
        src = _build_source(a)
        if a.cmd == "version":
            print(f"kanex-snowball {motor.VERSION} (python {platform.python_version()} {platform.system().lower()}/{platform.machine()})")
            return 0
        if a.cmd == "doctor":
            return _cmd_doctor(src)
        if a.cmd == "search":
            return _cmd_search(src, " ".join(a.termo), max(1, min(50, a.limite)))
        if a.cmd == "list":
            if a.grupo == "packs":
                for f in src.list_prefix("pacotes/"):
                    if f.endswith(".txt"):
                        print(f[len("pacotes/"):-4])
            elif a.grupo in {"skills", "agents"}:
                want = "skill instalável" if a.grupo == "skills" else "agente por pacote"
                for it in json.loads(src.read_file("recursos/indice.json").decode("utf-8")):
                    if it.get("categoria") == want:
                        print(it["nome"])
            else:
                doc = json.loads(src.read_file("models/catalogo.json").decode("utf-8"))
                for m in doc.get("modelos", []):
                    print(f"{m['id']} | {m['nome']} | {m['tipo_execucao']}")
            return 0
        if a.cmd == "info":
            try:
                sk, ag = motor.resolve_pack_members(src, a.recurso)
                print(json.dumps({"tipo": "pacote", "nome": a.recurso, "skills": sk, "agentes": ag}, ensure_ascii=False, indent=2))
                return 0
            except ValueError:
                pass
            for it in json.loads(src.read_file("recursos/indice.json").decode("utf-8")):
                if it["nome"].casefold() == a.recurso.casefold():
                    print(json.dumps(it, ensure_ascii=False, indent=2))
                    return 0
            raise ValueError(f"Recurso não encontrado: {a.recurso}")
        if a.cmd == "init":
            alvo = Path(a.pasta_flag or a.pasta or "MeuProjeto")
            motor.init_project(src, alvo, pack=a.pack, tipo=a.tipo, ambiente=a.ambiente or "claude",
                               existente=a.existente, simular=a.simular)
            if not a.ambiente and not a.simular:
                print("Preparado para Claude Code, o padrão. Usa Codex, Gemini CLI, Antigravity ou outra IA? "
                      "Crie de novo com --ambiente codex, gemini, antigravity ou portatil.")
            return 0
        if a.cmd == "install":
            proj = Path(a.projeto).resolve()
            amb = motor.read_project_env(proj)
            rec, count = motor.materialize_resources(src, proj, amb, a.tipo, a.nome, simular=a.simular)
            if not a.simular and count > 0:
                print(f"Recibo: {rec['id']}")
            return 0
        if a.cmd == "remove":
            if not motor.RE_NOME.fullmatch(a.nome):
                raise ValueError(f"Nome inválido: {a.nome}")
            proj = Path(a.projeto).resolve()
            amb = motor.read_project_env(proj)
            sk_dir, ag_dir, _, ag_ext = motor.ENV_TARGETS[amb]
            rel = f"{sk_dir}/{a.nome}" if a.tipo == "skill" else f"{ag_dir}/{a.nome}{ag_ext}"
            target = proj.joinpath(*rel.split("/"))
            motor.reject_symlink_chain(proj, target)
            if not target.exists():
                raise ValueError(f"Recurso não instalado: {rel}")
            receipts = motor.load_all_receipts(proj)
            expected = None
            for r in receipts:
                if rel in r.get("arquivos", {}):
                    expected = r["arquivos"][rel]
            if expected is not None and not a.forcar:
                if motor.hash_target_tree(proj, rel) != expected:
                    print(f"Preservado por ter alterações locais: {rel} (use --forcar para remover mesmo assim)")
                    return 2
            if a.simular:
                print(f"Removeria: {rel}")
                return 0
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
            for r in receipts:
                if rel in r.get("arquivos", {}):
                    del r["arquivos"][rel]
                    rec_path = proj / ".agente-local" / "instalacoes" / f"{r['id']}.json"
                    motor.write_file_atomic(rec_path, (json.dumps(r, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
            print(f"Removido: {rel}")
            return 0
        if a.cmd == "revert":
            if not motor.RE_HEX32.fullmatch(a.recibo):
                raise ValueError("Identificador de recibo inválido (esperado 32 dígitos hex).")
            proj = Path(a.projeto).resolve()
            motor.read_project_env(proj)
            rec_path = proj / ".agente-local" / "instalacoes" / f"{a.recibo}.json"
            motor.reject_symlink_chain(proj, rec_path)
            if not rec_path.is_file():
                raise ValueError(f"Recibo não encontrado: {a.recibo}")
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
            for rel in sorted(list(rec.get("arquivos", {}))):
                if not motor.is_allowed_adapter_dir(rel):
                    raise ValueError(f"Recibo contém caminho fora dos diretórios permitidos: {rel}")
                target = proj.joinpath(*rel.split("/"))
                motor.reject_symlink_chain(proj, target)
                if target.exists():
                    if motor.hash_target_tree(proj, rel) != rec["arquivos"][rel]:
                        print(f"Preservado por ter alterações locais: {rel}")
                        continue
                    if a.simular:
                        print(f"Removeria: {rel}")
                        continue
                    if target.is_dir():
                        shutil.rmtree(target)
                    else:
                        target.unlink()
                    print(f"Removido: {rel}")
                if not a.simular:
                    del rec["arquivos"][rel]
                    motor.write_file_atomic(rec_path, (json.dumps(rec, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
            return 0
        if a.cmd == "update":
            if not src.offline and not src.local_root and not src.revision:
                (src.cache_dir / "head.json").unlink(missing_ok=True)
            rev = src.resolve_revision()
            proj = Path(a.projeto).resolve()
            try:
                amb = motor.read_project_env(proj)
            except ValueError:
                src.read_file("recursos/indice.json")
                print(f"Índice em cache atualizado para revisão {rev[:12]}")
                return 0
            sk_dir, ag_dir, _, ag_ext = motor.ENV_TARGETS[amb]
            latest: dict[str, dict[str, str]] = {}
            for r in motor.load_all_receipts(proj):
                for rel, hashes in r.get("arquivos", {}).items():
                    latest[rel] = hashes
            atualizados = 0
            report = []
            for rel in sorted(latest):
                expected = latest[rel]
                try:
                    cur = motor.hash_target_tree(proj, rel)
                except FileNotFoundError:
                    report.append({"recurso": rel, "status": "ausente"})
                    continue
                if cur != expected:
                    report.append({"recurso": rel, "status": "modificado_localmente_preservado"})
                    continue
                if rel.startswith(f"{sk_dir}/"):
                    kind, name = "skill", rel[len(sk_dir) + 1:]
                elif rel.startswith(f"{ag_dir}/"):
                    kind, name = "agent", rel[len(ag_dir) + 1: -len(ag_ext)]
                else:
                    continue
                try:
                    if kind == "skill":
                        remote_hashes = {f: motor.sha256_bytes(b) for f, b in motor.collect_skill_files(src, name).items()}
                    else:
                        body, _ = motor.collect_agent_file(src, name, amb)
                        remote_hashes = {".": motor.sha256_bytes(body)}
                except ValueError:
                    report.append({"recurso": rel, "status": "indisponivel_na_origem"})
                    continue
                if cur == remote_hashes:
                    report.append({"recurso": rel, "status": "atualizado"})
                    continue
                if a.aplicar:
                    _, n = motor.materialize_resources(src, proj, amb, kind, name, force_overwrite=True)
                    atualizados += n
                    report.append({"recurso": rel, "status": "atualizado_agora"})
                else:
                    report.append({"recurso": rel, "status": "atualizacao_disponivel"})
            print(json.dumps({"revisao_alvo": rev, "aplicado": a.aplicar, "atualizados": atualizados, "recursos": report}, ensure_ascii=False, indent=2))
            return 0
        if a.cmd == "verify":
            return _cmd_verify(Path(a.projeto_flag or a.pasta))
        if a.cmd in {"status", "resume"}:
            raiz = Path(a.pasta).resolve()
            try:
                motor.read_project_env(raiz)
            except ValueError:
                print("Nenhum projeto Kanex Snowball nesta pasta. Use 'snowball init' ou o modo chat sem pasta.")
                return 0
            ativ = raiz / ".agente-local/ativacao.json"
            if ativ.is_file():
                print(ativ.read_text(encoding="utf-8"))
            if a.cmd == "resume" and (raiz / "PASSAGEM.md").is_file():
                print((raiz / "PASSAGEM.md").read_text(encoding="utf-8"))
            return 0
        if a.cmd == "cache":
            if a.acao == "clear":
                shutil.rmtree(src.cache_dir, ignore_errors=True)
                print(f"Cache limpo: {src.cache_dir}")
            else:
                files = [p for p in src.cache_dir.rglob("*") if p.is_file()] if src.cache_dir.is_dir() else []
                total_bytes = sum(p.stat().st_size for p in files)
                print(json.dumps({"cache_dir": str(src.cache_dir), "arquivos": len(files), "bytes": total_bytes}, ensure_ascii=False, indent=2))
            return 0
        if a.cmd == "contribute":
            print("Contribuição voluntária (sem exigir Git): https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml")
            return 0
    except (OSError, ValueError) as err:
        print(f"Erro: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
