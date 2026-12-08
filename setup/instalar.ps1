# Instalador Universal Endurecido do Kanex Snowball para Windows (PowerShell 5.1 e 7, sem administrador)
# Fonte oficial (independente do GitHub Pages):
#   https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/setup/instalar.ps1
[CmdletBinding()]
param(
    [string]$Revisao = "",
    [string]$Sha256Esperado = "",
    [string]$InstallRoot = "",
    [switch]$Simular,
    [switch]$Forcar,
    [switch]$Sim,
    [switch]$ModoScript
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

# Garante TLS 1.2 no PowerShell 5.1 / .NET Framework 4.x
try {
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
} catch {}

$ApiBase = if ($env:SNOWBALL_API_BASE) { $env:SNOWBALL_API_BASE.TrimEnd("/") } else { "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball" }
$RawBase = if ($env:SNOWBALL_RAW_BASE) { $env:SNOWBALL_RAW_BASE.TrimEnd("/") } else { "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball" }
$UserAgent = "Kanex-Snowball-Installer/2.2"
$MaxScriptBytes = 2500000
$MaxReleaseBytes = 26214400

if (-not $InstallRoot) {
    $baseLocal = if ($env:LOCALAPPDATA) { $env:LOCALAPPDATA } else { Join-Path $env:USERPROFILE "AppData\Local" }
    $InstallRoot = Join-Path $baseLocal "KanexSnowball"
}
$InstallRoot = [System.IO.Path]::GetFullPath($InstallRoot)
$BinDir = Join-Path $InstallRoot "bin"

function Assert-NoSymlinkChain {
    param([string]$TargetPath)
    $full = [System.IO.Path]::GetFullPath($TargetPath)
    $root = [System.IO.Path]::GetPathRoot($full)
    $rel = $full.Substring($root.Length)
    $cur = $root
    foreach ($part in ($rel -split "[\\/]")) {
        if (-not $part) { continue }
        $cur = Join-Path $cur $part
        if (Test-Path -LiteralPath $cur) {
            $item = Get-Item -LiteralPath $cur -Force
            if ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
                throw "Link simbólico / junction não permitido no caminho de instalação: $cur"
            }
        }
    }
}

