# Deploy do agente Flux (Windows, servidor WINDOWS10GPU)

Mesmo molde das APIs voicebot e pharlab: uvicorn local + túnel Cloudflare nomeado + tarefas agendadas com supervisor.

| Item | Valor |
|---|---|
| URL pública | https://flux.multiagents.biz |
| API local | http://127.0.0.1:8003 (`/chat`, `/voice-chat`, `/health`, `/agents`, `/docs`) |
| Contrato | [../../API_FLUX.md](../../API_FLUX.md) |
| Modelo | `gemma3:12b` no Ollama local, `num_ctx` 8192, `keep_alive` -1m (o mesmo modelo da Claro e do Pharlab: não troca modelo na VRAM) |
| Voz | Whisper `small` na CPU (int8); XTTS v2 na GPU, carregado no 1º pedido com áudio e liberado após 10 min sem uso (~1,8 GB) |
| Voz clonada (pt) | `data/voice_samples/voz_ptbr_referencia.wav` (fora do git; cópia da referência da API da Claro). Sem o arquivo, usa a voz "Ana Florence" |
| venv | `C:\flux-venv\venv` (Python 3.10, fora do OneDrive), pacotes em `requirements-flux.txt` |
| Scripts/logs | `C:\flux-service\` (`logs\api.log`, `logs\tunnel.log`, UTF-16) |
| Túnel | `flux` (`C:\Users\Usuario\.cloudflared\flux.yml`) |
| Tarefas | `Flux-API`, `Flux-Tunnel` (gatilho no logon; a máquina tem logon automático) |
| Monitor | `C:\server-tools\monitor.ps1` verifica `flux (local)` e `flux (internet)` a cada 5 min |

## Reinstalar do zero

```powershell
# 1. venv (torch CUDA 12.8, coqui-tts, faster-whisper; ~6 GB)
& "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe" -m venv C:\flux-venv\venv
C:\flux-venv\venv\Scripts\python.exe -m pip install -r deploy\windows\requirements-flux.txt
# voz clonada em português (opcional; fora do git)
New-Item -ItemType Directory -Force data\voice_samples
Copy-Item <voicebot>\data\voice_samples\voz_ptbr_referencia.wav data\voice_samples\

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
- A agenda (`atd26_sessions_agenda.txt`) e as keynotes (`atd_knowledge_base.txt`) também são lidas direto de `data/shared/raw` (filtro por data/período/tema): trocar esses arquivos exige reiniciar a API.
- Variáveis da voz (em `start-api.ps1`): `FLUX_WHISPER_MODEL`, `FLUX_WHISPER_DEVICE`, `FLUX_TTS_IDLE_MINUTES` (0 = nunca libera a GPU), `FLUX_TTS_DEVICE`, `FLUX_TTS_SPEAKER`, `FLUX_TTS_SPEAKER_WAV`.
- Compatibilidade (igual à API da Claro): `api/flux_voice.py` aplica o shim `isin_mps_friendly` (coqui-tts 0.27 + transformers 5.x), `torch.load(weights_only=False)` e fallback do `torchaudio.load` para soundfile antes de importar o TTS. `import TTS` direto, sem isso, falha.
