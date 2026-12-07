"""Confere as evidências do piloto editorial antes de renderizar ou entregar."""
import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from fractions import Fraction

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.evidencias import arquivo_do_projeto, identidade, impressao, objeto_json
from ferramentas.qa_legendas import TEMPO, revisar, segundos


def ler(arquivo):
    return objeto_json(arquivo)


def arquivo_local(raiz, caminho):
    try:
        return arquivo_do_projeto(raiz, caminho)
    except (OSError, ValueError):
        return None


def inspecionar(arquivo, tipo):
    dados = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
                                                "-show_format","-of","json",str(arquivo)],timeout=20))
    stream = next((s for s in dados["streams"] if s["codec_type"] == tipo
                   and not s.get("disposition",{}).get("attached_pic")), None)
    if stream is None:
        raise ValueError(f"Trilha de {tipo} ausente.")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(arquivo),
                    "-map",f"0:{stream['index']}","-f","null","-"],check=True,timeout=90,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return dados


def validar_amostra(arquivo, tipo, rotulo, erros):
    try:
        inspecionar(arquivo,tipo)
    except (ValueError, OSError, KeyError, subprocess.SubprocessError):
        erros.append(f"{rotulo}: mídia inválida ou sem trilha decodificável de {tipo}.")


def tem_texto(arquivo):
    return bool(arquivo and arquivo.stat().st_size <= 1024 * 1024
                and arquivo.suffix.lower() in {".md",".txt",".srt",".vtt"}
                and len(arquivo.read_text(encoding="utf-8-sig").strip()) >= 10)


def validar_relatorio(raiz, master, sha256_master, duracao, nome, tipo, erros, legenda=None):
    caminho = arquivo_local(raiz,nome)
    try:
        if not caminho or not master or not duracao:
            raise ValueError("arquivo ou duração ausente")
        rel = ler(caminho)
        revisado = arquivo_do_projeto(raiz,rel.get("artefato"))
        if (rel.get("projeto_id") != identidade(raiz) or revisado != master
                or rel.get("sha256") != sha256_master or rel.get("tipo") != tipo):
            raise ValueError("tipo, projeto, artefato ou SHA-256 não corresponde")
        if not str(rel.get("responsavel","")).strip() or rel.get("resultado") != "conferido":
            raise ValueError("responsável ou decisão da revisão ausente")
        momentos = rel.get("momentos")
        if not isinstance(momentos,list) or len(momentos) < 2:
            raise ValueError("informe dois momentos observados")
        tempos = set()
        for m in momentos:
            segundo = m.get("segundo")
            nota = m.get("observacao")
            if type(segundo) not in {float,int} or not 0 <= segundo <= duracao or not isinstance(nota,str) or len(nota.strip()) < 10:
                raise ValueError("tempo fora da duração ou observação insuficiente")
            tempos.add(segundo)
        if len(tempos) < 2:
            raise ValueError("repita a revisão em momentos distintos")
        if tipo == "legenda":
            if not legenda or rel.get("sha256_legenda") != impressao(legenda):
                raise ValueError("SHA-256 da legenda revisada não corresponde")
            validar_tempos_legenda(legenda,rel.get("alinhamento"),duracao)
    except (OSError, ValueError, TypeError, AttributeError) as erro:
        erros.append(f"Revisão de {tipo} inválida: {erro}.")


