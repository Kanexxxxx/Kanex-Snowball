#!/usr/bin/env python3
"""Painel local de tokens do Kanex Snowball.

Lê os registros que o Claude Code já grava no seu computador (~/.claude/projects/**/*.jsonl), soma tokens de
entrada, saída e cache por dia, modelo e sessão, estima quanto custaria pela API, conta ferramentas, servidores
MCP e skills usadas, e gera UMA página HTML com tudo e com recomendações.

Nada sai do seu computador: sem servidor, sem conta, sem envio. A página é um arquivo que você abre no navegador.

Uso:
    python ferramentas/painel-tokens/painel.py                 # últimos 30 dias, abre no navegador
    python ferramentas/painel-tokens/painel.py --dias 7
    python ferramentas/painel-tokens/painel.py --pasta /outro/lugar/.claude/projects --nao-abrir
    python ferramentas/painel-tokens/painel.py --json          # só os números, para outro programa
"""
from __future__ import annotations

import argparse
import json
import sys
import webbrowser
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TOKENS = ("entrada", "cache_escrita", "cache_leitura", "saida")


def carregar_precos(caminho: Path) -> dict:
    return json.loads(caminho.read_text(encoding="utf-8"))


def preco_do_modelo(precos: dict, modelo: str) -> tuple[dict, bool]:
    """Devolve (preço, conhecido). Aceita IDs com sufixo de data ou contexto, como claude-x-20250101 ou [1m]."""
    tabela = precos["modelos"]
    base = (modelo or "").split("[")[0]
    if base in tabela:
        return tabela[base], True
    for nome in sorted(tabela, key=len, reverse=True):
        if base.startswith(nome):
            return tabela[nome], True
    return tabela[precos["padrao"]], False


def custo(u: dict, p: dict) -> float:
    e = p["entrada"]
    return (u["entrada"] * e + u["cw5m"] * e * 1.25 + u["cw1h"] * e * 2 + u["cache_leitura"] * p["cache_leitura"]
            + u["saida"] * p["saida"]) / 1_000_000


def ler_registros(pastas: list[Path], desde: datetime) -> tuple[list[dict], dict]:
    """Uma entrada por resposta da IA (deduplicada pelo id da mensagem) e os pedidos da pessoa por sessão."""
    respostas: dict[str, dict] = {}
    pedidos: dict[str, int] = defaultdict(int)
    for pasta in pastas:
        if not pasta.is_dir():
            continue
        for arq in sorted(pasta.rglob("*.jsonl")):
            try:
                linhas = arq.open(encoding="utf-8", errors="replace")
            except OSError:
                continue
            with linhas:
                for linha in linhas:
                    try:
                        d = json.loads(linha)
                    except ValueError:
                        continue
                    ts_txt = d.get("timestamp")
                    if not ts_txt:
                        continue
                    try:
                        ts = datetime.fromisoformat(ts_txt.replace("Z", "+00:00"))
                    except ValueError:
                        continue
                    if ts < desde:
                        continue
                    sessao = d.get("sessionId") or arq.stem
                    if d.get("type") == "user":
                        c = (d.get("message") or {}).get("content")
                        if isinstance(c, str) or (isinstance(c, list) and any(b.get("type") == "text" for b in c if isinstance(b, dict))):
                            if not d.get("isMeta") and not d.get("isSidechain"):
                                pedidos[sessao] += 1
                        continue
                    if d.get("type") != "assistant":
                        continue
                    msg = d.get("message") or {}
                    usage = msg.get("usage") or {}
                    mid = msg.get("id") or d.get("uuid")
                    if not mid or not usage:
                        continue
                    r = respostas.setdefault(mid, {"ferramentas": []})
                    cc = usage.get("cache_creation") or {}
                    cw1h = int(cc.get("ephemeral_1h_input_tokens") or 0)
                    cw_total = int(usage.get("cache_creation_input_tokens") or 0)
                    r.update({
                        "ts": ts, "sessao": sessao, "modelo": msg.get("model") or "desconhecido",
                        "projeto": Path(d.get("cwd") or "?").name, "subagente": bool(d.get("isSidechain")),
                        "entrada": int(usage.get("input_tokens") or 0), "cache_leitura": int(usage.get("cache_read_input_tokens") or 0),
                        "cw1h": cw1h, "cw5m": max(cw_total - cw1h, 0), "saida": int(usage.get("output_tokens") or 0),
                        "pensamento": int((usage.get("output_tokens_details") or {}).get("thinking_tokens") or 0),
                    })
                    for b in msg.get("content") or []:
                        if isinstance(b, dict) and b.get("type") == "tool_use":
                            nome = b.get("name") or "?"
                            if nome == "Skill":
                                nome = "skill:" + str((b.get("input") or {}).get("skill") or "?")
                            r["ferramentas"].append(nome)
    return [r for r in respostas.values() if "ts" in r and r["modelo"] != "<synthetic>"], dict(pedidos)


