"""Acesso opcional à ElevenLabs. Sem --confirmar a ferramenta apenas descreve a operação."""
import argparse
import os
from pathlib import Path
from urllib.parse import quote


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operacao", choices=["voz", "transcrever", "efeito", "saldo"])
    p.add_argument("--entrada", type=Path, help="Texto UTF-8 para voz/efeito, áudio para transcrição")
    p.add_argument("--saida", type=Path)
    p.add_argument("--voz", help="Identificador de uma voz autorizada pelo criador")
    p.add_argument("--confirmar", action="store_true")
    a = p.parse_args()
    if a.operacao != "saldo":
        if not a.entrada or not a.entrada.is_file() or not a.saida or a.saida.exists() or not a.saida.parent.is_dir():
            p.error("Informe uma entrada existente e um novo arquivo de saída em pasta existente.")
    if a.operacao == "voz" and not a.voz:
        p.error("Informe --voz.")
    if not a.confirmar:
        print("Simulação local. Operação:", a.operacao, "| Nenhuma chamada realizada.")
        return
    import requests
    chave = os.environ.get("ELEVENLABS_API_KEY")
    if not chave:
        p.error("Configure a credencial no ambiente local do criador.")
    base = "https://api.elevenlabs.io/v1/"
    sessao = requests.Session()
    sessao.headers.update({"xi-api-key": chave})
    if a.operacao == "saldo":
        r = sessao.get(base+"user/subscription", timeout=30)
        r.raise_for_status()
        d = r.json()
        print("Usado:", d.get("character_count"), "Limite:", d.get("character_limit"))
        return
    if a.operacao == "transcrever":
        with a.entrada.open("rb") as audio:
            r = sessao.post(base+"speech-to-text", files={"file": audio}, data={"model_id":"scribe_v2"}, timeout=300)
    else:
        texto = a.entrada.read_text(encoding="utf-8-sig")
        endpoint = "sound-generation"
        corpo = {"text": texto}
        if a.operacao == "voz":
            endpoint = "text-to-speech/" + quote(a.voz, safe="")
            corpo["model_id"] = "eleven_multilingual_v2"
        r = sessao.post(base+endpoint, json=corpo, timeout=300)
    r.raise_for_status()
    with a.saida.open("xb") as arquivo:
        arquivo.write(r.content)
    print("Arquivo salvo em", a.saida)

if __name__ == "__main__":
    main()