def validar_tempos_legenda(arquivo, alinhamento, duracao):
    padrao = re.compile(r"(?m)^(?P<inicio>"+TEMPO.pattern+r")\s*-->\s*(?P<fim>"+TEMPO.pattern+r")$")
    intervalos = [(segundos(m["inicio"]),segundos(m["fim"])) for m in padrao.finditer(arquivo.read_text(encoding="utf-8-sig"))]
    if not intervalos or not isinstance(alinhamento,list) or len(alinhamento) != len(intervalos):
        raise ValueError("informe início e fim observados no áudio de cada trecho da legenda")
    for i, ((inicio,fim), observado) in enumerate(zip(intervalos,alinhamento),1):
        if not isinstance(observado,dict):
            raise ValueError(f"tempo de alinhamento inválido no trecho {i}")
        voz_inicio,voz_fim=observado.get("inicio"),observado.get("fim")
        if (type(voz_inicio) not in {int,float} or type(voz_fim) not in {int,float}
                or not 0 <= voz_inicio < voz_fim <= duracao):
            raise ValueError(f"intervalo de fala inválido no trecho {i}")
        if abs(voz_inicio-inicio) > 0.25 or abs(voz_fim-fim) > 0.25:
            raise ValueError(f"desvio maior que 250 ms entre áudio registrado e legenda no trecho {i}")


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
        if not ref.get("url") or not tem_texto(arquivo_local(raiz, ref.get("analise"))):
            erros.append("Informe a origem e a ficha da referência observada.")
        quadros = ref.get("quadros", [])
        if not isinstance(quadros,list) or len(quadros) < 3 or not all(arquivo_local(raiz, p) for p in quadros) or len(set(quadros)) != len(quadros):
            erros.append("A referência observada exige pelo menos três quadros distintos, com acesso permitido.")
        else:
            if len({impressao(raiz/p) for p in quadros}) < 3:
                erros.append("Quadros reutilizados com outros nomes não comprovam três momentos da referência.")
            for p in quadros:
                validar_amostra(raiz/p,"video",f"Quadro {p}",erros)
        if not tem_texto(arquivo_local(raiz, ref.get("fala_ou_transcricao"))) and not ref.get("motivo_sem_audio"):
            erros.append("Registre a fala observada, a transcrição ou a lacuna de áudio.")
    elif modo != "dispensada-pelo-criador" or not ref.get("decisao_criador"):
        erros.append("A referência precisa ser observada ou dispensada explicitamente.")
    for campo, erro in (("direcao","Faltou a direção com proposta própria."),
                        ("roteiro","Faltou o roteiro aprovado para a prova."),
                        ("amostra_visual","Faltou a prova de uma ação e sua consequência visual."),
                        ("amostra_de_voz","Faltou o áudio da prova de voz."),
                        ("direitos_e_custo","Faltou a ficha de origem, custo e direitos.")):
        arquivo = arquivo_local(raiz, ficha.get(campo))
        if arquivo is None:
            erros.append(erro)
        elif campo in {"amostra_visual","amostra_de_voz"}:
            validar_amostra(arquivo, "video" if campo == "amostra_visual" else "audio",campo,erros)
        elif not tem_texto(arquivo):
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
        duracao = medir(master,ficha.get("formato",{}),erros) if master and master.suffix.lower()==".mp4" else None
        sha256_master = impressao(master) if duracao is not None else None
        validar_relatorio(raiz,master,sha256_master,duracao,ficha.get("relatorio_visual"),"visual",erros)
        if ficha.get("visualmente_conferido") is not True:
            erros.append("Confira visual completo antes de entregar como piloto.")
        legenda = ficha.get("legenda", {})
        if legenda.get("modo") not in {"captura-do-modelo","alinhamento-verificado","revisao-manual","sem-legenda-aprovado"}:
            erros.append("Timestamps por tamanho do texto não comprovam sincronia.")
        if legenda.get("modo") != "sem-legenda-aprovado":
            srt=arquivo_local(raiz,legenda.get("evidencia"))
            falas=arquivo_local(raiz,legenda.get("falas_esperadas"))
            if not srt or srt.suffix.lower() != ".srt" or not tem_texto(srt) or not tem_texto(falas):
                erros.append("Indique a legenda SRT e o texto das falas esperadas.")
            else:
                achados=revisar(srt.read_text(encoding="utf-8-sig"),falas.read_text(encoding="utf-8-sig"),
                                duracao,18,42)
                if achados:
                    erros.append(f"SRT com {len(achados)} achado(s): {achados[0]['erro']}.")
            validar_relatorio(raiz,master,sha256_master,duracao,legenda.get("relatorio"),"legenda",erros,legenda=srt)
        som = ficha.get("revisao_som")
        if som not in {"ouvido-e-conferido","pendente"}:
            erros.append("Registre estado da audição do master.")
        if som == "pendente":
            avisos.append("Audição editorial pendente. O MP4 só pode ser apresentado como prévia para revisão.")
        elif som == "ouvido-e-conferido":
            validar_relatorio(raiz,master,sha256_master,duracao,ficha.get("relatorio_audio"),"audio",erros)
    return erros, avisos


def medir(master, formato, erros):
    try:
        metadados = subprocess.check_output(["ffprobe","-v","error","-show_streams",
                    "-show_format","-of","json",str(master)],timeout=25)
        dados = json.loads(metadados)
        video=next(s for s in dados["streams"] if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic"))
        audio=next(s for s in dados["streams"] if s["codec_type"]=="audio")
        dur=float(dados["format"]["duration"])
        if not math.isfinite(dur) or dur <= 0:
            raise ValueError("Duração inválida.")
        fps=float(Fraction(video["avg_frame_rate"]))
        if not formato or not all(k in formato for k in ("largura","altura","fps","segundos_min","segundos_max")):
            erros.append("Antes de revisar o MP4, defina largura, altura, FPS e faixa de duração.")
        elif ((video.get("width"),video.get("height"))!=(formato["largura"],formato["altura"])
              or abs(fps-float(formato["fps"]))>0.05 or not formato["segundos_min"] <= dur <= formato["segundos_max"]):
            erros.append("Resolução, FPS ou duração diverge do perfil definido.")
        subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(master),"-map",f"0:{video['index']}",
                        "-map",f"0:{audio['index']}","-f","null","-"],check=True,timeout=180)
        return dur
    except (OSError,TypeError,ValueError,ZeroDivisionError,KeyError,StopIteration,subprocess.SubprocessError) as erro:
        erros.append(f"Falha ao conferir as trilhas e decodificação: {type(erro).__name__}.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fase",choices=["render","entrega"])
    p.add_argument("ficha",type=Path)
    p.add_argument("--projeto",type=Path,default=Path.cwd())
    a=p.parse_args()
    try:
        erros,avisos=verificar(a.projeto.resolve(),ler(a.ficha),a.fase)
    except (ValueError,OSError,AttributeError,TypeError) as erro:
        erros,avisos=[f"Evidências inválidas: {erro}."],[]
    estado=("corrigir" if erros else "prévia com pendência" if avisos else "evidências presentes")
    print(json.dumps({"estado":estado,"erros":erros,"avisos":avisos},ensure_ascii=False,indent=2))
    raise SystemExit(2 if erros else 3 if avisos else 0)
