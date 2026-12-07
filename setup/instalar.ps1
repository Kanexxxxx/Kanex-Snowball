# Instalador Universal do Kanex Snowball para Windows (sem exigir administrador, Git ou Python obrigatorio)
# Inspecione antes de executar: https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/setup/instalar.ps1
$ErrorActionPreference = "Stop"

$ApiRef = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball/git/ref/heads/main"
$RawBase = "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball"
$InstallRoot = Join-Path $env:LOCALAPPDATA "KanexSnowball"
$BinDir = Join-Path $InstallRoot "bin"

Write-Host ""
Write-Host "  KANEX SNOWBALL | Instalador Universal (Windows)" -ForegroundColor Cyan
Write-Host "  Detectando o que ja existe no seu computador..." -ForegroundColor Gray

$hasNode = [bool](Get-Command node -ErrorAction SilentlyContinue)
$pyCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) { $pyCmd = "python" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $pyCmd = "py" }
$hasGit = [bool](Get-Command git -ErrorAction SilentlyContinue)

Write-Host ("  - Node.js (CLI sem Python): " + ($(if ($hasNode) { "encontrado" } else { "nao encontrado" })))
Write-Host ("  - Python (scripts completos): " + ($(if ($pyCmd) { "encontrado ($pyCmd)" } else { "nao encontrado" })))
Write-Host ("  - Git (opcional): " + ($(if ($hasGit) { "encontrado" } else { "nao encontrado - modo HTTPS disponivel" })))

if (-not $hasNode -and -not $pyCmd) {
    Write-Host ""
    Write-Host "  Nenhum runtime local (Node.js ou Python 3.9+) foi detectado no PATH." -ForegroundColor Yellow
    Write-Host "  Voce tem 2 opcoes imediatas:" -ForegroundColor White
    Write-Host "    1) Usar AGORA no chat da sua IA (sem instalar nada): https://kanexxxxx.github.io/Kanex-Snowball/instalar.html"
    Write-Host "    2) Instalar Node.js LTS (winget install OpenJS.NodeJS.LTS) ou Python (winget install Python.Python.3.12) e rodar este instalador novamente."
    exit 1
}

$refResp = Invoke-RestMethod -Uri $ApiRef -Headers @{ "User-Agent" = "Kanex-Snowball-Installer/2.0" } -TimeoutSec 25
$sha = $refResp.object.sha
if ($sha -notmatch "^[0-9a-f]{40}$") { throw "Revisao oficial invalida recebida do GitHub." }

Write-Host ""
Write-Host "  Origem oficial : https://github.com/Kanexxxxx/Kanex-Snowball"
Write-Host "  Revisao fixada : $sha"
Write-Host "  Destino local  : $InstallRoot (usuario atual, sem administrador)"
$resp = Read-Host "  Autoriza baixar e instalar o comando 'snowball' dessa revisao oficial? [s/N]"
if ($resp.Trim().ToLower() -notin @("s", "sim")) {
    Write-Host "  Instalacao cancelada. Nenhuma alteracao foi feita." -ForegroundColor Yellow
    exit 1
}

New-Item -ItemType Directory -Force -Path $BinDir | Out-Null

if ($hasNode) {
    $cliUrl = "$RawBase/$sha/cli/snowball.mjs"
    $cliDest = Join-Path $InstallRoot "snowball.mjs"
    Invoke-WebRequest -UseBasicParsing -Uri $cliUrl -OutFile $cliDest -TimeoutSec 30
    $wrapper = "@echo off`r`nnode `"$cliDest`" %*`r`n"
    Set-Content -Path (Join-Path $BinDir "snowball.cmd") -Value $wrapper -Encoding ASCII
    Write-Host "  Modo instalado: CLI universal Node.js (funciona sem Python e sem Git)." -ForegroundColor Green
} else {
    $cliUrl = "$RawBase/$sha/setup/snowball.py"
    $cliDest = Join-Path $InstallRoot "snowball.py"
    Invoke-WebRequest -UseBasicParsing -Uri $cliUrl -OutFile $cliDest -TimeoutSec 30
    $wrapper = "@echo off`r`n$pyCmd `"$cliDest`" %*`r`n"
    Set-Content -Path (Join-Path $BinDir "snowball.cmd") -Value $wrapper -Encoding ASCII
    Write-Host "  Modo instalado: CLI Python ($pyCmd, funciona sem Git via HTTPS)." -ForegroundColor Green
}

$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($userPath -notlike "*$BinDir*") {
    $addPath = Read-Host "  Adicionar '$BinDir' ao PATH do seu usuario para usar 'snowball' em qualquer pasta? [S/n]"
    if ($addPath.Trim().ToLower() -notin @("n", "nao")) {
        [Environment]::SetEnvironmentVariable("Path", "$userPath;$BinDir", "User")
        $env:Path = "$env:Path;$BinDir"
        Write-Host "  PATH atualizado para o usuario atual." -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "  Pronto! Agora voce pode rodar em qualquer pasta:" -ForegroundColor Cyan
Write-Host "    snowball doctor"
Write-Host "    snowball init"
Write-Host "    snowball search `"criar um site com animacao`""
Write-Host ""
