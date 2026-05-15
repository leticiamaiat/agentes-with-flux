#  Guia de Teste Rápido - Voicebot

##  Situação Atual

O voicebot **NÃO está na VM**. Ele foi desenvolvido para rodar **100% localmente** na sua máquina.

##  Status da Implementação

-  Código desenvolvido
-  Arquitetura definida (100% local)
-  **Problema detectado**: Coqui TTS requer Python < 3.12, mas você está usando Python 3.13
-  **Solução necessária**: Usar alternativa compatível ou Python 3.11

##  Pré-requisitos

1. **Python 3.8-3.11** (atualmente você tem 3.13 - incompatível)
2. **Ollama** rodando localmente
3. **Modelo llama3:8b** baixado

##  Soluções Possíveis

### Opção 1: Downgrade Python (Recomendado)
```powershell
# Instalar Python 3.11 separadamente e criar novo venv
python3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Opção 2: Usar Alternativa Simples (Teste Rápido)
Substituir Coqui TTS por **pyttsx3** (funciona offline, sem limitações):

```powershell
# Ativar venv existente
& "C:/Users/Letic/OneDrive/Documents/IVIS/IVIBE Agentes/.venv/Scripts/Activate.ps1"

# Instalar alternativa simples
pip install pyttsx3 faster-whisper pydub soundfile
```

##  Como Testar (Após Resolver Python)

### 1. Verificar Ollama
```powershell
ollama list
# Deve mostrar llama3:8b
```

### 2. Iniciar API
```powershell
cd "C:\Users\Letic\OneDrive\Documents\IVIS\IVIBE Agentes\voicebot"
& "C:/Users/Letic/OneDrive/Documents/IVIS/IVIBE Agentes/.venv/Scripts/python.exe" -m uvicorn api.main:app --host 127.0.0.1 --port 8001
```

### 3. Testar Health Check
Abrir em outro terminal:
```powershell
curl http://localhost:8001/health
```

Deve retornar:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### 4. Testar Interface Web
Abrir no navegador:
```
http://localhost:8001/static/voice-chat.html
```

##  Testes Disponíveis

### Teste via API (curl)
```powershell
# Enviar áudio para transcrição e resposta
curl -X POST http://localhost:8001/voice-chat `
  -F "audio=@caminho/para/seu-audio.wav" `
  -F "agent_id=default" `
  -F "return_audio=true" `
  --output resposta.wav
```

### Teste via Interface Web
1. Clique no botão 
2. Fale uma pergunta
3. Clique novamente para parar
4. Aguarde transcrição e resposta em áudio

##  Comparação com Chatbot (VM)

| Aspecto | Chatbot | Voicebot |
|---------|---------|----------|
| Localização | VM (201.49.23.97) | **Máquina Local** |
| Porta | 8000 | 8001 |
| Entrada | Texto | **Áudio (voz)** |
| Saída | Texto | **Áudio (voz)** |
| STT |  |  (Whisper local) |
| TTS |  |  (Coqui/pyttsx3) |
| Deploy | SSH + nohup | Local direto |

##  Problemas Conhecidos

1. **TTS não instala**: Python 3.13 incompatível com Coqui TTS
   - Solução: Use Python 3.11 ou pyttsx3 alternativo

2. **Modelos não baixam**: Primeira execução demora
   - Whisper base: ~150MB
   - TTS model: ~1.8GB (se usar Coqui)

3. **Performance lenta**: 
   - Use modelo Whisper menor: `WHISPER_MODEL=tiny`
   - GPU acelera significativamente

##  Próximos Passos

1. **Resolver incompatibilidade Python**:
   - Opção A: Instalar Python 3.11
   - Opção B: Modificar código para usar pyttsx3

2. **Testar localmente** antes de pensar em deploy

3. **Se funcionar bem**, considerar deploy para VM (depois)

##  Perguntas Frequentes

**Q: Por que não está na VM como o chatbot?**
A: Foi desenvolvido para ser 100% local, sem dependências externas de APIs.

**Q: Posso colocar na VM?**
A: Sim, mas precisa funcionar localmente primeiro. Depois podemos adaptar o deploy.

**Q: Precisa de chave OpenAI?**
A: **NÃO!** Tudo roda localmente agora.

**Q: Quanto tempo demora?**
A: Primeira execução: 5-10min (download de modelos). Depois: instantâneo.
