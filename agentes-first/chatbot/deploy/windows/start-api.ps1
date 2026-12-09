# Supervisor: se o uvicorn sair por qualquer motivo, sobe de novo em 5s.
# (O "reiniciar em caso de falha" da tarefa agendada nao pega saida do processo filho.)
$env:PYTHONIOENCODING = "utf-8"
# Mesmo molde da API da Claro (voicebot): CORS liberado. Tem prioridade sobre o .env do projeto.
$env:CORS_ORIGINS = "*"
$env:DEFAULT_AGENT_ID = "flux"
Set-Location "C:\Users\Usuario\OneDrive\Documents\FLUX\agentes-with-flux\agentes-first\chatbot"
$log = "C:\flux-service\logs\api.log"
while ($true) {
    if ((Test-Path $log) -and (Get-Item $log).Length -gt 50MB) { Move-Item $log "$log.old" -Force }
    "$(Get-Date -Format s) supervisor: iniciando API" | Out-File $log -Append -Encoding unicode
    & "C:\flux-venv\venv\Scripts\python.exe" -m uvicorn api.main:app --host 127.0.0.1 --port 8003 *>> $log
    "$(Get-Date -Format s) supervisor: API saiu (codigo $LASTEXITCODE), reiniciando em 5s" | Out-File $log -Append -Encoding unicode
    Start-Sleep 5
}
