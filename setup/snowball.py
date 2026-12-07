"""Entrada única do Kanex Snowball para Python 3.9+."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

REPO = "https://github.com/Kanexxxxx/Kanex-Snowball.git"
RAW = "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball"
SHA = re.compile(r"[0-9a-f]{40}")
API_REF = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball/git/ref/heads/main"
API_CONTEUDO = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball/contents/setup/biblioteca.py"
NOME = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")


def consultar_json(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "Kanex-Snowball/1"})
    with urllib.request.urlopen(pedido, timeout=25) as resposta:
        dados = resposta.read(65_537)
    if len(dados) > 65_536:
        raise ValueError("Resposta do GitHub acima do limite.")
    return json.loads(dados)


def resolver_revisao():
    saida = subprocess.run(
        ["git", "ls-remote", REPO, "refs/heads/main"],
        check=True, capture_output=True, text=True, timeout=60,
    ).stdout.split()
    if len(saida) != 2 or not SHA.fullmatch(saida[0]) or saida[1] != "refs/heads/main":
        raise ValueError("Não foi possível identificar a revisão oficial.")
    return saida[0]


def baixar_biblioteca(revisao):
    if not SHA.fullmatch(revisao):
        raise ValueError("Revisão inválida.")
    metadados = consultar_json(f"{API_CONTEUDO}?ref={revisao}")
    tamanho, blob = metadados["size"], metadados["sha"]
    if metadados.get("type") != "file" or not 0 < tamanho <= 262_144 or not SHA.fullmatch(blob):
        raise ValueError("Identidade inesperada do instalador.")
    url = f"{RAW}/{revisao}/setup/biblioteca.py"
    with urllib.request.urlopen(url, timeout=30) as resposta:
        dados = resposta.read(tamanho + 1)
    identidade = hashlib.sha1(f"blob {tamanho}\0".encode("ascii") + dados).hexdigest()
    if len(dados) != tamanho or identidade != blob:
        raise ValueError("Falha de integridade: setup/biblioteca.py")
    return dados


def resolver_revisao_http():
    revisao = consultar_json(API_REF)["object"]["sha"]
    if not SHA.fullmatch(revisao):
        raise ValueError("Não foi possível identificar a revisão oficial por HTTPS.")
    return revisao


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projeto", nargs="?", type=Path)
    parser.add_argument("--pacote", default="descoberta")
    parser.add_argument("--tipo", choices=("geral", "canal", "jogo"), default="geral")
    parser.add_argument("--simular", action="store_true", help="Mostra o plano sem baixar nem executar código.")
    parser.add_argument("--sim", action="store_true", help="Confirma explicitamente a instalação local.")
    parser.add_argument("--sem-git", action="store_true", help="Usa o transporte seletivo HTTPS.")
    parser.add_argument("--interativo", action="store_true", help="Pergunta onde criar o primeiro projeto.")
    args = parser.parse_args(argv)
    try:
        projeto = args.projeto
        if projeto is None and args.interativo:
            print("KANEX SNOWBALL | preparação local")
            pasta = input("Pasta nova para o projeto [MeuProjeto]: ").strip()
            if pasta:
                projeto = Path(pasta).expanduser()
        destino = (projeto or Path("MeuProjeto")).resolve()
        return instalar(parser, args, destino)
    except (EOFError, KeyboardInterrupt):
        print("\nInstalação cancelada.", file=sys.stderr)
        return 1
    except (KeyError, TypeError, OSError, ValueError, subprocess.SubprocessError) as erro:
        print(f"Instalação interrompida: {erro}", file=sys.stderr)
        return 1


def instalar(parser, args, destino):
    if not NOME.fullmatch(args.pacote):
        parser.error("Nome de pacote inválido.")
    if destino.exists():
        parser.error("Escolha uma pasta nova; nenhum projeto existente será sobrescrito.")
    print(f"Destino: {destino}\nPacote: {args.pacote} | tipo: {args.tipo}")
    for nome in ("codex", "claude", "antigravity", "gemini"):
        print(f"{nome}: {'executável encontrado no PATH' if shutil.which(nome) else 'não encontrado no PATH'}")
    print("A detecção de executáveis não comprova integração nativa.")
    print("Sem instalação global de assistentes, contas, modelos pesados ou serviços pagos.")
    if args.simular:
        print("Simulação: nenhuma consulta remota ou alteração executada.")
        return 0
    sem_git = args.sem_git or not shutil.which("git")
    revisao = resolver_revisao_http() if sem_git else resolver_revisao()
    print(f"Origem: {REPO}\nRevisão a utilizar: {revisao}")
    if not args.sim:
        resposta = input("Autoriza baixar e executar o código dessa revisão oficial? [s/N] ")
        if resposta.strip().lower() not in ("s", "sim"):
            print("Cancelado.")
            return 1
    with tempfile.TemporaryDirectory(prefix="snowball-") as temporario:
        arquivo = Path(temporario) / "biblioteca.py"
        arquivo.write_bytes(baixar_biblioteca(revisao))
        comando = [sys.executable, "-I", str(arquivo), "--revisao", revisao,
                   "--cache", str(arquivo.parent / "cache")]
        if sem_git:
            comando.append("--sem-git")
        comando.extend(("ativar", str(destino), args.pacote, "--tipo", args.tipo))
        subprocess.run(comando, check=True)
    registro = destino / ".agente-local" / "ativacao.json"
    if not registro.is_file():
        raise ValueError("A execução não produziu o registro de ativação esperado.")
    prova = json.loads(registro.read_text(encoding="utf-8"))
    if (prova.get("revisao") != revisao or prova.get("pacote_inicial") != args.pacote
            or not (prova.get("skills") or prova.get("agentes"))
            or not isinstance(prova.get("diagnostico"), dict)):
        raise ValueError("Registro de ativação incompleto ou de outra revisão.")
    print(f"Confira o registro de ativação: {registro}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
