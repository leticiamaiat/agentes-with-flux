#  Estrutura Completa - IVIBE Voicebot

```
voicebot/

  .env.example              # Exemplo de variáveis de ambiente
  .gitignore                # Arquivos ignorados pelo Git
  agents_config.json        # Configuração dos agentes
  requirements.txt          # Dependências Python
  setup.ps1                 # Script de setup (Windows)
  setup.sh                  # Script de setup (Linux/Mac)

  README.md                 # Documentação principal
  QUICKSTART.md             # Guia rápido de início
  COMO_FUNCIONA.md          # Documentação técnica detalhada
  STATUS.md                 # Status do projeto
  CONFIGURACAO_VOZES.md     # Guia de configuração de vozes TTS
  CHANGELOG.md              # Histórico de versões
  UPDATE_V1.1.0.md          # Guia da atualização v1.1.0

  api/
    main.py                  # API FastAPI principal
                                  - Endpoint /voice-chat (áudio → áudio)
                                  - Endpoint /chat (texto)
                                  - Endpoint /health
                                  - Endpoint /analytics
                                  - Integração Whisper (STT)
                                  - Integração OpenAI TTS
                                  - Processamento RAG + LLM

  rag/
    retriever.py             # Recuperação de contexto do vectorstore
    query.py                 # Script de teste de queries

  prompts/
    persona.txt              # Persona padrão do assistente
                                  (Adicionar mais conforme necessário)

  data/
    raw/                     # Documentos originais (PDF, TXT, DOCX)
       .gitkeep
    processed/               # Documentos processados
        .gitkeep

  vectorstore/
    .gitkeep                 # ChromaDB com embeddings por agente
                                  (Criado automaticamente após ingestão)

  ingest/
    ingest.py                # Script de processamento de documentos
                                  - Lê PDF/TXT/DOCX
                                  - Cria chunks
                                  - Gera embeddings
                                  - Salva no vectorstore

  static/
     voice-chat.html          # Interface web para chat por voz
                                   - Gravação de áudio
                                   - Interface de chat
                                   - Seleção de agentes
                                   - Visualização de transcrições
                                   - Player de áudio integrado
                                   - Reprodução automática

  test_system.py            # Script de verificação do sistema
  test_tts.py               # Script de teste do TTS
```

##  Arquivos Principais

### Core da API
- **api/main.py** (650+ linhas)
  - Processamento de áudio
  - Transcrição com Whisper (STT)
  - Text-to-Speech com OpenAI TTS
  - Sistema RAG
  - Geração de respostas
  - Analytics

### Sistema RAG
- **rag/retriever.py** (100+ linhas)
  - Conexão com ChromaDB
  - Busca semântica
  - Limitação de contexto

### Interface do Usuário
- **static/voice-chat.html** (480+ linhas)
  - Gravação de áudio no navegador
  - Chat interativo
  - Upload de áudio para API
  - Player de áudio integrado
  - Reprodução automática
  - Feedback visual

### Ingestão de Dados
- **ingest/ingest.py** (300+ linhas)
  - Processamento de documentos
  - Criação de chunks
  - Geração de embeddings
  - Criação do vectorstore

##  Arquivos de Configuração

### agents_config.json
```json
{
  "agents": {
    "default": {...},
    "wilson_borges": {...},
    "tulio": {...}
  }
}
```

### requirements.txt
```
fastapi
uvicorn
chromadb
sentence-transformers
openai
pypdf
python-docx
requests
...
```

### .env (criar a partir de .env.example)
```
OPENAI_API_KEY=sk-...
OLLAMA_URL=http://localhost:11434/api/chat
```

##  Fluxo de Trabalho

### Setup Inicial
1. `setup.ps1` ou `setup.sh` → Cria venv e instala deps
2. Configurar `.env` com API keys
3. Adicionar documentos em `data/raw/`
4. Rodar `ingest/ingest.py` → Cria `vectorstore/`

### Execução
1. Iniciar Ollama: `ollama serve`
2. Iniciar API: `uvicorn api.main:app --port 8001 --reload`
3. Abrir navegador: `http://localhost:8001/static/voice-chat.html`

### Adicionar Novo Agente
1. Criar `prompts/novo_agente.txt`
2. Adicionar docs em `data/raw/novo_agente/`
3. Processar docs → `vectorstore/novo_agente/`
4. Adicionar config em `agents_config.json`
5. Reiniciar API

##  Dados Gerados (Não versionados)

```
voicebot/
 analytics.json           # Estatísticas de uso
 venv/                    # Ambiente virtual Python
 vectorstore/
    default/
       chroma.sqlite3
       [embeddings]/
    wilson_borges/
    tulio/
 __pycache__/            # Cache Python
```

##  Frontend (static/voice-chat.html)

### Componentes
- **Header**: Título e descrição
- **Agent Selector**: Dropdown para escolher agente
- **Chat Container**: Área de mensagens
  - Mensagens do usuário (azul)
  - Transcrições (amarelo)
  - Respostas do assistente (branco)
- **Controls**: Botão de gravação + status
- **Footer**: Informações do sistema

### JavaScript
- MediaRecorder API para gravação
- Fetch API para comunicação
- Manipulação DOM para chat
- Feedback visual de estados

##  Endpoints da API

| Método | Endpoint      | Descrição                    |
|--------|---------------|------------------------------|
| POST   | /voice-chat   | Processa áudio → áudio (TTS) |
| POST   | /chat         | Processa texto → resposta    |
| GET    | /health       | Status da API                |
| GET    | /analytics    | Métricas de uso              |
| GET    | /static/*     | Arquivos estáticos (HTML/JS) |

##  Dependências Principais

| Pacote              | Versão  | Uso                       |
|---------------------|---------|---------------------------|
| fastapi             | 0.104   | Framework web             |
| uvicorn             | 0.24    | Servidor ASGI             |
| openai              | 1.3     | Whisper API               |
| chromadb            | 0.4.18  | Vectorstore               |
| sentence-transformers| 2.2    | Embeddings                |
| requests            | 2.31    | HTTP client               |
| pypdf               | 3.17    | Processamento PDF         |
| python-docx         | 1.1     | Processamento DOCX        |

##  Comandos Rápidos

```bash
# Setup
.\setup.ps1

# Configurar API Key
$env:OPENAI_API_KEY='sk-...'

# Testar TTS
python test_tts.py

# Testar todas as vozes
python test_tts.py all

# Processar documentos
python ingest/ingest.py

# Testar RAG
python rag/query.py

# Verificar sistema
python test_system.py

# Iniciar API
uvicorn api.main:app --port 8001 --reload

# Acessar
start http://localhost:8001/static/voice-chat.html
```

---

**Total de arquivos criados:** 25+  
**Total de linhas de código:** 2500+  
**Status:**  Completo e funcional com TTS
**Versão:** 1.1.0