function Assert-InsideRoot {
    param([string]$RootDir, [string]$CandidatePath)
    $r = ([System.IO.Path]::GetFullPath($RootDir)).TrimEnd("\") + "\"
    $c = [System.IO.Path]::GetFullPath($CandidatePath)
    if (-not $c.StartsWith($r, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Tentativa de path traversal bloqueada: $CandidatePath fora de $RootDir"
    }
}

function Assert-InstallationFile {
    param([string]$Path)
    Assert-NoSymlinkChain -TargetPath $Path
    if ((Test-Path -LiteralPath $Path) -and -not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Era esperado um arquivo regular: $Path"
    }
}

function Get-NodeVersionOk {
    $cmd = Get-Command node -ErrorAction SilentlyContinue
    if (-not $cmd) { return @{ Ok = $false; Versao = "ausente" } }
    try {
        $vStr = (& node -v 2>$null).Trim()
        if ($vStr -match "^v(\d+)\.(\d+)\.(\d+)") {
            $major = [int]$Matches[1]
            return @{ Ok = ($major -ge 18); Versao = $vStr }
        }
    } catch {}
    return @{ Ok = $false; Versao = "indeterminada" }
}

function Get-PythonVersionOk {
    foreach ($cand in @("python", "py")) {
        $cmd = Get-Command $cand -ErrorAction SilentlyContinue
        if (-not $cmd) { continue }
        try {
            $out = (& $cand -c "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}.{sys.version_info[2]}')" 2>$null).Trim()
            if ($out -match "^(\d+)\.(\d+)\.(\d+)$") {
                $maj = [int]$Matches[1]; $min = [int]$Matches[2]
                if ($maj -gt 3 -or ($maj -eq 3 -and $min -ge 9)) {
                    return @{ Ok = $true; Cmd = $cand; Versao = $out }
                }
                return @{ Ok = $false; Cmd = $cand; Versao = "$out (exige >= 3.9)" }
            }
        } catch {}
    }
    return @{ Ok = $false; Cmd = $null; Versao = "ausente" }
}

function Invoke-DownloadLimited {
    param([string]$Uri, [string]$OutFile, [int]$MaxBytes)
    $req = [System.Net.HttpWebRequest]::Create($Uri)
    $req.UserAgent = $UserAgent
    $req.Timeout = 25000
    $req.ReadWriteTimeout = 25000
    $resp = $req.GetResponse()
    try {
        if ([int]$resp.StatusCode -ne 200) {
            throw "HTTP $([int]$resp.StatusCode) inesperado ao baixar $Uri"
        }
        $stream = $resp.GetResponseStream()
        $fs = [System.IO.File]::Create($OutFile)
        try {
            $buf = New-Object byte[] 16384
            $total = 0
            while (($n = $stream.Read($buf, 0, $buf.Length)) -gt 0) {
                $total += $n
                if ($total -gt $MaxBytes) {
                    throw "Download excedeu o limite seguro de $MaxBytes bytes: $Uri"
                }
                $fs.Write($buf, 0, $n)
            }
            if ($total -le 0) {
                throw "Download retornou arquivo vazio: $Uri"
            }
            return $total
        } finally {
            $fs.Dispose()
            $stream.Dispose()
        }
    } finally {
        $resp.Dispose()
    }
}

function Get-GitBlobSha1 {
    param([byte[]]$Bytes)
    $header = [System.Text.Encoding]::ASCII.GetBytes("blob $($Bytes.Length)`0")
    $sha1 = [System.Security.Cryptography.SHA1]::Create()
    try {
        $combined = New-Object byte[] ($header.Length + $Bytes.Length)
        [System.Buffer]::BlockCopy($header, 0, $combined, 0, $header.Length)
        [System.Buffer]::BlockCopy($Bytes, 0, $combined, $header.Length, $Bytes.Length)
        return ([System.BitConverter]::ToString($sha1.ComputeHash($combined)) -replace "-", "").ToLowerInvariant()
    } finally {
        $sha1.Dispose()
    }
}

function Get-BytesSha256 {
    param([byte[]]$Bytes)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($sha.ComputeHash($Bytes)) -replace "-", "").ToLowerInvariant()
    } finally {
        $sha.Dispose()
    }
}

Write-Host ""
Write-Host "  KANEX SNOWBALL | Instalador Universal (Windows)" -ForegroundColor Cyan

Assert-NoSymlinkChain -TargetPath $InstallRoot
Assert-NoSymlinkChain -TargetPath $BinDir

$nodeInfo = Get-NodeVersionOk
$pyInfo = Get-PythonVersionOk
$hasGit = [bool](Get-Command git -ErrorAction SilentlyContinue)
$arch = if ($env:PROCESSOR_ARCHITECTURE -match "ARM64") { "arm64" } else { "amd64" }

Write-Host ("  - Node.js (>= 18): " + $nodeInfo.Versao + ($(if ($nodeInfo.Ok) { " [OK]" } else { " [indisponivel/antigo]" })))
Write-Host ("  - Python (>= 3.9): " + $pyInfo.Versao + ($(if ($pyInfo.Ok) { " [OK]" } else { " [indisponivel/antigo]" })))
Write-Host ("  - Git (opcional):  " + ($(if ($hasGit) { "encontrado" } else { "nao encontrado" })))

# 1. Tenta localizar binário nativo de Release oficial no GitHub (independente do GitHub Pages)
$releasePkgUrl = $null
$releaseSumsUrl = $null
$releasePkgName = "snowball-windows-$arch.zip"
$releaseTag = $null
if (-not $ModoScript -and -not $Revisao) {
    try {
        $rel = Invoke-RestMethod -Uri "$ApiBase/releases/latest" -Headers @{ "User-Agent" = $UserAgent } -TimeoutSec 15
        if ($rel -and $rel.assets) {
            $pkgAsset = $rel.assets | Where-Object { $_.name -eq $releasePkgName } | Select-Object -First 1
            $sumAsset = $rel.assets | Where-Object { $_.name -eq "SHA256SUMS.txt" } | Select-Object -First 1
            if ($pkgAsset -and $sumAsset) {
                $releasePkgUrl = $pkgAsset.browser_download_url
                $releaseSumsUrl = $sumAsset.browser_download_url
                $releaseTag = $rel.tag_name
            }
        }
    } catch {}
}

