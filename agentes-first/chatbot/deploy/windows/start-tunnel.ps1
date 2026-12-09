# Supervisor: se o cloudflared sair por qualquer motivo, sobe de novo em 5s.
$log = "C:\flux-service\logs\tunnel.log"
while ($true) {
    if ((Test-Path $log) -and (Get-Item $log).Length -gt 20MB) { Move-Item $log "$log.old" -Force }
    "$(Get-Date -Format s) supervisor: iniciando cloudflared" | Out-File $log -Append -Encoding unicode
    & "C:\Program Files (x86)\cloudflared\cloudflared.exe" --config "C:\Users\Usuario\.cloudflared\flux.yml" --no-autoupdate tunnel run flux *>> $log
    "$(Get-Date -Format s) supervisor: cloudflared saiu (codigo $LASTEXITCODE), reiniciando em 5s" | Out-File $log -Append -Encoding unicode
    Start-Sleep 5
}
