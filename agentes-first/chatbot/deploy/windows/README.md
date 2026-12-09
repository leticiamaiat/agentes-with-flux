# Deploy do agente Flux (Windows, servidor WINDOWS10GPU)

Mesmo molde das APIs voicebot e pharlab: uvicorn local + túnel Cloudflare nomeado + tarefas agendadas com supervisor.

| Item | Valor |
|---|---|
| URL pública | https://flux.multiagents.biz |
| API local | http://127.0.0.1:8003 (`/chat`, `/health`, `/agents`) |
| Modelo | `gemma4:12b` no Ollama local (`think: false`) |
| venv | `C:\flux-venv\venv` (Python 3.10, fora do OneDrive) |
| Scripts/logs | `C:\flux-service\` (`logs\api.log`, `logs\tunnel.log`, UTF-16) |
| Túnel | `flux` (`C:\Users\Usuario\.cloudflared\flux.yml`) |
| Tarefas | `Flux-API`, `Flux-Tunnel` (gatilho no logon; a máquina tem logon automático) |
| Monitor | `C:\server-tools\monitor.ps1` verifica `flux (local)` e `flux (internet)` a cada 5 min |

## Reinstalar do zero

```powershell
# 1. venv
& "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe" -m venv C:\flux-venv\venv
C:\flux-venv\venv\Scripts\python.exe -m pip install "chromadb==1.5.9" "sentence-transformers==5.6.0" pypdf python-docx tqdm fastapi uvicorn requests python-dotenv

# 2. ingestão (arquivos em data/shared/raw, fora do git)
cd agentes-first\chatbot
$env:PYTHONIOENCODING = "utf-8"
C:\flux-venv\venv\Scripts\python.exe ingest\ingest_multi.py flux

# 3. scripts
New-Item -ItemType Directory -Force C:\flux-service\logs
Copy-Item deploy\windows\start-*.ps1 C:\flux-service\
Copy-Item deploy\windows\flux.yml $env:USERPROFILE\.cloudflared\

# 4. túnel (já criado). Para recriar: SEMPRE com --config, senão o route dns
#    usa o config.yml padrão (túnel do voicebot).
#   cloudflared tunnel create flux   -> atualizar o id em flux.yml
#   cloudflared --config $env:USERPROFILE\.cloudflared\flux.yml tunnel route dns --overwrite-dns flux flux.multiagents.biz

# 5. tarefas: clonar as do Pharlab trocando o caminho do script
foreach ($p in @(@('Pharlab-API','Flux-API','C:\pharlab-service\start-api.ps1','C:\flux-service\start-api.ps1'),
                 @('Pharlab-Tunnel','Flux-Tunnel','C:\pharlab-service\start-tunnel.ps1','C:\flux-service\start-tunnel.ps1'))) {
  $xml = (Export-ScheduledTask -TaskName $p[0]).Replace($p[2], $p[3])
  Register-ScheduledTask -TaskName $p[1] -Xml $xml | Out-Null
  Start-ScheduledTask -TaskName $p[1]
}
```

## Operação

- Reiniciar a API após mudar código/config: encerrar o `python` da porta 8003; o supervisor sobe de novo em 5 s.
- `agents_config.json` inválido derruba a API em loop (ver `C:\flux-service\logs\api.log`).
- Reingestão: rodar o passo 2 de novo (apaga e recria `vectorstore/flux`) e reiniciar a API.
