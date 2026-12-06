$itens = [ordered]@{git='versionamento';claude='Diretor';python='ferramentas';ffmpeg='montagem';ffprobe='QA';node='hooks opcionais';uv='Python opcional';obsidian='notas opcionais';code='editor opcional';blender='3D opcional'}
foreach ($nome in $itens.Keys) {
    $cmd = Get-Command $nome -ErrorAction SilentlyContinue
    $estado = if ($cmd) { 'disponivel no PATH' } else { 'fora do PATH ou ausente' }
    Write-Output ("{0,-10} {1,-25} {2}" -f $nome,$estado,$itens[$nome])
}

if (Get-Command python -ErrorAction SilentlyContinue) {
    & python (Join-Path $PSScriptRoot '../ferramentas/ambiente.py')
} else {
    Get-CimInstance Win32_OperatingSystem | Select-Object Caption,OSArchitecture,TotalVisibleMemorySize
    Get-CimInstance Win32_VideoController | Select-Object Name
}
