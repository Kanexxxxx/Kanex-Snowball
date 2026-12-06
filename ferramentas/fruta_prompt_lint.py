#!/usr/bin/env python3
"""
fruta_prompt_lint.py - Confere prompts de ANIMACAO do Grok antes de gastar credito.

  python fruta_prompt_lint.py prompts_animacao.txt --nomes "Max,Lara,Ben,Nina" [--duracao 10] [--idioma pt]
         [--ficha fichas.json]

v003 (20/11/2026): aceita prompt em PT-BR ou no formato das lives (instrucao em ingles + fala em PT-BR);
  a duracao de cada cena sai do titulo "CENA 01 (6 s)" (--duracao vale so quando o titulo nao tiver);
  faixas de palavras da pesquisa de 20/11 (6 s = 10-14, 10 s = 16-22, 15 s = 24-33).
Regras (Manual Mestre v3, secao 6 - Metodo Faturando, lives e nossos erros):
  - os 4 blocos obrigatorios: Acao, Expressao, Camera, Fala
  - nome de personagem fora das aspas = ERRO (o Grok so ve a imagem)
  - a fala precisa dizer quem fala com "SO ..." e o idioma ("portugues do Brasil" / "Deutsch|alemao")
  - "Sem texto na tela, sem legenda, sem musica"
  - voz off/pensamento precisa de "boca ... NAO se mexe"
  - palavras faladas cabem na duracao: PT-BR 11-16 em 6 s, 18-23 em 10 s (regra v003); acima do teto = ERRO
  - cena muda (sem fala e sem som/acao forte) = ERRO
  - --ficha: lista de figurino por personagem; avisa quando o prompt cita roupa que contradiz a ficha
    formato: {"Max gordo": {"marcas": ["abacate", "cacheado"], "roupa": ["moletom amarelo", "crocs"],
               "proibido": ["polo"]}}
Saida: lista por cena com ERRO / AVISO / OK e codigo de saida 1 se houver ERRO.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

FAIXA = {"pt": {6: (10, 14), 10: (16, 22), 15: (24, 33)},
         "de": {6: (9, 14), 10: (15, 21), 15: (23, 31)}}


def sem_acento(t: str) -> str:
    t = unicodedata.normalize("NFKD", t)
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


def blocos(texto: str) -> list[tuple[str, str]]:
    partes = re.split(r"(?im)^\s*=*\s*(CENA\s+\d+[^\n]*)$", texto)
    out = []
    for i in range(1, len(partes) - 1, 2):
        corpo = partes[i + 1].strip().strip("=").strip()
        out.append((partes[i].strip(), corpo))
    return out


def conferir(titulo: str, corpo: str, nomes: list[str], dur: int, idioma: str, ficha: dict) -> list[tuple[str, str]]:
    r: list[tuple[str, str]] = []
    s = sem_acento(corpo)
    for campo, chave in (("Acao", r"\bacao\s*:|\baction\s*:"),
                         ("Expressao", r"\bexpressao\s*:|\bexpressions?\s*:"),
                         ("Camera", r"\bcamera\s*:"),
                         ("Fala", r"\bfala\s*:|\bspeech\s*:|\bdialogue\s*:")):
        if not re.search(chave, s):
            r.append(("ERRO", f"falta o bloco '{campo}:'"))
    falas = re.findall(r"[\"“]([^\"”]+)[\"”]", corpo)
    fora = re.sub(r"[\"“][^\"”]+[\"”]", " ", corpo)
    fora_s = sem_acento(fora)
    for n in nomes:
        if re.search(rf"\b{re.escape(sem_acento(n))}\b", fora_s):
            r.append(("ERRO", f"nome '{n}' fora das aspas: o Grok nao sabe quem e. Descreva pela aparencia/posicao."))
    palavras = sum(len(re.findall(r"[\wÀ-ÿ'-]+", f)) for f in falas)
    voz_off = "voz off" in s or "pensamento" in s or "voice-over" in s or "voice over" in s
    if falas:
        if not voz_off and not re.search(r"\bso\b|\bsomente\b|\bapenas\b|\bnur\b|\bonly\b", s):
            r.append(("ERRO", "nao diz quem fala ('SO o homem de cabeca de abacate fala...')"))
        alvo_idioma = r"portugues do brasil|pt-br|brazilian portuguese" if idioma == "pt" else r"alemao|deutsch|auf deutsch|in german"
        if not re.search(alvo_idioma, s):
            r.append(("ERRO", f"nao diz o idioma da fala ({'portugues do Brasil' if idioma == 'pt' else 'alemao'})"))
        if not re.search(r"\bvoz\b|\bstimme\b|\bvoice\b", s):
            r.append(("AVISO", "nao descreve a voz (genero + tom)"))
        lo, hi = FAIXA[idioma].get(dur, (int(dur * 1.8), int(dur * 2.3)))
        if palavras > hi + 2:
            r.append(("ERRO", f"{palavras} palavras para {dur} s (teto ~{hi}): vai cortar ou acelerar. Divida o clipe."))
        elif palavras > hi:
            r.append(("AVISO", f"{palavras} palavras para {dur} s (faixa {lo}-{hi}); apertado."))
        elif palavras < lo - 6 and not voz_off:
            r.append(("AVISO", f"so {palavras} palavras em {dur} s: sobra tempo morto; use 6 s ou acrescente reacao/acao."))
        if len(falas) > 2:
            r.append(("AVISO", f"{len(falas)} trechos de fala no mesmo clipe; regra e uma fala por tomada."))
    else:
        tem_som = re.search(r"\bsom\s*:", s)
        if not tem_som:
            r.append(("ERRO", "cena muda: sem fala e sem som/acao forte (mata a retencao)."))
        else:
            r.append(("AVISO", "sem fala: confirme que a acao/reacao sustenta o clipe inteiro."))
    if voz_off and not re.search(r"(nao|n[aã]o) se mexe|boca .*fechad|mouth (does not|doesn't) move|lips (stay )?closed", s):
        r.append(("ERRO", "voz off sem 'a boca NAO se mexe' (o Grok anima a boca)."))
    if not re.search(r"sem (texto|legenda)|no (on-screen )?text|no subtitles", s):
        r.append(("ERRO", "faltou 'Sem texto na tela, sem legenda'"))
    if "sem musica" not in s and "no music" not in s:
        r.append(("AVISO", "faltou 'sem musica' (a trilha entra na edicao)"))
    if not re.search(r"identic|mantendo|\bkeep\b|locked reference", s):
        r.append(("AVISO", "faltou 'mantendo personagem/rosto/roupa/cenario identicos a imagem'"))
    for pers, f in ficha.items():
        marcas = [sem_acento(m) for m in f.get("marcas", [])]
        if marcas and all(m in s for m in marcas):
            for proib in f.get("proibido", []):
                if sem_acento(proib) in s:
                    r.append(("ERRO", f"{pers}: prompt cita '{proib}', que contradiz a ficha/imagem aprovada."))
    return r or [("OK", f"{palavras} palavras faladas")]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo")
    ap.add_argument("--nomes", default="", help="nomes dos personagens, separados por virgula")
    ap.add_argument("--duracao", type=int, default=10)
    ap.add_argument("--idioma", choices=["pt", "de"], default="pt")
    ap.add_argument("--ficha", help="JSON com marcas/roupa/proibido por personagem")
    a = ap.parse_args()
    texto = Path(a.arquivo).read_text(encoding="utf-8", errors="replace")
    nomes = [n.strip() for n in a.nomes.split(",") if n.strip()]
    ficha = json.loads(Path(a.ficha).read_text(encoding="utf-8")) if a.ficha else {}
    bs = blocos(texto)
    if not bs:
        sys.exit("Nenhum bloco 'CENA NN' encontrado.")
    erros = avisos = 0
    for titulo, corpo in bs:
        m = re.search(r"\((\d+)\s*s\)", titulo)
        dur = int(m.group(1)) if m else a.duracao
        res = conferir(titulo, corpo, nomes, dur, a.idioma, ficha)
        e = sum(n == "ERRO" for n, _ in res)
        w = sum(n == "AVISO" for n, _ in res)
        erros += e
        avisos += w
        status = "ERRO" if e else ("AVISO" if w else "OK")
        print(f"\n{titulo} -> {status}")
        for n, m in res:
            print(f"  [{n}] {m}")
    print(f"\nTotal: {len(bs)} cenas, {erros} erros, {avisos} avisos.")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
