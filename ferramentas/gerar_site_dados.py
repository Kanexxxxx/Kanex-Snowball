"""Gera os catálogos estruturados de site/data/*.json e espelha os instaladores limpos para GitHub Pages."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


def _git_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=KIT, text=True, timeout=10).strip()
    except Exception:
        return "local-uncommitted"


def _classificar_skill(nome: str, uso: str) -> str:
    # cada termo casa só no começo de palavra ("ui" não casa em "build", "art" não casa em "start")
    txt = f"{nome.replace('-', ' ')} {uso}".lower()
    regras = [
        ("Segurança & Licenças", r"seguranc|security|secure|vulnerab|licenc|license|auditoria|audit|privacid|privacy|pentest|threat|owasp|secret|malware|exploit|forens|compliance|semgrep|codeql|fuzz"),
        ("Jogos", r"jogo|game|godot|roblox|unity|unreal|mecanica|gameplay|level design"),
        ("Animação & 3D", r"blender|animac|animation|motion\b|rossark|hyperframes|3d|rig\b|sculpt|retopo|groom|uv\b|shader|texture|previs|three\.?js|webgl|remotion"),
        ("Produção Audiovisual", r"video|audio|voz|voice|speech|narrac|legend|subtitle|som\b|sound|music|musica|mixag|clipe|corte|quadrinho|faceless|thumbnail|youtube|tiktok|reels|transcri|podcast|elevenlabs"),
        ("Marketing & Negócios", r"marketing|loja|store|shop|ecommerce|crm|pagamento|payment|checkout|stripe|venda|sales|nicho|metrica|seo\b|ads\b|campanha|campaign|custo|orcamento|negocio|business|finance|invoice|pricing|copywrit|newsletter|social media|instagram|linkedin"),
        ("Design & UI/UX", r"design|ui\b|ux\b|interface|tipograf|typograph|fonts?\b|acessibil|accessib|a11y|carrossel|arte?\b|marca|brand|visual|gosto|taste|canvas|theme|figma|tailwind|css|colou?r|cores\b|layout|icons?\b|slide|presentation|apresenta"),
        ("Automação & IA", r"automac|automat|workflow|email|chatbot|llm|modelo|models?\b|gpu|nuvem|cloud|aws|azure|gcp|fila|queue|contexto|context|prompt|agent|agente|rag|embedding|obsidian|planilha|spreadsheet|excel|aprendizado|pesquisa|research|scrap|crawl|n8n|zapier"),
        ("Desenvolvimento & Web", r"site|web|vue|vite|nuxt|react|next\.?js|svelte|angular|api|rest\b|graphql|contrato|playwright|test|vitest|pytest|jest|frontend|backend|plugin|mcp|code|codigo|debug|refactor|typescript|javascript|python|golang|golang\b|rust|java|kotlin|swift|django|rails|laravel|spring|node|docker|kubernetes|database|banco|sql|mysql|sqlite|prisma|supabase|firebase|neon|postgres|mongo|redis|git|deploy|ci\b|devops|terraform|mobile|android|ios|flutter"),
    ]
    # o nome decide primeiro; a descrição (longa, cheia de palavras soltas) só desempata
    nome_txt = nome.replace("-", " ").lower()
    for alvo in (nome_txt, txt):
        for cat, pat in regras:
            if re.search(r"\b(?:" + pat + ")", alvo):
                return cat
    return "Produtividade & Métodos"


def _arquetipo_agente(nome: str, uso: str) -> dict:
    txt = f"{nome} {uso}".lower()
    if any(k in txt for k in ("seguranc", "auditor", "dependenc", "avaliador")):
        return {"arquetipo": "Segurança & Auditoria", "cor": "amber", "icone": "shield"}
    if any(k in txt for k in ("video", "humor", "roteir", "sincron", "continuidad", "edicao", "visual", "produtor", "faceless")):
        return {"arquetipo": "Produção & Direção Criativa", "cor": "cyan", "icone": "film"}
    if any(k in txt for k in ("site", "api", "automac", "jogo", "checkout", "modelo", "contexto", "recuperador")):
        return {"arquetipo": "Engenharia & Sistemas", "cor": "indigo", "icone": "cpu"}
    if any(k in txt for k in ("marketing", "publico", "psicolog", "nicho", "metrica", "plataforma", "post", "seo", "orcamento")):
        return {"arquetipo": "Estratégia & Público", "cor": "emerald", "icone": "compass"}
    return {"arquetipo": "Curadoria & Conhecimento", "cor": "sky", "icone": "sparkles"}


def _objetivo_pacote(slug: str) -> str:
    mapa = {
        "descoberta": "Explorar uma ideia vaga e definir a primeira prova verificável",
        "canal-dark": "Criar um canal faceless original com piloto validado em 3 camadas",
        "infantil-gratis": "Produzir animação infantil com orçamento zero e identidade visual própria",
        "sites": "Construir um site ou SaaS responsivo, acessível e testado em fluxo real",
        "apis": "Desenvolver APIs, contratos REST e pagamentos em ambiente sandbox",
        "jogos": "Prototipar um jogo com mecânica jogável, vitória, derrota e reinício",
        "jogos-producao": "Avançar produção solo de jogo mantendo escopo e progresso claros",
        "ia-local": "Rodar modelos de IA localmente adaptados à RAM/VRAM do seu PC",
        "ia-na-nuvem": "Executar fluxos pesados em GPU remota sob teto rígido de gastos",
        "governanca-snowball": "Avaliar contribuições comunitárias, segurança e curadoria coletiva",
        "marketing": "Estruturar posicionamento, pesquisa de público e campanhas sem clichês",
        "negocio-crm": "Organizar atendimento, CRM, ofertas e validação comercial",
        "automacoes": "Automatizar rotinas repetitivas com tratamento de erros e logs",
        "qa-completo": "Realizar revisão técnica, visual, sonora e de continuidade independente",
        "quadrinhos-dublados": "Adaptar quadrinhos com humor, limpeza visual, dublagem e QA 4K",
        "3d-blender": "Criar cenas, câmera, iluminação e provas de movimento no Blender",
        "projeto-geral": "Tirar qualquer ideia multidisciplinar do papel com clareza e método",
    }
    return mapa.get(slug, f"Conjunto focado em {slug.replace('-', ' ')}")


def gerar() -> dict:
    indice = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
    acervo_path = KIT / "recursos/acervo.json"
    if acervo_path.is_file():  # skills e especialistas trazidos em lote, fora do índice para ele continuar leve
        indice += json.loads(acervo_path.read_text(encoding="utf-8"))
    modelos_raw = json.loads((KIT / "models/catalogo.json").read_text(encoding="utf-8"))
    conhecimento = json.loads((KIT / "knowledge/indice.json").read_text(encoding="utf-8"))
    agentes_por_pacote = json.loads((KIT / "pacotes/agentes.json").read_text(encoding="utf-8"))
    atrib_path = KIT / "recursos/atribuicoes-skills.json"
    atribuicoes = {}
    if atrib_path.is_file():
        for row in json.loads(atrib_path.read_text(encoding="utf-8")):
            atribuicoes[row["nome"]] = row

    sha = _git_sha()
    agora = datetime.now(timezone.utc).isoformat()

    skills_out = []
    agentes_out = []
    ferramentas_out = []
    itens_combinados = []

    # Mapa reverso skill/agente -> pacotes
    pacotes_por_skill: dict[str, list[str]] = {}
    pacotes_por_agente: dict[str, list[str]] = {}
    pacotes_out = []

    for p_file in sorted((KIT / "pacotes").glob("*.txt")):
        slug = p_file.stem
        sks = [l.strip() for l in p_file.read_text(encoding="utf-8-sig").splitlines() if l.strip() and not l.lstrip().startswith("#")]
        ags = agentes_por_pacote.get(slug, [])
        for s in sks:
            pacotes_por_skill.setdefault(s, []).append(slug)
        for a in ags:
            pacotes_por_agente.setdefault(a, []).append(slug)
        pacotes_out.append(
            {
                "id": slug,
                "nome": slug.replace("-", " ").title(),
                "objetivo": _objetivo_pacote(slug),
                "skills": sks,
                "agentes": ags,
                "total_skills": len(sks),
                "total_agentes": len(ags),
                "comando_cli": f"snowball install pack {slug}",
                "comando_init": f"snowball init MeuProjeto --pack {slug}",
                "fonte": f"pacotes/{slug}.txt",
            }
        )

    trad_path = KIT / "recursos/traducoes-pt.json"
    traducoes = json.loads(trad_path.read_text(encoding="utf-8")) if trad_path.is_file() else {}

    for x in indice:
        cat = x.get("categoria", "")
        nome = x["nome"]
        uso = x.get("uso", "")
        # descrição em português quando a original veio em inglês; a original segue junto
        uso_en = x.get("uso_en", "")
        if not uso_en and nome in traducoes and not nome.startswith("_") and uso != traducoes[nome]:
            # índice ainda sem a tradução aplicada (ferramentas/aplicar_traducoes.py não rodou)
            uso_en, uso = uso, traducoes[nome]
        fonte = x.get("fonte", "")
        mat = x.get("nivel_maturidade")
        if mat is None:
            mat = 2 if cat in {"skill instalável", "agente por pacote"} else 1

        if cat == "skill instalável":
            meta_atrib = atribuicoes.get(nome, {})
            dom = _classificar_skill(nome, f"{uso} {uso_en}")
            sk_md = KIT / "skills" / nome / "SKILL.md"
            profundidade = sk_md.stat().st_size if sk_md.is_file() else 0
            rec = {
                "nome": nome,
                "categoria_dominio": dom,
                "uso": uso,
                "origem": meta_atrib.get("fonte") or x.get("origem") or "Kanex Snowball",
                "licenca": meta_atrib.get("licenca") or x.get("licenca") or "MIT",
                "compatibilidade": meta_atrib.get("compatibilidade") or "Claude Code, Antigravity, Codex, Gemini (SKILL.md)",
                "validacao": x.get("validacao", "Distribuída na biblioteca oficial"),
                "maturidade": mat,
                "profundidade_bytes": profundidade,
                "pacotes": pacotes_por_skill.get(nome, []),
                "fonte": fonte,
                "comando_cli": f"snowball install skill {nome}",
            }
            if uso_en:
                rec["uso_en"] = uso_en
            skills_out.append(rec)
            itens_combinados.append({
                "nome": nome, "tipo": "skill", "categoria": dom, "uso": uso,
                "fonte": fonte, "maturidade": mat, "comando": rec["comando_cli"],
            })
        elif cat == "agente por pacote":
            arq = _arquetipo_agente(nome, uso)
            ag_md = KIT / "recursos/agentes" / f"{nome}.md"
            tools_decl = []
            if ag_md.is_file():
                m_tools = re.search(r"^tools:\s*(.+)$", ag_md.read_text(encoding="utf-8-sig"), re.M)
                if m_tools:
                    tools_decl = [t.strip() for t in m_tools.group(1).split(",") if t.strip()]
            rec = {
                "nome": nome,
                "arquetipo": arq["arquetipo"],
                "cor": arq["cor"],
                "icone": arq["icone"],
                "uso": uso,
                "ferramentas": tools_decl,
                "pacotes": pacotes_por_agente.get(nome, []),
                "compatibilidade": "Claude (.claude/agents), Antigravity/Codex (.agents/agents) e protocolo portátil",
                "limitacoes": "Especialista é um papel orientador de IA; nunca substitui validação técnica por código nem decisão humana.",
                "maturidade": mat,
                "fonte": fonte,
                "comando_cli": f"snowball install agent {nome}",
            }
            agentes_out.append(rec)
            itens_combinados.append({
                "nome": nome, "tipo": "agente", "categoria": arq["arquetipo"], "uso": uso,
                "fonte": fonte, "maturidade": mat, "comando": rec["comando_cli"],
            })
        else:
            rec = {
                "nome": nome,
                "categoria": cat,
                "uso": uso,
                "fonte": fonte,
                "validacao": x.get("validacao", "Referência externa — conferir termos na origem."),
                "maturidade": mat,
                "comando_cli": f'snowball search "{nome}"',
            }
            ferramentas_out.append(rec)
            itens_combinados.append({
                "nome": nome, "tipo": "ferramenta", "categoria": cat, "uso": uso,
                "fonte": fonte, "maturidade": mat, "comando": rec["comando_cli"],
            })

    modelos_list = modelos_raw.get("modelos", [])
    for m in modelos_list:
        itens_combinados.append({
            "nome": m["nome"],
            "tipo": "modelo",
            "categoria": f"modelo IA · {m['categoria']}",
            "uso": f"{m['tipo_execucao']} | VRAM min: {m['vram_min_gb']} GB | Pesos: {m['licenca_pesos']}. {m['limitacoes']}",
            "fonte": m["fonte_oficial"],
            "maturidade": m.get("nivel_maturidade", 1),
            "comando": m.get("comando_referencia", ""),
        })

    for k in conhecimento:
        itens_combinados.append({
            "nome": k["titulo"],
            "tipo": "conhecimento",
            "categoria": f"conhecimento · {k['dominio']}",
            "uso": k["resumo"],
            "fonte": k["arquivo"],
            "maturidade": 4 if k.get("estado_validacao") == "validado" else 2,
            "comando": f"# Camada {k['camada']} · {k['id']}",
        })

    # famílias: skills de fontes diferentes com o mesmo propósito; o portal mostra a recomendada
    # e guarda as outras atrás dela ("Outras versões")
    fam_path = KIT / "recursos/familias.json"
    if fam_path.is_file():
        por_nome = {s["nome"]: s for s in skills_out}
        for f in json.loads(fam_path.read_text(encoding="utf-8")).get("familias", []):
            if f["recomendada"] not in por_nome:
                continue
            por_nome[f["recomendada"]]["familia"] = f["nome"]
            por_nome[f["recomendada"]]["outras_versoes"] = [a for a in f["alternativas"] if a in por_nome]
            for a in f["alternativas"]:
                if a in por_nome:
                    por_nome[a]["familia"] = f["nome"]
                    por_nome[a]["versao_de"] = f["recomendada"]

    totais = {
        "skills": len(skills_out),
        "agentes": len(agentes_out),
        "modelos": len(modelos_list),
        "ferramentas": len(ferramentas_out),
        "conhecimentos": len(conhecimento),
        "pacotes": len(pacotes_out),
    }

    data_dir = KIT / "site" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    meta = {"gerado_em": agora, "revisao_git": sha, "totais": totais}

    (data_dir / "catalogo.json").write_text(
        json.dumps({**meta, "pacotes": [p["id"] for p in pacotes_out], "itens": itens_combinados}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (data_dir / "skills.json").write_text(json.dumps({**meta, "skills": skills_out}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (data_dir / "agentes.json").write_text(json.dumps({**meta, "agentes": agentes_out}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (data_dir / "modelos.json").write_text(json.dumps({**meta, "modelos": modelos_list}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (data_dir / "pacotes.json").write_text(json.dumps({**meta, "pacotes": pacotes_out}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (data_dir / "ferramentas.json").write_text(json.dumps({**meta, "ferramentas": ferramentas_out}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (data_dir / "conhecimento.json").write_text(json.dumps({**meta, "conhecimentos": conhecimento}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Espelha slot da logo oficial na raiz de site/ para GitHub Pages.
    # Instaladores são distribuídos exclusivamente via GitHub / Releases (independentes do Pages).
    logo_slot = KIT / "assets" / "brand" / "logo-fundador-slot.svg"
    if logo_slot.is_file():
        shutil.copy2(logo_slot, KIT / "site" / "logo-fundador-slot.svg")

    return totais


if __name__ == "__main__":
    print(json.dumps(gerar(), ensure_ascii=False, indent=2))
