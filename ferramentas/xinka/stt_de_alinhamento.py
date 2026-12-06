"""Gera audio/<tomada>/stt.json a partir do alinhamento que a própria ElevenLabs devolve junto com a voz
(dialogo_tempos.json, tempo de cada caractere). Serve para montar o áudio quando o Scribe (speech-to-text) está fora
ou sem chave. NÃO substitui a conferência da fala: o texto aqui é o do roteiro, não o que foi ouvido.
Uso: python ferramentas/stt_de_alinhamento.py <pasta> <tomada>"""
import json, re, sys
from pathlib import Path

R = Path(sys.argv[1]).resolve(); tomada = sys.argv[2]
T = R / 'audio' / tomada
d = json.loads((T / 'dialogo_tempos.json').read_text(encoding='utf-8'))
al = d.get('alignment') or d['normalized_alignment']
chars, ini, fim = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']

palavras, cur, c0, c1, colchete = [], '', None, None, 0
def fecha():
    global cur, c0, c1
    if cur.strip():
        palavras.append({'text': cur, 'start': round(c0, 3), 'end': round(c1, 3), 'type': 'word', 'logprob': 0.0})
    cur, c0, c1 = '', None, None
for ch, a, b in zip(chars, ini, fim):
    if ch == '[': colchete += 1; fecha(); continue
    if ch == ']': colchete = max(0, colchete - 1); continue
    if colchete: continue                                   # tag de emoção: não é falada
    if ch.isspace(): fecha(); continue
    if c0 is None: c0 = a
    cur += ch; c1 = b
fecha()
saida = {'language_code': 'por', 'text': ' '.join(w['text'] for w in palavras), 'words': palavras,
         'origem': 'alinhamento do TTS (dialogo_tempos.json), sem Scribe', 'audio_duration_secs': fim[-1] if fim else 0}
(T / 'stt.json').write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding='utf-8')
print('stt.json do alinhamento:', len(palavras), 'palavras,', round(saida['audio_duration_secs'], 2), 's')