$modo = ""
$targetRelPath = ""
$sha = ""

if ($releasePkgUrl) {
    $modo = "native-release"
} elseif ($nodeInfo.Ok) {
    $modo = "node"
    $targetRelPath = "cli/snowball.mjs"
} elseif ($pyInfo.Ok) {
    $modo = "python"
    $targetRelPath = "setup/snowball.pyz"
} else {
    Write-Host ""
    Write-Host "  Nenhuma Release binária publicada e nenhum runtime suportado (Node.js >= 18 ou Python >= 3.9) encontrado." -ForegroundColor Yellow
    Write-Host "  1) Modo Chat/Celular (zero instalação): https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/COMECE-AQUI.md"
    Write-Host "  2) Baixe o executavel portatil: https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/docs/INSTALACAO-UNIFICADA.md"
    exit 1
}

if ($modo -ne "native-release") {
    if ($Revisao) {
        if ($Revisao -notmatch "^[0-9a-f]{40}$") { throw "Parâmetro -Revisao inválido (esperado SHA de 40 hex)." }
        $sha = $Revisao
    } else {
        $refResp = Invoke-RestMethod -Uri "$ApiBase/git/ref/heads/main" -Headers @{ "User-Agent" = $UserAgent } -TimeoutSec 25
        $sha = $refResp.object.sha
        if ($sha -notmatch "^[0-9a-f]{40}$") { throw "Revisão inválida recebida do GitHub." }
    }
}

Write-Host ""
Write-Host "  Modo escolhido : $modo"
Write-Host "  Destino local  : $InstallRoot (perfil do usuário, sem depender da pasta atual)"
if ($modo -eq "native-release") {
    Write-Host "  Release oficial: $releaseTag ($releasePkgName + SHA256SUMS.txt)"
} else {
    Write-Host "  Revisão fixada : $sha ($targetRelPath)"
    Write-Host "  Nota honesta   : Git blob SHA-1 + SHA-256 validam integridade contra o GitHub, mas não substituem assinatura PGP/SSH offline." -ForegroundColor Gray
}

if ($Simular) {
    Write-Host "  Simulação concluída: nenhum arquivo foi gravado." -ForegroundColor Green
    exit 0
}

if (-not $Sim) {
    $resp = Read-Host "  Autoriza baixar, validar hashes e instalar o comando 'snowball'? [s/N]"
    if ($resp.Trim().ToLower() -notin @("s", "sim")) {
        Write-Host "  Instalação cancelada. Nenhuma alteração foi feita." -ForegroundColor Yellow
        exit 1
    }
}

$wrapperPath = Join-Path $BinDir "snowball.cmd"
Assert-InstallationFile -Path $wrapperPath
if ((Test-Path -LiteralPath $wrapperPath) -and -not $Forcar) {
    $existingContent = Get-Content -LiteralPath $wrapperPath -Raw -ErrorAction SilentlyContinue
    if ($existingContent -notmatch "KANEX-SNOWBALL-MANAGED") {
        throw "Arquivo '$wrapperPath' já existe e não pertence ao Kanex Snowball. Use -Forcar somente se desejar substituí-lo."
    }
}

