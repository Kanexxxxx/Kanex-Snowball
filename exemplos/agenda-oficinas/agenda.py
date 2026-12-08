"""Confere uma agenda de oficinas e gera um relatório local para revisão."""

import argparse
import csv
import io
import json
import re
from datetime import datetime
from pathlib import Path

ENTRADA = """data,sala,abertura,fechamento,responsavel
07/12/2026,azul,08:30,10:00,Lia
07/12/2026,azul,10:00,11:00,Tom
07/12/2026,azul,09:50,10:10,Bia
07/12/2026,verde,09:45,11:00,Rui
08/12/2026,azul,09:50,10:10,Bia
31/11/2026,verde,10:00,11:00,Noa
07/12/2026,azul,11:00,10:00,Ivo
"""

CAMPOS = ('data', 'sala', 'abertura', 'fechamento', 'responsavel')
FORMATO_DATA = re.compile(r'[0-9]{2}/[0-9]{2}/[0-9]{4}')
FORMATO_HORA = re.compile(r'[0-9]{2}:[0-9]{2}')


def analisar(texto):
    if texto.startswith('\ufeff'):
        texto = texto[1:]
    leitor = csv.reader(io.StringIO(texto, newline=''), strict=True)
    try:
        cabecalho = [campo.strip() for campo in next(leitor, [])]
    except csv.Error as erro:
        raise ValueError('Cabeçalho CSV malformado.') from erro
    if (leitor.line_num != 1 or len(cabecalho) != len(set(cabecalho))
            or not set(CAMPOS).issubset(cabecalho)):
        raise ValueError('Cabeçalho inválido. Informe uma coluna para cada campo: '
                         + ', '.join(CAMPOS) + '.')

    indices = [cabecalho.index(campo) for campo in CAMPOS]
    grupos = {}
    invalidas = []
    conflitos = []
    while True:
        linha = leitor.line_num + 1
        try:
            registro = next(leitor)
        except StopIteration:
            break
        except csv.Error:
            invalidas.append(linha)
            continue

        if len(registro) != len(cabecalho):
            invalidas.append(linha)
            continue
        data, sala, abertura, fechamento, responsavel = (
            registro[indice].strip() for indice in indices
        )
        if not (sala and responsavel and FORMATO_DATA.fullmatch(data)
                and FORMATO_HORA.fullmatch(abertura)
                and FORMATO_HORA.fullmatch(fechamento)):
            invalidas.append(linha)
            continue
        try:
            dia = datetime.strptime(data, '%d/%m/%Y').date()
            inicio = datetime.strptime(abertura, '%H:%M').time()
            fim = datetime.strptime(fechamento, '%H:%M').time()
        except ValueError:
            invalidas.append(linha)
            continue
        if inicio >= fim:
            invalidas.append(linha)
            continue
        grupos.setdefault((dia, sala), []).append((inicio, fim, linha))

    for reservas in grupos.values():
        reservas.sort()
        ativas = []
        for inicio, fim, linha in reservas:
            ativas = [(fim_anterior, anterior) for fim_anterior, anterior in ativas
                      if fim_anterior > inicio]
            for _, anterior in ativas:
                conflitos.append(sorted((anterior, linha)))
            ativas.append((fim, linha))
    return {'conflitos': sorted(conflitos), 'invalidas': sorted(invalidas)}


def relatorio_html(resultado):
    conflitos = "".join(f"<li>Linhas {a} e {b}</li>" for a, b in resultado["conflitos"])
    invalidas = "".join(f"<li>Linha {n}</li>" for n in resultado["invalidas"])
    mensagem = (
        "Confira as linhas indicadas no CSV. O cabeçalho é a linha 1."
        if conflitos or invalidas else "Nenhum conflito ou linha inválida."
    )
    conflitos = conflitos or "<li>Nenhum conflito encontrado.</li>"
    invalidas = invalidas or "<li>Nenhuma linha inválida encontrada.</li>"
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agenda de oficinas</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #f6f3e8; color: #20251e; font: 1.125rem/1.55 system-ui,sans-serif; }}
main {{ max-width: 40rem; margin: auto; padding: clamp(1rem, 5vw, 3rem); }}
section {{ background: #fff; border: 1px solid #60584a; border-radius: .6rem; margin: 1rem 0; padding: 1rem; }}
h1,h2 {{ line-height: 1.2; }}
h2 {{ margin: 0; font-size: 1.25rem; }}
</style>
</head>
<body>
<main>
<h1>Agenda de oficinas</h1>
<p>{mensagem}</p>
<section><h2>Reservas sobrepostas</h2><ul>{conflitos}</ul></section>
<section><h2>Linhas para corrigir</h2><ul>{invalidas}</ul></section>
</main>
</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description='Verifica um CSV de agenda de salas.')
    parser.add_argument('csv', nargs='?', type=Path, help='Caminho do CSV. Sem caminho, usa o exemplo.')
    parser.add_argument("--relatorio-html", type=Path, help="Cria um HTML para abrir offline.")
    args = parser.parse_args()
    try:
        texto = ENTRADA
        if args.csv is not None:
            with args.csv.open('r', encoding='utf-8-sig', newline='') as arquivo:
                texto = arquivo.read()
        resultado = analisar(texto)
        if args.relatorio_html is not None:
            with args.relatorio_html.open("x", encoding="utf-8") as arquivo:
                arquivo.write(relatorio_html(resultado))
    except UnicodeDecodeError:
        parser.exit(2, 'Erro: salve o CSV com codificação UTF-8.\n')
    except (OSError, ValueError) as erro:
        parser.exit(2, f'Erro: {erro}\n')
    print(json.dumps(resultado, indent=2))


if __name__ == '__main__':
    main()