def agregar(regs: list[dict], pedidos: dict, precos: dict, dias: int) -> dict:
    tot = defaultdict(float)
    por_dia: dict[str, dict] = defaultdict(lambda: defaultdict(float))
    por_hora = [0] * 24
    por_modelo: dict[str, dict] = defaultdict(lambda: defaultdict(float))
    sessoes: dict[str, dict] = {}
    ferr: dict[str, int] = defaultdict(int)
    mcp: dict[str, int] = defaultdict(int)
    skills: dict[str, int] = defaultdict(int)
    desconhecidos = set()

    for r in regs:
        p, ok = preco_do_modelo(precos, r["modelo"])
        if not ok:
            desconhecidos.add(r["modelo"])
        u = {"entrada": r["entrada"], "cw5m": r["cw5m"], "cw1h": r["cw1h"], "cache_leitura": r["cache_leitura"], "saida": r["saida"]}
        c = custo(u, p)
        cw = r["cw5m"] + r["cw1h"]
        contexto = r["entrada"] + cw + r["cache_leitura"]
        local = r["ts"].astimezone()
        dia = local.strftime("%Y-%m-%d")
        for alvo in (tot, por_dia[dia], por_modelo[r["modelo"]]):
            alvo["entrada"] += r["entrada"]; alvo["cache_escrita"] += cw; alvo["cache_leitura"] += r["cache_leitura"]
            alvo["saida"] += r["saida"]; alvo["custo"] += c; alvo["respostas"] += 1
        tot["pensamento"] += r["pensamento"]
        por_hora[local.hour] += r["entrada"] + cw + r["cache_leitura"] + r["saida"]
        s = sessoes.setdefault(r["sessao"], {"id": r["sessao"], "projeto": r["projeto"], "inicio": local, "fim": local,
                                             "custo": 0.0, "respostas": 0, "contexto_max": 0, "saida": 0, "modelos": set(), "subagentes": 0})
        s["inicio"] = min(s["inicio"], local); s["fim"] = max(s["fim"], local)
        s["custo"] += c; s["respostas"] += 1; s["saida"] += r["saida"]; s["modelos"].add(r["modelo"])
        s["contexto_max"] = max(s["contexto_max"], contexto)
        s["subagentes"] += int(r["subagente"])
        for f in r["ferramentas"]:
            if f.startswith("skill:"):
                skills[f[6:]] += 1
            elif f.startswith("mcp__"):
                mcp[f.split("__")[1] if f.count("__") >= 2 else f] += 1
            else:
                ferr[f] += 1

    lista_sessoes = []
    for s in sessoes.values():
        s["pedidos"] = pedidos.get(s["id"], 0)
        s["modelos"] = sorted(s["modelos"])
        s["minutos"] = round((s["fim"] - s["inicio"]).total_seconds() / 60)
        s["inicio"] = s["inicio"].strftime("%Y-%m-%d %H:%M"); s["fim"] = s["fim"].strftime("%Y-%m-%d %H:%M")
        s["custo"] = round(s["custo"], 4)
        lista_sessoes.append(s)
    lista_sessoes.sort(key=lambda s: s["custo"], reverse=True)

    hoje = datetime.now().astimezone().date()
    serie = []
    for i in range(dias - 1, -1, -1):
        d = (hoje - timedelta(days=i)).strftime("%Y-%m-%d")
        v = por_dia.get(d, {})
        serie.append({"dia": d, **{k: int(v.get(k, 0)) for k in TOKENS}, "custo": round(v.get("custo", 0), 4)})

    ordenar = lambda m: sorted(({"nome": k, "n": v} for k, v in m.items()), key=lambda x: -x["n"])
    dados = {
        "gerado_em": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M"),
        "dias": dias,
        "precos_conferidos_em": precos.get("conferido_em"),
        "totais": {k: (round(v, 4) if k == "custo" else int(v)) for k, v in tot.items()},
        "sessoes_total": len(lista_sessoes),
        "serie": serie,
        "por_hora": por_hora,
        "modelos": sorted(({"nome": k, **{kk: (round(vv, 4) if kk == "custo" else int(vv)) for kk, vv in v.items()}} for k, v in por_modelo.items()), key=lambda x: -x["custo"]),
        "sessoes": lista_sessoes[:15],
        "ferramentas": ordenar(ferr)[:15],
        "mcp": ordenar(mcp),
        "skills": ordenar(skills),
        "modelos_sem_preco": sorted(desconhecidos),
    }
    dados["recomendacoes"] = recomendar(dados, lista_sessoes)
    return dados


