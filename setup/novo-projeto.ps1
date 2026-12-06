param([Parameter(Mandatory)][string]$Projeto,[ValidateSet('canal','jogo','geral')][string]$Tipo='canal',[string]$Pacote,[ValidateSet('indefinido','web','godot','roblox')][string]$Motor='indefinido')
$ErrorActionPreference='Stop'
$kit=Split-Path -Parent $PSScriptRoot
$opcoes=@($Projeto,'--tipo',$Tipo,'--motor',$Motor)
if ($Pacote) {$opcoes+=@('--pacote',$Pacote)}
& python "$kit/ferramentas/novo_projeto.py" @opcoes
if ($LASTEXITCODE -ne 0) {throw 'Falha ao criar o projeto. Confira a mensagem acima.'}
