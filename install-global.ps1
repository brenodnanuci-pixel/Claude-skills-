# Torna as skills deste repositorio globais no Claude Code (qualquer chat/pasta).
# Uso, dentro da pasta clonada:  powershell -ExecutionPolicy Bypass -File .\install-global.ps1
# Cria um atalho (junction) em %USERPROFILE%\.claude\skills para cada skill,
# entao um "git pull" aqui ja atualiza as skills globais.
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot '.claude\skills'
$dst = Join-Path $env:USERPROFILE '.claude\skills'
New-Item -ItemType Directory -Force -Path $dst | Out-Null

Get-ChildItem -Directory $src | ForEach-Object {
    $link = Join-Path $dst $_.Name
    if (Test-Path $link) {
        $item = Get-Item $link -Force
        if ($item.LinkType -eq 'Junction') { $item.Delete() }  # recria atalho antigo
        else { Write-Warning "$link ja existe e nao e atalho; pulei para nao apagar nada."; return }
    }
    New-Item -ItemType Junction -Path $link -Target $_.FullName | Out-Null
    Write-Host "OK  $($_.Name)"
}
Write-Host "`nPronto. Abra um chat novo no Claude Code e as skills aparecem em qualquer pasta."
