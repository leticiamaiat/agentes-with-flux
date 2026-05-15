#  Como Funciona - IVIBE Voicebot

Documentação técnica sobre o funcionamento interno do sistema.

##  Fluxo Completo

```
1. USUÁRIO
   > Grava áudio no navegador (Web Audio API)
        > Blob de áudio em formato WebM/WAV

2. FRONTEND (voice-chat.html)
   > FormData com áudio + agent_id
        > POST /voice-chat

3. BACKEND (api/main.py)
   > Recebe upload
        > Salva temporariamente
        > Chama OpenAI Whisper API
            > Transcreve áudio → texto
        > RAG: retrieve_context_multi()
            > Busca no ChromaDB
                 > Retorna contexto relevante
        > Monta prompt com contexto + persona
        > Envia para Ollama (llama3:8b)
            > Gera resposta
        > Salva analytics
        > Retorna JSON com:
             > transcription
             > reply
             > agent_name
             > agent_id
             > response_time

4. FRONTEND
   > Exibe transcrição + resposta no chat
```

##  Componentes

### 1. Frontend (voice-chat.html)

**Tecnologias:**
- HTML5 + CSS3 + JavaScript
- MediaRecorder API (gravação de áudio)
- Fetch API (comunicação com backend)

**Funcionalidades:**
- Captura de áudio do microfone
- Interface de chat visual
- Seleção de agentes
- Feedback em tempo real

### 2. Backend (api/main.py)

**Tecnologias:**
- FastAPI (framework web)
- Pydantic (validação)
- Threading (analytics assíncrono)

**Endpoints:**
- `POST /voice-chat` - Processa áudio
- `POST /chat` - Processa texto
- `GET /health` - Health check
- `GET /analytics` - Estatísticas

### 3. Speech-to-Text (OpenAI Whisper)

**Como funciona:**
1. Recebe arquivo de áudio
2. Envia para `https://api.openai.com/v1/audio/transcriptions`
3. Retorna texto transcrito em português

**Formatos suportados:**
- MP3, MP4, MPEG, MPGA
- M4A, WAV, WEBM
- Até 25MB por arquivo

### 4. RAG (Retrieval-Augmented Generation)

**Componentes:**
- **ChromaDB**: Vectorstore persistente
- **SentenceTransformers**: all-MiniLM-L6-v2
- **Retriever**: Busca semântica

**Processo:**
1. Transcrição vira query
2. Query → Embedding (384 dimensões)
3. Busca por similaridade no vectorstore
4. Retorna top-3 documentos mais relevantes
5. Limita contexto (max 2500 chars)

### 5. LLM (Ollama + llama3:8b)

**Configuração:**
- Modelo: llama3:8b (7B parâmetros)
- Context window: 2048 tokens
- Max predict: 600 tokens
- Temperature: 0.6 (balanceado)

**Prompt structure:**
```
SYSTEM: {persona do agente}
SYSTEM: {contexto do RAG + instruções}
USER: {mensagem transcrita}
```

##  Processamento de Áudio

### Gravação (Browser)

```javascript
// Solicitar acesso ao microfone
const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

// Criar MediaRecorder
const mediaRecorder = new MediaRecorder(stream);

// Capturar chunks de áudio
mediaRecorder.ondataavailable = (event) => {
    audioChunks.push(event.data);
};

// Ao parar, criar Blob
mediaRecorder.onstop = () => {
    const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
    // Enviar para API
};
```

### Transcrição (Backend)

```python
# Salvar arquivo temporário
with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp:
    temp.write(audio_bytes)
    temp_path = temp.name

# Enviar para Whisper
with open(temp_path, 'rb') as f:
    response = requests.post(
        "https://api.openai.com/v1/audio/transcriptions",
        headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
        files={"file": f},
        data={"model": "whisper-1", "language": "pt"}
    )

transcription = response.json()["text"]

# Limpar arquivo temporário
os.unlink(temp_path)
```

