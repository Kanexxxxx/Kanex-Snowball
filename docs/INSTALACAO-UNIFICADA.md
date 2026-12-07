# Instale o Kanex Snowball pelo terminal

Em Windows, macOS ou Linux, salve [snowball.py](../setup/snowball.py) em uma pasta sua e confira o código. Use Python 3.9 ou mais recente. Em alguns sistemas o executável se chama `python3`.

```text
python snowball.py MeuProjeto --simular
python snowball.py MeuProjeto --sem-git
```

O segundo comando consulta a revisão oficial e pede confirmação. Git é opcional no transporte HTTPS. A instalação recupera apenas os arquivos de base e o pacote selecionado, confere tamanho e identidade Git de cada arquivo e monta o projeto em uma pasta temporária. A pasta final aparece depois que o comprovante está pronto.

Para instalar um pacote depois, baixe e confira [biblioteca.py](../setup/biblioteca.py).

```text
python biblioteca.py --atualizar buscar "voz local"
python biblioteca.py --sem-git instalar MeuProjeto ia-local --simular
python biblioteca.py --sem-git instalar MeuProjeto ia-local
python biblioteca.py --sem-git reverter MeuProjeto RECIBO
```

O recibo registra os recursos materializados. A reversão preserva arquivos com alterações locais. Se a rede cair antes da criação, repita o comando com o mesmo destino. Para proteger uma pasta existente, a ativação consulta o comprovante e a criação exige outro destino. A detecção do assistente instalado é parte do diagnóstico. Para ver quais recursos ele carregou, abra o projeto nele. [Compatibilidade por assistente](29-compatibilidade.md)
