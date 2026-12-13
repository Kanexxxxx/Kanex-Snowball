---
name: engenharia-reversa-responsavel
description: Entender como funciona um programa, arquivo ou protocolo sem o código-fonte — binários nativos, .NET e Java, apps Electron/JavaScript, pacotes, firmware, formatos de arquivo e tráfego de rede — para interoperabilidade, depuração, segurança defensiva e recuperação dos próprios dados, dentro da lei e dos termos de uso. Use quando a pessoa precisar analisar algo de que não tem a fonte.
---

# Engenharia reversa responsável

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que uma skill de engenharia reversa de origem não
confirmada fazia (veja `recursos/acervo-referencias.json`), com os limites que o projeto exige.

## 0. Limites (leia antes de tudo)

Pergunte **o objetivo** e **de quem é** o alvo. Ajude quando for:
- interoperabilidade (fazer seu sistema conversar com um formato ou dispositivo que você possui);
- recuperar seus próprios dados de um programa abandonado;
- analisar malware ou um app suspeito para se defender, em ambiente isolado;
- depurar um programa seu ou de que você tem licença;
- pesquisa de segurança autorizada (programa de bug bounty, contrato de teste, CTF).

**Não ajude** a: quebrar proteção de cópia ou licença (crack, keygen), burlar DRM, roubar credenciais, contornar
anti-cheat, copiar código proprietário para outro produto ou atacar sistema sem autorização. Explique o limite com
respeito e ofereça o caminho legítimo (pedir API, exportação, licença, contato com o fabricante).

## 1. Ambiente

- Máquina virtual ou contêiner isolado, sem acesso às contas da pessoa; snapshot antes de executar algo desconhecido.
- Análise **estática primeiro** (sem executar). Execute só no isolamento, com a rede controlada.
- Registre hashes (SHA-256) do que analisou e cada passo, para refazer.

## 2. Reconhecimento

- `file`, `strings`, `exiftool`, e um visualizador hexadecimal dizem muito: tipo, arquitetura, textos, URLs, versões.
- Identifique empacotadores e compiladores (Detect It Easy). Arquivo com alta entropia = comprimido ou cifrado.

## 3. Por tipo de alvo

| Alvo | Ferramentas abertas | Observação |
|---|---|---|
| binário nativo (ELF/PE/Mach-O) | Ghidra, radare2/Cutter, gdb, x64dbg | comece pelas strings e funções importadas |
| .NET | ILSpy, dnSpyEx | o código intermediário costuma voltar quase legível |
| Java / Android | JADX, apktool | confira o manifesto e as permissões |
| Electron / JavaScript | extrair `app.asar` com `npx asar extract`; formatar o JS | código minificado ≠ protegido |
| firmware | binwalk, unblob | procure sistema de arquivos e configurações |
| formato de arquivo | visualizador hex + vários arquivos de exemplo variando um campo | documente o formato numa tabela |
| protocolo de rede | Wireshark, mitmproxy (com o certificado no seu próprio aparelho) | só tráfego seu |

## 4. Entregar

Um documento curto: o que é, como funciona a parte que interessa, evidências (endereços, trechos, capturas), e o
próximo passo legítimo (o parser do formato, a regra de detecção, o relatório para o fabricante). Nada de publicar
segredo de terceiros ou vulnerabilidade sem divulgação responsável.
