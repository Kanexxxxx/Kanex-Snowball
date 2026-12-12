# Instalador do Kanex Snowball para Windows (PowerShell 5.1 e 7, sem administrador).
#
# Uso publico, numa linha (o arquivo vem anexado a propria Release, junto dos binarios):
#   irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1 | iex
#
# Tambem funciona baixado: .\instalar.ps1 [-Simular] [-InstallRoot <pasta>] [-Sim] [-Forcar]
#   -Sim     modo automacao: nao pergunta nada e nao altera o PATH.
#   -Simular mostra o plano e nao grava nada.
# Tudo roda num escopo proprio: nao usa `exit` (que fecharia a janela do `iex`)
# e nao deixa StrictMode nem ErrorActionPreference na sessao de quem colou o comando.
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

& {
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
Set-StrictMode -Version Latest

# Garante TLS 1.2 no PowerShell 5.1 / .NET Framework 4.x
try {
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
} catch {}

$ApiBase = if ($env:SNOWBALL_API_BASE) { $env:SNOWBALL_API_BASE.TrimEnd("/") } else { "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball" }
$RawBase = if ($env:SNOWBALL_RAW_BASE) { $env:SNOWBALL_RAW_BASE.TrimEnd("/") } else { "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball" }
# Caminhos sem a API REST (que aceita so 60 consultas por hora por IP sem login):
# a pagina de Releases e o Git por HTTP.
$ReleasesUrl = if ($env:SNOWBALL_RELEASES_URL) { $env:SNOWBALL_RELEASES_URL.TrimEnd("/") } else { "https://github.com/Kanexxxxx/Kanex-Snowball/releases" }
$GitBase = if ($env:SNOWBALL_GIT_BASE) { $env:SNOWBALL_GIT_BASE.TrimEnd("/") } else { "https://github.com/Kanexxxxx/Kanex-Snowball" }
$UserAgent = "Kanex-Snowball-Installer/2.4"
$MaxScriptBytes = 2500000
$MaxReleaseBytes = 26214400

if (-not $InstallRoot) {
    $baseLocal = if ($env:LOCALAPPDATA) { $env:LOCALAPPDATA } else { Join-Path $env:USERPROFILE "AppData\Local" }
    $InstallRoot = if ($env:SNOWBALL_INSTALL_DIR) { $env:SNOWBALL_INSTALL_DIR } else { Join-Path $baseLocal "KanexSnowball" }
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
                throw "Link simbolico / junction nao permitido no caminho de instalacao: $cur"
            }
        }
    }
}