##  RAG - Como Funciona

### 1. Ingestão de Documentos

```python
# 1. Ler documentos
text = read_document("arquivo.pdf")

# 2. Dividir em chunks
chunks = chunk_text(text, chunk_size=1000, overlap=200)

# 3. Gerar embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(chunks)

# 4. Salvar no ChromaDB
collection.add(
    embeddings=embeddings,
    documents=chunks,
    ids=[f"doc_{i}" for i in range(len(chunks))]
)
```

### 2. Recuperação de Contexto

```python
# 1. Query vira embedding
query_embedding = model.encode(query)

# 2. Busca por similaridade (cosine)
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=3
)

# 3. Retorna documentos mais similares
docs = results["documents"][0]

# 4. Limita tamanho total
context = "\n\n".join(docs)[:2500]
```

##  Sistema de Agentes

### Configuração (agents_config.json)

```json
{
  "agents": {
    "agent_id": {
      "name": "Nome Exibido",
      "model": "llama3:8b",
      "persona_file": "prompts/agent.txt",
      "vectorstore_path": "vectorstore/agent"
    }
  }
}
```

### Seleção de Agente

1. Frontend envia `agent_id` no FormData
2. Backend valida se agente existe
3. Carrega persona específica
4. Usa vectorstore específico
5. Usa modelo especificado

### Multi-tenancy

Cada agente tem:
-  Sua própria persona
-  Seu próprio vectorstore
-  Suas próprias métricas
-  Pode usar modelo diferente

##  Analytics

### Coleta de Dados

```python
{
  "timestamp": "2026-02-05T10:30:00",
  "agent_id": "default",
  "agent_name": "Assistente",
  "message": "Qual é o foco...",
  "response_time": 3.45,
  "tokens": 250,
  "source": "voice"  # ou "text"
}
```

### Métricas Calculadas

- Total de conversas
- Conversas por voz vs texto
- Tempo médio de resposta
- Mensagens por agente
- Uso diário

### Armazenamento

- Arquivo JSON local: `analytics.json`
- Limite de 1000 conversas
- Thread separada (não bloqueia requisições)

##  Segurança

### API Key

- Nunca commitar chaves
- Usar variável de ambiente
- Validar antes de usar

### Arquivos Temporários

- Criados com `tempfile`
- Deletados após processamento
- Permissões restritas

### CORS

- Configurado para `*` em desenvolvimento
- Em produção, especificar origins permitidos

### Rate Limiting

- **Não implementado ainda**
- Recomendado para produção
- Previne abuse da API

##  Performance

### Otimizações

1. **Context Size**: Limitado a 2500 chars
2. **Num Predict**: 600 tokens (respostas rápidas)
3. **Top K**: Apenas 3 documentos
4. **Async Analytics**: Não bloqueia resposta
5. **Temp Files**: Cleanup automático

### Tempos Esperados

- **Transcrição**: 2-5s (depende do Whisper)
- **RAG**: <0.5s (busca local)
- **LLM**: 3-8s (depende do hardware)
- **Total**: 5-15s por interação

##  Troubleshooting Técnico

### Debug Mode

```bash
# Iniciar com logs detalhados
uvicorn api.main:app --log-level debug
```

### Verificar Vectorstore

```python
import chromadb
client = chromadb.PersistentClient(path="vectorstore/default")
collection = client.get_collection("knowledge")
print(f"Documentos: {collection.count()}")
```

### Testar Whisper Isoladamente

```python
import requests

with open("audio.wav", "rb") as f:
    response = requests.post(
        "https://api.openai.com/v1/audio/transcriptions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        files={"file": f},
        data={"model": "whisper-1"}
    )
print(response.json())
```

### Testar Ollama

```bash
curl http://localhost:11500/api/chat -d '{
  "model": "llama3:8b",
  "messages": [{"role": "user", "content": "Olá"}],
  "stream": false
}'
```

---

**Documentação técnica completa do IVIBE Voicebot**
