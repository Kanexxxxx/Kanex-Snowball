"""Confere transcrição, tempo e legibilidade de um SRT local, sem chamadas externas."""
import argparse
import difflib
import json
import re
import unicodedata
from pathlib import Path

TEMPO = re.compile(r"(\d{2,}):([0-5]\d):([0-5]\d)[,.](\d{3})")


def segundos(texto):
    hora, minuto, segundo, ms = map(int, TEMPO.fullmatch(texto).groups())
    return hora * 3600 + minuto * 60 + segundo + ms / 1000


def termos(texto):
    texto = re.sub(r"<[^>]+>", "", unicodedata.normalize("NFC", texto).casefold())
    return re.findall(r"[^\W_]+", texto, re.UNICODE)


def revisar(srt, roteiro, duracao, cps, largura):
    achados = []
    transcricao = []
    anterior = 0
    for bloco in re.split(r"\n[ \t]*\n", srt.strip()):
        linhas = bloco.splitlines()
        if len(linhas) < 3 or not linhas[0].isdigit():
            achados.append({"erro":"bloco inválido"})
            continue
        tempos = re.fullmatch(r"(" + TEMPO.pattern + r")\s*-->\s*(" + TEMPO.pattern + r")", linhas[1])
        if not tempos:
            achados.append({"bloco":linhas[0],"erro":"tempo inválido"})
            continue
        inicio, fim = segundos(tempos[1]), segundos(tempos[6])
        entrada = {"bloco":linhas[0],"inicio":inicio,"fim":fim}
        texto = re.sub(r"<[^>]+>", "", "\n".join(linhas[2:]))
        transcricao.extend(termos(texto))
        if inicio < anterior or fim <= inicio or (duracao is not None and fim > duracao):
            achados.append({**entrada,"erro":"sobreposição ou limite de duração"})
        elif len(texto.replace("\n"," ")) / (fim - inicio) > cps:
            achados.append({**entrada,"erro":"leitura rápida"})
        if len(linhas[2:]) > 2 or any(len(l) > largura for l in texto.splitlines()):
            achados.append({**entrada,"erro":"linhas extensas"})
        anterior = max(anterior, fim)
    if roteiro is not None:
        esperado = termos(roteiro)
        dif = difflib.SequenceMatcher(None, esperado, transcricao, autojunk=False)
        for op, i, j, a, b in dif.get_opcodes():
            if op != "equal":
                achados.append({"erro":"divergência textual","roteiro":esperado[i:j],"legenda":transcricao[a:b]})
    return achados


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("srt", type=Path)
    p.add_argument("--roteiro", type=Path, help="TXT só com as falas esperadas")
    p.add_argument("--duracao", type=float)
    p.add_argument("--cps", type=float, default=18)
    p.add_argument("--largura", type=int, default=42)
    a = p.parse_args()
    if a.cps <= 0 or a.largura <= 0 or (a.duracao is not None and a.duracao <= 0):
        p.error("Os limites precisam ser positivos.")
    falhas = revisar(a.srt.read_text(encoding="utf-8-sig"), a.roteiro.read_text(encoding="utf-8-sig") if a.roteiro else None,
                    a.duracao, a.cps, a.largura)
    print(json.dumps({"achados":falhas,"revisao_humana":"Escute a fala e confirme sincronia e sentido."},ensure_ascii=False,indent=2))
    raise SystemExit(bool(falhas))
