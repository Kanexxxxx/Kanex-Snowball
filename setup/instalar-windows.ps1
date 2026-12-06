$ErrorActionPreference = 'Stop'
if (!(Get-Command winget -ErrorAction SilentlyContinue)) { throw 'Instale o Instalador de Aplicativo da Microsoft Store para usar winget.' }
$apps = [ordered]@{git='Git.Git';claude='Anthropic.ClaudeCode';python='Python.Python.3.12';ffmpeg='Gyan.FFmpeg';node='OpenJS.NodeJS.LTS';uv='astral-sh.uv';obsidian='Obsidian.Obsidian';code='Microsoft.VisualStudioCode'}
foreach ($nome in $apps.Keys) {
    if (Get-Command $nome -ErrorAction SilentlyContinue) { continue }
    winget list --exact --id $apps[$nome] --source winget --disable-interactivity *> $null
    if ($LASTEXITCODE -eq 0) { continue }
    if ((Read-Host "Instalar $($apps[$nome]) pelo winget? [s/N]") -eq 's') {
        winget install --exact --id $apps[$nome] --source winget
        if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar $nome. Consulte a mensagem do winget." }
    }
}
