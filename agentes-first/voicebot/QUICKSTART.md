#  Quick Start - IVIBE Voicebot

Guia rápido para começar a usar o voicebot em 5 minutos.

##  Setup Rápido

### 1. Instalar dependências

**Windows:**
```powershell
cd voicebot
.\setup.ps1
```

**Linux/Mac:**
```bash
cd voicebot
chmod +x setup.sh
./setup.sh
```

### 2. Configurar OpenAI API Key

Obtenha sua chave em: https://platform.openai.com/api-keys

**Windows:**
```powershell
$env:OPENAI_API_KEY='sk-...'
```

**Linux/Mac:**
```bash
export OPENAI_API_KEY='sk-...'
```

### 3. Verificar Ollama

```bash
ollama list
# Deve mostrar llama3:8b

# Se não estiver instalado:
ollama pull llama3:8b
```

### 4. Iniciar API

```bash
# Ativar ambiente virtual
.\venv\Scripts\Activate.ps1  # Windows
# ou
source venv/bin/activate  # Linux/Mac

# Iniciar servidor
uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

### 5. Testar

Abra: http://localhost:8001/static/voice-chat.html

**Teste completo:**
1. Clique no microfone 
2. Fale sua pergunta
3. Clique novamente para parar
4. Aguarde a transcrição e resposta em **áudio** 

##  Adicionar Conhecimento (Opcional)

### 1. Adicionar documentos

Coloque arquivos TXT, PDF ou DOCX em:
```
voicebot/data/raw/
```

### 2. Processar documentos

```bash
python ingest/ingest.py
```

### 3. Verificar vectorstore

```bash
python rag/query.py
```

##  Comandos Úteis

### Iniciar API

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

### Verificar saúde da API

```bash
curl http://localhost:8001/health
```

### Ver analytics

```bash
curl http://localhost:8001/analytics
```

### Testar com cURL

```bash
# Enviar áudio
curl -X POST http://localhost:8001/voice-chat \
  -F "audio=@recording.wav" \
  -F "agent_id=default"

# Enviar texto
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Olá!", "agent_id": "default"}'
```

##  Adicionar Novo Agente

### 1. Criar persona

```bash
# Criar arquivo de persona
echo "Você é um especialista em..." > prompts/meu_agente.txt
```

### 2. Adicionar documentos

```bash
mkdir data/raw/meu_agente
# Adicionar documentos na pasta
```

### 3. Processar documentos

Criar script de ingestão específico ou adaptar `ingest/ingest.py`

### 4. Configurar agente

Editar `agents_config.json`:

```json
{
  "agents": {
    "meu_agente": {
      "name": "Meu Agente",
      "model": "llama3:8b",
      "persona_file": "prompts/meu_agente.txt",
      "vectorstore_path": "vectorstore/meu_agente"
    }
  }
}
```

### 5. Reiniciar API

```bash
# Ctrl+C para parar
# Depois rodar novamente:
uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

##  Problemas Comuns

### API não inicia

- Verifique se a porta 8001 está livre
- Verifique se o ambiente virtual está ativado
- Verifique logs de erro

### "OPENAI_API_KEY não configurada"

- Configure a variável de ambiente antes de iniciar a API

### Ollama não responde

```bash
# Verificar se está rodando
ollama list

# Reiniciar Ollama
ollama serve
```

### Microfone não funciona

- Permitir acesso ao microfone no navegador
- Usar HTTPS em produção (ou localhost)

##  Documentação Completa

Para mais detalhes, consulte [README.md](README.md)

---

**Pronto!** Você já pode conversar com seu voicebot! 