def recomendar(d: dict, sessoes: list[dict]) -> list[dict]:
    rec = []
    t = d["totais"]
    if not t:
        return [{"nivel": "info", "titulo": "Nenhum uso encontrado", "texto": "Não achei registros do Claude Code no período. Use --pasta se eles estiverem em outro lugar, ou aumente --dias."}]
    lido = t.get("entrada", 0) + t.get("cache_escrita", 0) + t.get("cache_leitura", 0)
    if lido:
        taxa = t.get("cache_leitura", 0) / lido
        if taxa < 0.6:
            rec.append({"nivel": "atencao", "titulo": f"Só {taxa:.0%} do contexto veio do cache",
                        "texto": "Cada vez que o cache se perde, o contexto inteiro é reprocessado. Evite pausas longas no meio de uma tarefa, não troque de modelo no meio da sessão e não edite o CLAUDE.md enquanto trabalha."})
        else:
            rec.append({"nivel": "bom", "titulo": f"{taxa:.0%} do contexto veio do cache", "texto": "O cache está funcionando: a maior parte do que a IA relê sai quase de graça."})
    gigantes = [s for s in sessoes if s["contexto_max"] > 300_000]
    if gigantes:
        rec.append({"nivel": "atencao", "titulo": f"{len(gigantes)} sessão(ões) passaram de 300 mil tokens de contexto",
                    "texto": "Contexto enorme deixa cada resposta mais cara e a IA mais distraída. Ao fechar uma etapa, atualize o PASSAGEM.md e comece uma conversa nova, ou use /compact."})
    longas = [s for s in sessoes if s["pedidos"] and s["respostas"] / max(s["pedidos"], 1) > 40]
    if longas:
        rec.append({"nivel": "info", "titulo": "Pedidos que viraram maratonas",
                    "texto": f"Em {len(longas)} sessão(ões), cada pedido seu gerou mais de 40 respostas da IA. Pedidos menores e mais específicos (uma entrega por vez) costumam sair mais baratos e mais certos."})
    if t.get("saida") and t.get("pensamento", 0) / t["saida"] > 0.6:
        rec.append({"nivel": "info", "titulo": "A maior parte da saída é raciocínio",
                    "texto": "Mais de 60% dos tokens de saída foram de pensamento. Para tarefas simples (renomear, formatar, perguntas rápidas), um nível de esforço menor resolve e gasta menos."})
    if d["mcp"]:
        rec.append({"nivel": "info", "titulo": "Servidores MCP em uso: " + ", ".join(m["nome"] for m in d["mcp"][:5]),
                    "texto": "Cada servidor MCP conectado acrescenta a descrição das ferramentas dele ao contexto. Desligue os que você não usa neste projeto."})
    caros = [m for m in d["modelos"] if m["custo"] > 0]
    if len(caros) > 1:
        topo = caros[0]
        rec.append({"nivel": "info", "titulo": f"{topo['nome']} respondeu por {topo['custo'] / max(t['custo'], 1e-9):.0%} do custo estimado",
                    "texto": "Se boa parte disso foram tarefas simples, um modelo menor dá conta delas. Guarde o modelo maior para planejar e revisar."})
    if d["modelos_sem_preco"]:
        rec.append({"nivel": "atencao", "titulo": "Modelo sem preço na tabela",
                    "texto": "Usei o preço padrão para: " + ", ".join(d["modelos_sem_preco"]) + ". Atualize ferramentas/painel-tokens/precos.json."})
    return rec


def gerar_html(dados: dict) -> str:
    modelo = (AQUI / "modelo.html").read_text(encoding="utf-8")
    bruto = json.dumps(dados, ensure_ascii=False, default=str).replace("</", "<\\/")
    return modelo.replace("/*__DADOS__*/null", bruto)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Painel local de tokens: nada sai do seu computador.")
    ap.add_argument("--pasta", action="append", type=Path, help="pasta com os .jsonl do Claude Code (pode repetir)")
    ap.add_argument("--dias", type=int, default=30)
    ap.add_argument("--saida", type=Path, default=Path.home() / ".kanex-snowball" / "painel-tokens.html")
    ap.add_argument("--precos", type=Path, default=AQUI / "precos.json")
    ap.add_argument("--json", action="store_true", help="imprime os números em JSON e não gera a página")
    ap.add_argument("--nao-abrir", action="store_true", help="não abre o navegador")
    a = ap.parse_args(argv)
    if not 1 <= a.dias <= 366:
        ap.error("--dias deve estar entre 1 e 366")

    pastas = a.pasta or [Path.home() / ".claude" / "projects"]
    desde = datetime.now(timezone.utc) - timedelta(days=a.dias)
    regs, pedidos = ler_registros(pastas, desde)
    dados = agregar(regs, pedidos, carregar_precos(a.precos), a.dias)

    if a.json:
        # ASCII puro: o terminal do Windows nem sempre usa UTF-8
        json.dump(dados, sys.stdout, ensure_ascii=True, indent=2, default=str)
        print()
        return 0
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    a.saida.write_text(gerar_html(dados), encoding="utf-8")
    t = dados["totais"]
    print(f"{len(regs)} respostas em {dados['sessoes_total']} sessões nos últimos {a.dias} dias. "
          f"Custo estimado pela API: US$ {t.get('custo', 0):.2f}")
    print(f"Painel: {a.saida}")
    if not a.nao_abrir:
        webbrowser.open(a.saida.resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
