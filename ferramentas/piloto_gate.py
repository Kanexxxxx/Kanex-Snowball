"""Confere as evidências do piloto editorial antes de renderizar ou entregar."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from fractions import Fraction


def ler(arquivo):
    return json.loads(arquivo.read_text(encoding="utf-8-sig"))


def arquivo_local(raiz, caminho):
    if not isinstance(caminho, str) or not caminho or Path(caminho).is_absolute():
        return None
    arquivo = (raiz / caminho).resolve()
    return arquivo if arquivo.is_relative_to(raiz) and arquivo.is_file() and arquivo.stat().st_size else None


def verificar(raiz, ficha, fase):
    erros = []
    avisos = []
    revisao = ficha.get("revisao_biblioteca", "")
    estado = arquivo_local(raiz, ".agente-local/ativacao.json")
    if estado is None:
        erros.append("Ativação local ausente. Use biblioteca.py ativar.")
    else:
        ativado = ler(estado)
        if not isinstance(revisao, str) or not re.fullmatch("[a-f0-9]{40}", revisao) or revisao != ativado.get("revisao"):
            erros.append("A revisão precisa corresponder ao registro de ativação.")
        for chave in ("diagnostico", "skills", "agentes"):
            if not ativado.get(chave):
                erros.append(f"Ativação não registrou {chave}.")
    ref = ficha.get("referencia", {})
    modo = ref.get("modo")
    if modo == "observada":
        if not ref.get("url") or not arquivo_local(raiz, ref.get("analise")):
            erros.append("Informe a origem e a ficha da referência observada.")
        quadros = ref.get("quadros", [])
        if not isinstance(quadros,list) or len(quadros) < 3 or not all(arquivo_local(raiz, p) for p in quadros) or len(set(quadros)) != len(quadros):
            erros.append("A referência observada exige pelo menos três quadros distintos, com acesso permitido.")
        elif len({hashlib.sha256((raiz/p).read_bytes()).digest() for p in quadros}) < 3:
            erros.append("Quadros reutilizados com outros nomes não comprovam três momentos da referência.")
        if not arquivo_local(raiz, ref.get("fala_ou_transcricao")) and not ref.get("motivo_sem_audio"):
            erros.append("Registre a fala observada, a transcrição ou a lacuna de áudio.")
    elif modo != "dispensada-pelo-criador" or not ref.get("decisao_criador"):
        erros.append("A referência precisa ser observada ou dispensada explicitamente.")
    for campo, erro in (("direcao","Faltou a direção com proposta própria."),
                        ("roteiro","Faltou o roteiro aprovado para a prova."),
                        ("amostra_visual","Faltou a prova de uma ação e sua consequência visual."),
                        ("amostra_de_voz","Faltou o áudio da prova de voz."),
                        ("direitos_e_custo","Faltou a ficha de origem, custo e direitos.")):
        if not arquivo_local(raiz, ficha.get(campo)):
            erros.append(erro)
    for campo in ("recurso_visual","provedor_voz","modelo_voz","idioma","decisao_editorial"):
        if not str(ficha.get(campo,"")).strip():
            erros.append(f"Registre {campo.replace('_',' ')} no perfil do piloto.")
    if ficha.get("revisao_da_amostra") != "conferida":
        erros.append("A prova de imagem e voz precisa passar pela revisão de amostra.")
    if fase == "entrega":
        master = arquivo_local(raiz, ficha.get("master"))
        if master is None or master.suffix.lower() != ".mp4":
            erros.append("Indique o MP4 final dentro do projeto.")
        if not arquivo_local(raiz, ficha.get("relatorio_visual")):
            erros.append("Indique a revisão visual do master com tempos e observações.")
        if ficha.get("visualmente_conferido") is not True:
            erros.append("Confira visual completo antes de entregar como piloto.")
        legenda = ficha.get("legenda", {})
        if legenda.get("modo") not in {"captura-do-modelo","alinhamento-verificado","revisao-manual","sem-legenda-aprovado"}:
            erros.append("Timestamps por tamanho do texto não comprovam sincronia.")
        if legenda.get("modo") != "sem-legenda-aprovado" and not arquivo_local(raiz,legenda.get("evidencia")):
            erros.append("Registre a evidência de alinhamento ou revisão das legendas.")
        som = ficha.get("revisao_som")
        if som not in {"ouvido-e-conferido","pendente"}:
            erros.append("Registre estado da audição do master.")
        if som == "pendente":
            avisos.append("Audição editorial pendente. O MP4 só pode ser apresentado como prévia para revisão.")
        elif som == "ouvido-e-conferido" and not arquivo_local(raiz,ficha.get("relatorio_audio")):
            erros.append("A audição conferida exige registro local dos trechos e problemas.")
        if master is not None and master.suffix.lower() == ".mp4":
            medir(master,ficha.get("formato",{}),erros)
    return erros, avisos


def medir(master, formato, erros):
    try:
        metadados = subprocess.check_output(["ffprobe","-v","error","-show_streams",
                    "-show_format","-of","json",str(master)],timeout=25)
        dados = json.loads(metadados)
        video=next(s for s in dados["streams"] if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic"))
        audio=next(s for s in dados["streams"] if s["codec_type"]=="audio")
        dur=float(dados["format"]["duration"])
        fps=float(Fraction(video["avg_frame_rate"]))
        if not formato or not all(k in formato for k in ("largura","altura","fps","segundos_min","segundos_max")):
            erros.append("Antes de revisar o MP4, defina largura, altura, FPS e faixa de duração.")
        elif ((video.get("width"),video.get("height"))!=(formato["largura"],formato["altura"])
              or abs(fps-float(formato["fps"]))>0.05 or not formato["segundos_min"] <= dur <= formato["segundos_max"]):
            erros.append("Resolução, FPS ou duração diverge do perfil definido.")
        subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(master),"-map",f"0:{video['index']}",
                        "-map",f"0:{audio['index']}","-f","null","-"],check=True,timeout=180)
    except (OSError,ValueError,KeyError,StopIteration,subprocess.SubprocessError) as erro:
        erros.append(f"Falha ao conferir as trilhas e decodificação: {type(erro).__name__}.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fase",choices=["render","entrega"])
    p.add_argument("ficha",type=Path)
    p.add_argument("--projeto",type=Path,default=Path.cwd())
    a=p.parse_args()
    erros,avisos=verificar(a.projeto.resolve(),ler(a.ficha),a.fase)
    estado=("corrigir" if erros else "prévia com pendência" if avisos else "evidências presentes")
    print(json.dumps({"estado":estado,"erros":erros,"avisos":avisos},ensure_ascii=False,indent=2))
    raise SystemExit(2 if erros else 3 if avisos else 0)