function Assert-InsideRoot {
    param([string]$RootDir, [string]$CandidatePath)
    $sep = [System.IO.Path]::DirectorySeparatorChar
    $r = ([System.IO.Path]::GetFullPath($RootDir)).TrimEnd($sep) + $sep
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

function Get-TextLimited {
    param([string]$Uri, [int]$MaxBytes)
    $req = [System.Net.HttpWebRequest]::Create($Uri)
    $req.UserAgent = $UserAgent
    $req.Timeout = 15000
    $req.ReadWriteTimeout = 15000
    $resp = $req.GetResponse()
    try {
        if ([int]$resp.StatusCode -ne 200) {
            throw "HTTP $([int]$resp.StatusCode) inesperado ao consultar $Uri"
        }
        $stream = $resp.GetResponseStream()
        $ms = New-Object System.IO.MemoryStream
        try {
            $buf = New-Object byte[] 16384
            while (($n = $stream.Read($buf, 0, $buf.Length)) -gt 0) {
                if (($ms.Length + $n) -gt $MaxBytes) {
                    throw "Resposta acima do limite seguro de $MaxBytes bytes: $Uri"
                }
                $ms.Write($buf, 0, $n)
            }
            return [System.Text.Encoding]::UTF8.GetString($ms.ToArray())
        } finally {
            $ms.Dispose()
            $stream.Dispose()
        }
    } finally {
        $resp.Dispose()
    }
}

function Get-LatestReleaseTag {
    # /releases/latest redireciona para /releases/tag/<versao>: le so o endereco, sem seguir.
    $req = [System.Net.HttpWebRequest]::Create("$ReleasesUrl/latest")
    $req.UserAgent = $UserAgent
    $req.AllowAutoRedirect = $false
    $req.Timeout = 15000
    $req.ReadWriteTimeout = 15000
    try {
        $resp = $req.GetResponse()
    } catch [System.Net.WebException] {
        $resp = $_.Exception.Response
        if (-not $resp) { throw }
    }
    try {
        $code = [int]$resp.StatusCode
        $loc = [string]$resp.Headers["Location"]
    } finally {
        $resp.Dispose()
    }
    if ($code -lt 300 -or $code -ge 400 -or -not $loc) { return $null }
    if ($loc -match "/releases/tag/([^/?#]+)$") {
        $tag = $Matches[1]
        if ($tag -cmatch "^v[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$") { return $tag }
    }
    return $null
}

function Get-MainRevisionViaGit {
    # Anuncio de refs do Git por HTTP (o mesmo que o `git clone` le), sem a API REST.
    $advert = Get-TextLimited -Uri "$GitBase/info/refs?service=git-upload-pack" -MaxBytes 1000000
    foreach ($line in ($advert -split "`n")) {
        if ($line -cmatch "([0-9a-f]{40}) refs/heads/main(`0.*)?$") { return $Matches[1] }
    }
    throw "refs/heads/main nao encontrada na resposta do Git."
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
Write-Host "  Kanex Snowball" -ForegroundColor Cyan
Write-Host "  Coragem e colocar uma ideia a prova e aprender antes que o medo decida por voce." -ForegroundColor DarkGray

Assert-NoSymlinkChain -TargetPath $InstallRoot
Assert-NoSymlinkChain -TargetPath $BinDir

$nodeInfo = Get-NodeVersionOk
$pyInfo = Get-PythonVersionOk
$hasGit = [bool](Get-Command git -ErrorAction SilentlyContinue)
$arch = if ($env:PROCESSOR_ARCHITECTURE -match "ARM64") { "arm64" } else { "amd64" }

Write-Host ("  - Node.js (>= 18): " + $nodeInfo.Versao + ($(if ($nodeInfo.Ok) { " [OK]" } else { " [indisponivel/antigo]" })))
Write-Host ("  - Python (>= 3.9): " + $pyInfo.Versao + ($(if ($pyInfo.Ok) { " [OK]" } else { " [indisponivel/antigo]" })))
Write-Host ("  - Git (opcional):  " + ($(if ($hasGit) { "encontrado" } else { "nao encontrado" })))

# 1. Tenta localizar binario nativo de Release oficial no GitHub (independente do GitHub Pages)
$releasePkgUrl = $null
$releaseSumsUrl = $null
$releasePkgName = "snowball-windows-$arch.zip"
$releaseTag = $null
if (-not $ModoScript -and -not $Revisao) {
    # 1a. Pagina de Releases: funciona mesmo quando a API recusa por limite de consultas.
    try {
        $tag = Get-LatestReleaseTag
        if ($tag) {
            $tagBase = "$ReleasesUrl/download/$tag"
            $sums = Get-TextLimited -Uri "$tagBase/SHA256SUMS.txt" -MaxBytes 262144
            if ($sums -match "(?m)^[0-9a-fA-F]{64}\s+\*?$([regex]::Escape($releasePkgName))\s*$") {
                $releasePkgUrl = "$tagBase/$releasePkgName"
                $releaseSumsUrl = "$tagBase/SHA256SUMS.txt"
                $releaseTag = $tag
            }
        }
    } catch {}
    # 1b. API REST, como segunda opcao.
    if (-not $releasePkgUrl) {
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
    Write-Host "  Nenhuma Release binaria publicada e nenhum runtime suportado (Node.js >= 18 ou Python >= 3.9) encontrado." -ForegroundColor Yellow
    Write-Host "  1) Modo Chat/Celular (zero instalacao): https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/docs/comecar/comece-aqui.md"
    Write-Host "  2) Baixe o executavel portatil: https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/docs/comecar/instalacao.md"
    throw "Nada foi instalado: falta uma Release publicada ou um runtime (Node.js >= 18 ou Python >= 3.9)."
}

if ($modo -ne "native-release") {
    if ($Revisao) {
        if ($Revisao -notmatch "^[0-9a-f]{40}$") { throw "Parametro -Revisao invalido (esperado SHA de 40 hex)." }
        $sha = $Revisao
    } else {
        try {
            $refResp = Invoke-RestMethod -Uri "$ApiBase/git/ref/heads/main" -Headers @{ "User-Agent" = $UserAgent } -TimeoutSec 25
            $sha = [string]$refResp.object.sha
        } catch {}
        if ($sha -notmatch "^[0-9a-f]{40}$") { $sha = Get-MainRevisionViaGit }
        if ($sha -notmatch "^[0-9a-f]{40}$") { throw "Revisao invalida recebida do GitHub." }
    }
}

Write-Host ""
Write-Host "  Modo escolhido : $modo"
Write-Host "  Destino local  : $InstallRoot (perfil do usuario, sem depender da pasta atual)"
if ($modo -eq "native-release") {
    Write-Host "  Release oficial: $releaseTag ($releasePkgName + SHA256SUMS.txt)"
} else {
    Write-Host "  Revisao fixada : $sha ($targetRelPath)"
    Write-Host "  Nota honesta   : Git blob SHA-1 + SHA-256 validam integridade contra o GitHub, mas nao substituem assinatura PGP/SSH offline." -ForegroundColor Gray
}

if ($Simular) {
    Write-Host "  Simulacao concluida: nenhum arquivo foi gravado." -ForegroundColor Green
    return
}

$wrapperPath = Join-Path $BinDir "snowball.cmd"
Assert-InstallationFile -Path $wrapperPath
if ((Test-Path -LiteralPath $wrapperPath) -and -not $Forcar) {
    $existingContent = Get-Content -LiteralPath $wrapperPath -Raw -ErrorAction SilentlyContinue
    if ($existingContent -notmatch "KANEX-SNOWBALL-MANAGED") {
        throw "Arquivo '$wrapperPath' ja existe e nao pertence ao Kanex Snowball. Use -Forcar somente se desejar substitui-lo."
    }
}

# Todos os arquivos temporarios ficam exclusivamente em %TEMP%, nunca na pasta atual (seguro mesmo em System32)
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
            throw "SHA-256 difere do parametro -Sha256Esperado informado."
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
                        throw "Entrada snowball.exe duplicada ou com tamanho invalido."
                    }
                    $exeEntry = $entry
                }
            }
            if (-not $exeEntry) { throw "Binario snowball.exe nao encontrado no pacote da Release." }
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
                throw "O executavel de destino ja existe. Guarde uma copia e use -Forcar para substitui-lo."
            }
        }
        $stagedReceipt = Join-Path $stageDir "snowball.exe.sha256"
        Set-Content -LiteralPath $stagedReceipt -Value "KANEX-SNOWBALL-MANAGED sha256=$binHash" -Encoding ASCII
        Move-Item -LiteralPath $stagedBin -Destination $finalBin -Force
        Move-Item -LiteralPath $stagedReceipt -Destination $binReceipt -Force
        Write-Host "  Binario nativo verificado (SHA-256: $actualHash) instalado em $finalBin" -ForegroundColor Green
    } else {
        $meta = $null
        try {
            $meta = Invoke-RestMethod -Uri "$ApiBase/contents/${targetRelPath}?ref=$sha" -Headers @{ "User-Agent" = $UserAgent } -TimeoutSec 25
        } catch {}
        $stagedFile = Join-Path $stageDir "cli-payload"
        if ($meta) {
            if ($meta.type -ne "file" -or $meta.sha -notmatch "^[0-9a-f]{40}$" -or [int]$meta.size -le 0 -or [int]$meta.size -gt $MaxScriptBytes) {
                throw "Metadados invalidos ou tamanho fora do limite para $targetRelPath."
            }
            $downloaded = Invoke-DownloadLimited -Uri "$RawBase/$sha/$targetRelPath" -OutFile $stagedFile -MaxBytes ([int]$meta.size)
        } else {
            # A API recusou (limite por IP): baixa da revisao fixada, com o teto de tamanho.
            $downloaded = Invoke-DownloadLimited -Uri "$RawBase/$sha/$targetRelPath" -OutFile $stagedFile -MaxBytes $MaxScriptBytes
            Write-Host "  Aviso: a API do GitHub nao respondeu, entao o blob SHA-1 nao foi comparado com ela." -ForegroundColor Yellow
            Write-Host "         A revisao continua fixada e o download veio por HTTPS. Para conferir o arquivo, use -Sha256Esperado." -ForegroundColor Yellow
        }
        $bytes = [System.IO.File]::ReadAllBytes($stagedFile)
        $blobSha1 = Get-GitBlobSha1 -Bytes $bytes
        $sha256 = Get-BytesSha256 -Bytes $bytes
        if ($meta -and ($downloaded -ne [int]$meta.size -or $blobSha1 -ne $meta.sha)) {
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
            if (-not $gerenciado) { throw "Arquivo de destino ja existe e foi preservado: $cliDest" }
        }
        Move-Item -LiteralPath $stagedFile -Destination $cliDest -Force

        $stagedWrap = Join-Path $stageDir "snowball.cmd"
        # O caminho do perfil pode conter acentos. %~dp0 aponta ao diretorio do proprio launcher.
        $runner = if ($modo -eq "node") { "node `"%~dp0..\$destName`" %*" } else { "$($pyInfo.Cmd) -I `"%~dp0..\$destName`" %*" }
        $wrapperBody = "@echo off`r`nREM KANEX-SNOWBALL-MANAGED sha256=$sha256 rev=$sha`r`n$runner`r`n"
        Set-Content -LiteralPath $stagedWrap -Value $wrapperBody -Encoding ASCII
        Assert-InsideRoot -RootDir $InstallRoot -CandidatePath $wrapperPath
        Move-Item -LiteralPath $stagedWrap -Destination $wrapperPath -Force

        $blobRotulo = if ($meta) { "Verificado: Git blob SHA-1" } else { "Calculado:  Git blob SHA-1" }
        Write-Host "  $blobRotulo = $blobSha1" -ForegroundColor Green
        $shaRotulo = if ($meta -or $Sha256Esperado) { "Verificado: SHA-256       " } else { "Calculado:  SHA-256       " }
        Write-Host "  $shaRotulo = $sha256" -ForegroundColor Green
    }
} finally {
    if (Test-Path -LiteralPath $stageDir) {
        Remove-Item -LiteralPath $stageDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}

# PATH do usuario (sem administrador), como fazem os instaladores do Claude Code e do Codex.
# -Sim e o modo automacao/testes: nao toca no PATH.
$noPath = $false
if (-not $Sim) {
    # Le e grava o valor bruto no registro para preservar entradas como %USERPROFILE% (REG_EXPAND_SZ).
    $envKey = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey("Environment", $true)
    try {
        $userPath = [string]$envKey.GetValue("Path", "", [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
        $parts = @($userPath -split ";" | Where-Object { $_ })
        if ($parts -notcontains $BinDir) {
            $envKey.SetValue("Path", ((@($parts) + $BinDir) -join ";"), [Microsoft.Win32.RegistryValueKind]::ExpandString)
            # Avisa o Windows (Explorer e terminais novos) de que o ambiente mudou.
            [Environment]::SetEnvironmentVariable("KANEX_SNOWBALL_BIN", $BinDir, "User")
        }
    } finally {
        $envKey.Close()
    }
    if (($env:Path -split ";") -notcontains $BinDir) { $env:Path = "$BinDir;$env:Path" }
} else {
    $noPath = $true
}

Write-Host ""
$installedCommand = if ($modo -eq "native-release") { $finalBin } else { $wrapperPath }
if ($noPath) {
    $escapedCommand = $installedCommand.Replace("'", "''")
    Write-Host "  Pronto. Execute: & '$escapedCommand' doctor" -ForegroundColor Cyan
} else {
    Write-Host "  Pronto. O comando 'snowball' ja funciona nesta janela e nas proximas." -ForegroundColor Green
    Write-Host ""
    Write-Host "    snowball doctor        confere o seu computador" -ForegroundColor Cyan
    Write-Host "    snowball search ""sua ideia""   encontra skills, especialistas e pacotes" -ForegroundColor Cyan
}
}
