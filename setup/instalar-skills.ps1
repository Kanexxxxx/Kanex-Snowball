param([Parameter(Mandatory)][string]$Projeto,[Parameter(Mandatory)][ValidatePattern('^[a-z0-9-]+$')][string]$Pacote)
$ErrorActionPreference='Stop'
$kit=Split-Path -Parent $PSScriptRoot
if (!(Test-Path -LiteralPath (Join-Path $Projeto '.projeto-diretor') -PathType Leaf)) { throw 'Use uma pasta de projeto criada por novo-projeto.ps1.' }
$nomes=Get-Content -LiteralPath "$kit/pacotes/$Pacote.txt" | Where-Object { $_ -and !$_.StartsWith('#') }
foreach ($nome in $nomes) {
    if ($nome -notmatch '^[a-z0-9-]+$' -or !(Test-Path -LiteralPath "$kit/skills/$nome/SKILL.md")) { throw "Skill invalida no pacote: $nome" }
}
$destino=Join-Path $Projeto '.claude/skills'
New-Item -ItemType Directory -Force -Path $destino | Out-Null
foreach ($nome in $nomes) {
    if (!(Test-Path -LiteralPath "$destino/$nome")) { Copy-Item -LiteralPath "$kit/skills/$nome" -Destination $destino -Recurse }
}
Write-Output "Pacote $Pacote disponivel. Reabra o Claude na pasta do canal."
