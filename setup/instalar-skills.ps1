param([Parameter(Mandatory)][string]$Projeto,[Parameter(Mandatory)][ValidatePattern('^[a-z0-9-]+$')][string]$Pacote,[switch]$Simular)
$opcoes = @()
if ($Simular) { $opcoes += '--simular' }
& python (Join-Path $PSScriptRoot '../ferramentas/recursos.py') instalar $Projeto $Pacote @opcoes
if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar o pacote.' }