# Todos os arquivos temporários ficam exclusivamente em %TEMP%, nunca na pasta atual (seguro mesmo em System32)
$stageDir = Join-Path ([System.IO.Path]::GetTempPath()) ("snowball-inst-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $stageDir | Out-Null

try {
    New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
    Assert-NoSymlinkChain -TargetPath $InstallRoot
    Assert-NoSymlinkChain -TargetPath $BinDir

    if ($modo -eq "native-release") {
        $sumsFile = Join-Path $stageDir "SHA256SUMS.txt"
        $zipFile = Join-Path $stageDir $releasePkgName
        [void](Invoke-DownloadLimited -Uri $releaseSumsUrl -OutFile $sumsFile -MaxBytes 262144)
        [void](Invoke-DownloadLimited -Uri $releasePkgUrl -OutFile $zipFile -MaxBytes $MaxReleaseBytes)

        $expectedLine = Get-Content -LiteralPath $sumsFile | Where-Object { $_ -match "\s+\*?$([regex]::Escape($releasePkgName))$" } | Select-Object -First 1
        if (-not $expectedLine) { throw "Checksum para $releasePkgName ausente em SHA256SUMS.txt." }
        $expectedHash = ($expectedLine.Trim() -split "\s+")[0].ToLowerInvariant()
        $actualHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipFile).Hash.ToLowerInvariant()
        if ($actualHash -ne $expectedHash) {
            throw "Falha de integridade SHA-256 no pacote da Release ($actualHash != $expectedHash)."
        }
        if ($Sha256Esperado -and ($actualHash -ne $Sha256Esperado.ToLowerInvariant())) {
            throw "SHA-256 difere do parâmetro -Sha256Esperado informado."
        }

        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zip = [System.IO.Compression.ZipFile]::OpenRead($zipFile)
        try {
            $exeEntry = $null
            foreach ($entry in $zip.Entries) {
                if ($entry.FullName -match "(^|[\\/])\.\.([\\/]|$)" -or $entry.FullName -match "^[\\/]" -or $entry.FullName -match ":") {
                    throw "Entrada insegura (path traversal) detectada no arquivo zip: $($entry.FullName)"
                }
                if ($entry.FullName -ceq "snowball.exe") {
                    if ($exeEntry -or $entry.Length -lt 1 -or $entry.Length -gt $MaxReleaseBytes) {
                        throw "Entrada snowball.exe duplicada ou com tamanho inválido."
                    }
                    $exeEntry = $entry
                }
            }
            if (-not $exeEntry) { throw "Binário snowball.exe não encontrado no pacote da Release." }
            $stagedBin = Join-Path $stageDir "snowball.exe"
            [System.IO.Compression.ZipFileExtensions]::ExtractToFile($exeEntry, $stagedBin, $true)
        } finally {
            $zip.Dispose()
        }
        $finalBin = Join-Path $BinDir "snowball.exe"
        $binReceipt = Join-Path $BinDir "snowball.exe.sha256"
        Assert-InsideRoot -RootDir $InstallRoot -CandidatePath $finalBin
        Assert-InstallationFile -Path $finalBin
        Assert-InstallationFile -Path $binReceipt
        $binHash = (Get-FileHash -LiteralPath $stagedBin).Hash
        $hasReceipt = Test-Path -LiteralPath $binReceipt
        $receipt = if ($hasReceipt) {
            Get-Content -LiteralPath $binReceipt -Raw
        }
        if ($hasReceipt -and -not $Forcar -and $receipt -notmatch '^KANEX-SNOWBALL-MANAGED sha256=[0-9a-f]{64}\s*$') {
            throw "O recibo de destino pertence a outro programa: $binReceipt"
        }
        if ((Test-Path -LiteralPath $finalBin) -and -not $Forcar) {
            $installedHash = (Get-FileHash -LiteralPath $finalBin).Hash
            $managed = $receipt -and ($receipt.Trim() -eq "KANEX-SNOWBALL-MANAGED sha256=$installedHash")
            if ($installedHash -ne $binHash -and -not $managed) {
                throw "O executável de destino já existe. Guarde uma cópia e use -Forcar para substituí-lo."
            }
        }
        $stagedReceipt = Join-Path $stageDir "snowball.exe.sha256"
        Set-Content -LiteralPath $stagedReceipt -Value "KANEX-SNOWBALL-MANAGED sha256=$binHash" -Encoding ASCII
        Move-Item -LiteralPath $stagedBin -Destination $finalBin -Force
        Move-Item -LiteralPath $stagedReceipt -Destination $binReceipt -Force
        Write-Host "  Binário nativo verificado (SHA-256: $actualHash) instalado em $finalBin" -ForegroundColor Green
    } else {
        $meta = Invoke-RestMethod -Uri "$ApiBase/contents/${targetRelPath}?ref=$sha" -Headers @{ "User-Agent" = $UserAgent } -TimeoutSec 25
        if ($meta.type -ne "file" -or $meta.sha -notmatch "^[0-9a-f]{40}$" -or [int]$meta.size -le 0 -or [int]$meta.size -gt $MaxScriptBytes) {
            throw "Metadados inválidos ou tamanho fora do limite para $targetRelPath."
        }
        $stagedFile = Join-Path $stageDir "cli-payload"
        $downloaded = Invoke-DownloadLimited -Uri "$RawBase/$sha/$targetRelPath" -OutFile $stagedFile -MaxBytes ([int]$meta.size)
        $bytes = [System.IO.File]::ReadAllBytes($stagedFile)
        $blobSha1 = Get-GitBlobSha1 -Bytes $bytes
        $sha256 = Get-BytesSha256 -Bytes $bytes
        if ($downloaded -ne [int]$meta.size -or $blobSha1 -ne $meta.sha) {
            throw "Falha de integridade: tamanho ou blob SHA-1 divergente ($blobSha1 != $($meta.sha))."
        }
        if ($Sha256Esperado -and ($sha256 -ne $Sha256Esperado.ToLowerInvariant())) {
            throw "SHA-256 calculado ($sha256) diverge de -Sha256Esperado ($Sha256Esperado)."
        }

        $destName = if ($modo -eq "node") { "snowball.mjs" } else { "snowball.pyz" }
        $cliDest = Join-Path $InstallRoot $destName
        Assert-InsideRoot -RootDir $InstallRoot -CandidatePath $cliDest
        Assert-InstallationFile -Path $cliDest
        if ((Test-Path -LiteralPath $cliDest) -and -not $Forcar) {
            $hashExistente = (Get-FileHash -LiteralPath $cliDest).Hash
            $gerenciado = (Test-Path -LiteralPath $wrapperPath) -and
                ((Get-Content -LiteralPath $wrapperPath -Raw) -match "KANEX-SNOWBALL-MANAGED sha256=$hashExistente ")
            if (-not $gerenciado) { throw "Arquivo de destino já existe e foi preservado: $cliDest" }
        }
        Move-Item -LiteralPath $stagedFile -Destination $cliDest -Force

        $stagedWrap = Join-Path $stageDir "snowball.cmd"
        # O caminho do perfil pode conter acentos. %~dp0 aponta ao diretório do próprio launcher.
        $runner = if ($modo -eq "node") { "node `"%~dp0..\$destName`" %*" } else { "$($pyInfo.Cmd) -I `"%~dp0..\$destName`" %*" }
        $wrapperBody = "@echo off`r`nREM KANEX-SNOWBALL-MANAGED sha256=$sha256 rev=$sha`r`n$runner`r`n"
        Set-Content -LiteralPath $stagedWrap -Value $wrapperBody -Encoding ASCII
        Assert-InsideRoot -RootDir $InstallRoot -CandidatePath $wrapperPath
        Move-Item -LiteralPath $stagedWrap -Destination $wrapperPath -Force

        Write-Host "  Verificado: Git blob SHA-1 = $blobSha1" -ForegroundColor Green
        Write-Host "  Verificado: SHA-256        = $sha256" -ForegroundColor Green
    }
} finally {
    if (Test-Path -LiteralPath $stageDir) {
        Remove-Item -LiteralPath $stageDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}

$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if (-not $Sim -and (($userPath -split ";") -notcontains $BinDir)) {
    $addPath = Read-Host "  Adicionar '$BinDir' ao PATH do usuário atual? [S/n]"
    if ($addPath.Trim().ToLower() -notin @("n", "nao")) {
        [Environment]::SetEnvironmentVariable("Path", "$userPath;$BinDir", "User")
        $env:Path = "$env:Path;$BinDir"
    }
}

Write-Host ""
$installedCommand = if ($modo -eq "native-release") { $finalBin } else { $wrapperPath }
$escapedCommand = $installedCommand.Replace("'", "''")
Write-Host "  Instalação íntegra concluída. Execute: & '$escapedCommand' doctor" -ForegroundColor Cyan
