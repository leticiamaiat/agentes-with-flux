# 📋 Contrato da API - Frontend & Backend do Agente

> **Desatualizado.** Este documento descreve a API antiga da IVIBE, com os agentes `pap`, `empresas` e `diagnostico`.
> A API em produção é a do agente Flux (`https://flux.multiagents.biz`). O contrato atual, com texto e voz, está em
> [chatbot/API_FLUX.md](chatbot/API_FLUX.md).

Documentação completa sobre o que o **Frontend precisa enviar** e o **Backend precisa receber** para o sistema de agentes (Chatbot e Voicebot).

---

## 🏗️ Arquitetura Geral

```
Frontend (Cliente HTTP)
    ↓
FastAPI Backend (/chat)
    ↓
RAG (ChromaDB + Embeddings)
    ↓
Ollama (Modelo LLM local)
    ↓
Resposta ao Cliente
```

---

## 📡 Endpoints Disponíveis

### 1. **POST /chat** - Chatbot em Texto

#### O que o Frontend ENVIA:

```json
{
  "message": "Qual é a alíquota do IOF em operações de câmbio?",
  "agent_id": "FLUX"
}
```

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|-----------|
| `message` | string | ✅ Sim | Mensagem/pergunta do usuário |
| `agent_id` | string | ❌ Não | ID do agente (padrão: "FLUX"). Ver `/agents` para lista |

#### O que o Backend RETORNA (200 OK):

```json
{
  "reply": "A alíquota do IOF em operações de câmbio é de 1,1% para pessoa física...",
  "agent_name": "Túlio",
  "agent_id": "FLUX"
}
```

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `reply` | string | Resposta gerada pelo agente |
| `agent_name` | string | Nome do agente que respondeu |
| `agent_id` | string | ID do agente |

#### Códigos de Erro:

| Código | Situação |
|--------|----------|
| `200` | ✅ Sucesso |
| `400` | Agente não encontrado |
| `422` | JSON malformado ou campo faltando |
| `500` | Erro no servidor (Ollama indisponível, etc.) |
| `504` | Timeout na resposta do modelo |

#### Exemplo cURL:

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explique IOF sobre câmbio",
    "agent_id": "FLUX"
  }'
```

#### Exemplo JavaScript (Fetch API):

```javascript
const response = await fetch('http://localhost:8000/chat', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    message: "Explique IOF sobre câmbio",
    agent_id: "FLUX"
  })
});

const data = await response.json();
console.log(data.reply);        // Resposta do agente
console.log(data.agent_name);   // "Túlio"
console.log(data.agent_id);     // "FLUX"
```

---

### 2. **GET /agents** - Lista de Agentes Disponíveis

#### O que o Frontend ENVIA:
Nada (apenas GET request)

#### O que o Backend RETORNA:

```json
{
  "agents": {
    "FLUX": {
      "name": "Túlio",
      "description": "Assistente Claro FLUX",
      "model": "neural-chat:7b",
      "temperature": 0.1
    }
  }
}
```

#### Uso:

```javascript
const response = await fetch('http://localhost:8000/agents');
const data = await response.json();

data.agents.forEach((agentId, config) => {
  console.log(`${agentId}: ${config.name}`);
});
```

---

### 3. **GET /health** - Status da API

#### O que o Backend RETORNA:

```json
{
  "status": "ok",
  "total_agents": 1,
  "agents": ["FLUX"]
}
```

#### Uso (Verificar se API está online):

```javascript
const response = await fetch('http://localhost:8000/health');
const data = await response.json();

