---
name: revisao-mobile
description: Revisar um vídeo na tela do celular.
---

# Revisar um vídeo na tela do celular

A maioria das pessoas vai ver o vídeo num celular, na vertical, muitas vezes sem som. Esta revisão confere o vídeo
**do jeito que ele vai ser visto**, não na tela grande de quem editou.

## Quando usar

- Antes de mostrar o vídeo para alguém de fora (etapa 3) e antes de publicar (etapa 5).
- Depois de qualquer mudança de legenda, corte ou enquadramento.

## Passos

1. Gere quadros de conferência: `python3 ferramentas/midia.py previa <video> <pasta>` e veja cada um a 390 px de largura.
2. Leia legendas e balões **na ordem em que aparecem**. Dá tempo de ler? Algo cobre rosto ou ação?
3. Assista inteiro uma vez sem som. A história se entende?
4. Assista com som no volume de celular. A voz aparece por cima da música?
5. Confira o primeiro e o último quadro: o primeiro precisa prender, o último não pode cortar no meio.
6. Rode `python3 ferramentas/midia.py verificar <video>` para medir áudio e formato.
7. Peça para uma pessoa ouvir no próprio celular e anote o que ela disse.

## Se… então

| Se… | Então |
|---|---|
| a legenda fica atrás dos botões da plataforma (lado direito e rodapé) | suba ou centralize a legenda |
| o texto na tela tem menos de 3 segundos | aumente o tempo ou corte palavras |
| só dá para conferir no computador | reduza a janela do navegador para 390 px e diga que a conferência no aparelho ficou pendente |
| ninguém ouviu ainda | marque "escuta humana pendente", nunca "aprovado" |

## Entrega

Checklist com a versão do vídeo, cada problema com minuto e segundo, a mudança mínima para corrigir e a
confirmação humana. Salve o caminho na passagem do episódio.

## Não faça

- aprovar olhando só a tela grande;
- pedir para refazer tudo quando uma legenda resolve;
- dizer que o áudio está bom sem ter medido ou ouvido.
