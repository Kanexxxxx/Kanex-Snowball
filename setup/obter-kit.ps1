param([Parameter(Mandatory)][string]$Destino,[string[]]$Pacotes=@('canal-dark'),[ValidateSet('canal','jogo','geral')][string]$Tipo='canal')
$ErrorActionPreference='Stop'
if (!(Get-Command git -ErrorAction SilentlyContinue)) {throw 'Instale Git ou use Download ZIP no GitHub.'}
function Git-Ok {
    & git @args
    if ($LASTEXITCODE -ne 0) {throw 'Git falhou. Consulte a mensagem acima.'}
}
if (Test-Path -LiteralPath $Destino) {throw 'Escolha um diretório novo para o kit.'}
foreach ($pacote in $Pacotes) {
    if ($pacote -notmatch '^[a-z0-9-]+$') {throw 'Escolha um nome simples de pacote.'}
}
Git-Ok clone --filter=blob:none --no-checkout https://github.com/Kanexxxxx/Kanex-Snowball.git $Destino
Git-Ok -C $Destino sparse-checkout set --no-cone '/*' '!/skills/*/' '!/exemplos/' '!/recursos/agentes/*' '!/ferramentas/xinka/' '!/modelos/jogos/' '!/recursos/inventario-nomes.csv' '/templates/' '/docs/'
Git-Ok -C $Destino checkout main
$agentes = Get-Content -LiteralPath "$Destino/pacotes/agentes.json" -Raw | ConvertFrom-Json
$caminhos = @()
foreach ($pacote in $Pacotes) {
    $skills = Get-Content -LiteralPath "$Destino/pacotes/$pacote.txt" | ForEach-Object {$_.Trim()} | Where-Object {$_ -and !$_.StartsWith('#')}
    foreach ($skill in $skills) {
        if ($skill -notmatch '^[a-z0-9-]+$') {throw 'Entrada de skill inválida.'}
        $caminhos += "/skills/$skill/"
    }
    $propriedade = $agentes.PSObject.Properties[$pacote]
    if ($propriedade) { $caminhos += @($propriedade.Value | ForEach-Object {"/recursos/agentes/$_.md"}) }
    if ($pacote -eq 'quadrinhos-dublados') { $caminhos += '/ferramentas/xinka/' }
}
if ($Tipo -eq 'jogo') { $caminhos += '/modelos/jogos/' }
if ($caminhos) { Git-Ok -C $Destino sparse-checkout add @caminhos }
Write-Output "Kit seletivo pronto. Abra COMECE-AQUI.md em $Destino e escolha um dos pacotes baixados."