if (data.status === "ok") {
  console.log("✅ API está online");
  console.log(`📊 ${data.total_agents} agentes disponíveis`);
}
```

---

### 4. **GET /analytics** - Estatísticas de Uso

#### O que o Backend RETORNA:

```json
{
  "conversations": [
    {
      "timestamp": "2025-05-15T10:30:45.123456",
      "agent_id": "FLUX",
      "agent_name": "Túlio",
      "message": "Explique IOF...",
      "response_time": 2.34,
      "tokens": 156
    }
  ],
  "summary": {
    "total_conversations": 145,
    "messages_today": 23,
    "avg_response_time": 2.15,
    "success_rate": 99.5
  },
  "agents": {
    "FLUX": {
      "total_messages": 145,
      "today_messages": 23,
      "avg_response_time": 2.15,
      "total_tokens": 45230
    }
  },
  "charts": {
    "daily_messages": { /* dados para gráficos */ },
    "hourly_usage": { /* dados horários */ }
  }
}
```

---

## 📝 Configuração de Agentes

### Arquivo: `agents_config.json`

```json
{
  "agents": {
    "FLUX": {
      "name": "Túlio",
      "description": "Assistente Claro FLUX",
      "vectorstore_path": "vectorstore/chroma",
      "data_path": "data/tulio/raw",
      "persona_file": "prompts/persona.txt",
      "model": "neural-chat:7b",
      "temperature": 0.1
    }
  }
}
```

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `name` | string | Nome exibição do agente |
| `description` | string | Descrição breve do agente |
| `vectorstore_path` | string | Caminho do banco vetorial (ChromaDB) |
| `data_path` | string | Pasta com documentos do agente |
| `persona_file` | string | Arquivo com personalidade/instruções |
| `model` | string | Modelo Ollama a usar |
| `temperature` | number | Criatividade da resposta (0.0 a 1.0) |

### Para Adicionar um Novo Agente:

1. **Edite `agents_config.json`**:
```json
{
  "agents": {
    "NOVO_AGENTE": {
      "name": "Nome do Novo Agente",
      "description": "Descrição",
      "vectorstore_path": "vectorstore/novo_agente",
      "data_path": "data/novo_agente/raw",
      "persona_file": "prompts/novo_agente.txt",
      "model": "neural-chat:7b",
      "temperature": 0.1
    }
  }
}
```

2. **Crie a persona** em `prompts/novo_agente.txt`

3. **Coloque documentos** em `data/novo_agente/raw/`

4. **Processe os documentos**:
```bash
python ingest/ingest_multi.py --agent NOVO_AGENTE
```

5. **Reinicie a API** (se usar systemd)

---

## 🔧 Parâmetros do Modelo LLM

Estes parâmetros são enviados ao Ollama em cada requisição:

| Parâmetro | Valor | Descrição |
|-----------|-------|-----------|
| `num_ctx` | 1024 | Contexto máximo (tokens) |
| `num_predict` | 300 | Máximo de tokens na resposta |
| `temperature` | 0.6 | Criatividade (0=mais preciso, 1=mais criativo) |
| `top_p` | 0.92 | Nucleus sampling |
| `top_k` | 40 | Top-k sampling |
| `repeat_penalty` | 1.2 | Penalidade de repetição |
| `stop` | [tokens] | Tokens que finalizam resposta |

**Para modificar:** editar em `api/main.py` na seção de configuração do Ollama.

---

## 🔐 CORS - Acessar de Domínios Diferentes

A API permite requisições de qualquer origem (CORS habilitado):

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar domínios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Para Produção (Especificar Domínios):

Edite `api/main.py`:
```python
allow_origins=[
    "https://seu-frontend.com",
    "https://app.seu-dominio.com"
],
```

---

## 📊 Tratamento de Erros

### Resposta de Erro Padrão:

```json
{
  "detail": "Descrição do erro"
}
```

### Erros Comuns:

#### 1. Agente não encontrado (400)
```json
{
  "detail": "Agente 'INVALIDO' não encontrado. Disponíveis: ['FLUX']"
}
```

**Solução:** Verificar com `GET /agents` quais agentes estão disponíveis.

#### 2. JSON malformado (422)
```json
{
  "detail": [
    {
      "loc": ["body", "message"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

**Solução:** Verificar a estrutura JSON enviada.

#### 3. Ollama indisponível (500)
```json
{
  "detail": "Erro ao conectar no Ollama: Connection refused"
}
```

**Solução:** Verificar se o Ollama está rodando (`ollama serve`).

#### 4. Timeout (504)
```json
{
  "detail": "Timeout ao aguardar resposta do modelo"
}
```

**Solução:** Modelo está muito lento ou sobrecarregado.

---

## 💻 Exemplos Completos

### Exemplo 1: Chat Simples (JavaScript)

```javascript
async function askAgent(message) {
  try {
    const response = await fetch('http://localhost:8000/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: message,
        agent_id: 'FLUX'
      })
    });

    if (!response.ok) {
      const error = await response.json();
      console.error('Erro:', error.detail);
      return;
    }

    const data = await response.json();
    console.log(`${data.agent_name}: ${data.reply}`);
  } catch (err) {
    console.error('Erro de conexão:', err);
  }
}

// Uso
askAgent('Qual é a alíquota do IOF?');
```

### Exemplo 2: Python (requests)

```python
import requests
import json

def chat_with_agent(message, agent_id='FLUX'):
    url = 'http://localhost:8000/chat'
    payload = {
        'message': message,
        'agent_id': agent_id
    }
    
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        data = response.json()
        print(f"{data['agent_name']}: {data['reply']}")
    else:
        print(f"Erro {response.status_code}: {response.json()['detail']}")

# Uso
chat_with_agent('Explique IOF sobre câmbio')
```


---

## 🚀 Iniciando a API

### Local (Desenvolvimento):
```bash
cd agentes-first/chatbot
source venv/bin/activate  # ou .\venv\Scripts\Activate.ps1 no Windows
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**Acesso:**
- API: http://localhost:8000
- Docs (Swagger): http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Produção (systemd):
```bash
sudo systemctl start chatbot
sudo systemctl status chatbot
```

### Docker:
```bash
docker-compose up -d
```

---

## 📈 Tempos de Resposta Esperados

| Operação | Tempo |
|----------|-------|
| RAG (busca de contexto) | 0.5-1.5s |
| Ollama (geração resposta) | 1-3s |
| Total (textos curtos) | 2-4s |

**Nota:** Tempos variam conforme carga do sistema e tamanho da resposta.

---

## ✅ Checklist de Integração

Ao integrar o frontend com a API:

- [ ] Endpoint `/health` retorna status OK
- [ ] `POST /chat` com `message` e `agent_id` funciona
- [ ] Resposta contém `reply`, `agent_name` e `agent_id`
- [ ] Tratamento de erros implementado (400, 422, 500, 504)
- [ ] CORS verificado (se acessando de domínio diferente)
- [ ] Timeout configurado (mínimo 10s)
- [ ] Loading/spinner exibido durante requisição
- [ ] Agentes listados via `GET /agents` (opcional)
- [ ] Analytics capturados (opcional)

---

## 📞 Suporte

- **Documentação Swagger**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`
- **Logs**: Verificar console/systemd journal

---

**Última atualização**: 15/05/2025
