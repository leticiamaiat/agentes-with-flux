#  IVIBE Voicebot

Sistema de chatbot com entrada e **saída por voz**, utilizando RAG (Retrieval-Augmented Generation), Speech-to-Text e Text-to-Speech para conversas naturais e contextualizadas.

** 100% LOCAL - Sem APIs externas!**

##  Visão Geral

O IVIBE Voicebot é uma evolução do chatbot tradicional que permite aos usuários interagir através de comandos de voz e receber respostas também em áudio. O sistema:

1. **Captura áudio** do usuário através do navegador
2. **Transcreve** o áudio para texto usando **Faster-Whisper (local)**
3. **Processa** a mensagem com RAG para buscar contexto relevante
4. **Gera resposta** usando **Ollama/llama3:8b (local)**
5. **Converte** a resposta para áudio usando **Coqui TTS (local)**
6. **Reproduz** a resposta em voz para o usuário

**Tudo roda na sua máquina, sem dependências de APIs externas!**

##  Arquitetura (100% Local)

```
          
  Navegador      Whisper       RAG      
   (Áudio)            (Local)        (Vectorstore)
          
                      faster-whisper            
                                                
                                          
                                             Ollama    
                                            (LLM 8B)   
                                          
                                                
                                                
                                          
                                            Coqui TTS  
                                             (Local)   
                                          
                                                
                                                
                                          
                                             Áudio     
                                            Resposta   
                                          

 Tudo roda localmente - Sem APIs externas!
```

##  Estrutura do Projeto

```
voicebot/
 api/
    main.py              # API FastAPI principal
 rag/
    retriever.py         # Recuperação de contexto do vectorstore
    query.py             # Script de teste de queries
 prompts/
    persona.txt          # Persona padrão do assistente
 data/
    raw/                 # Documentos originais
    processed/           # Documentos processados
 vectorstore/
    default/             # ChromaDB com embeddings
 static/
    voice-chat.html      # Interface web para chat por voz
 ingest/
    ingest.py            # Scripts para processar documentos
 agents_config.json       # Configuração dos agentes
 requirements.txt         # Dependências Python
 setup.sh                 # Script de setup (Linux/Mac)
 setup.ps1                # Script de setup (Windows)
 README.md                # Esta documentação
```

##  Instalação e Setup

### Pré-requisitos

- Python 3.8 ou superior
- Ollama instalado e rodando localmente
- Modelo llama3:8b baixado (`ollama pull llama3:8b`)
- **Sem necessidade de APIs externas!**

### Passo 1: Clonar e navegar

```bash
cd voicebot/
```

### Passo 2: Configurar ambiente

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

**Windows:** 
```powershell
.\setup.ps1
```

### Passo 3: (Opcional) Configurar Modelos

Você pode configurar os modelos usados via variáveis de ambiente:

**Windows PowerShell:**
```powershell
# Modelo Whisper (padrão: base)
$env:WHISPER_MODEL='base'  # tiny, base, small, medium, large-v3

# Modelo TTS (padrão: xtts_v2)
$env:TTS_MODEL='tts_models/multilingual/multi-dataset/xtts_v2'

# Speaker TTS (padrão: Claribel Dervla)
$env:TTS_SPEAKER='Claribel Dervla'
```

**Linux/Mac:**
```bash
export WHISPER_MODEL='base'
export TTS_MODEL='tts_models/multilingual/multi-dataset/xtts_v2'
```

### Passo 4: Iniciar API

```bash
# Ativar ambiente virtual
source venv/bin/activate  # Linux/Mac
# ou
.\venv\Scripts\Activate.ps1  # Windows

# Iniciar servidor
uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload
```

### Passo 5: Acessar interface

Abra no navegador: http://localhost:8001/static/voice-chat.html

##  Como Usar

### Interface Web

1. Abra http://localhost:8001/static/voice-chat.html
2. Selecione o agente desejado
3. Clique no botão  para começar a gravar
4. Fale sua pergunta
5. Clique novamente para parar e enviar
6. Aguarde a transcrição e resposta

### API Endpoints

#### POST /voice-chat

Envia áudio e recebe resposta em áudio ou JSON.

**Request:**
```bash
curl -X POST http://localhost:8001/voice-chat \
  -F "audio=@recording.wav" \
  -F "agent_id=default" \
  -F "return_audio=true"
```

**Response (Áudio):**
- Content-Type: `audio/wav`
- Headers customizados:
  - `X-Transcription`: Transcrição da pergunta
  - `X-Agent-Name`: Nome do agente
  - `X-Agent-Id`: ID do agente
  - `X-Response-Time`: Tempo de processamento
- Body: Arquivo WAV da resposta

**Response (JSON - fallback):**
```json
{
  "transcription": "Qual é o foco da empresa?",
  "reply": "O foco principal da empresa...",
  "agent_name": "Assistente de Voz",
  "agent_id": "default",
  "response_time": 3.45,
  "audio_error": "Erro opcional se TTS falhar"
}
```

#### POST /chat

Endpoint alternativo com entrada de texto.

**Request:**
```bash
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Olá, como você pode me ajudar?", "agent_id": "default"}'
```

#### GET /health

Verifica status da API.

```bash
curl http://localhost:8001/health
```

#### GET /analytics

Retorna estatísticas de uso.

```bash
curl http://localhost:8001/analytics
```

##  Configuração de Agentes

Edite `agents_config.json` para adicionar ou modificar agentes:

```json
{
  "agents": {
    "seu_agente": {
      "name": "Nome do Agente",
      "model": "llama3:8b",
      "persona_file": "prompts/seu_agente.txt",
      "vectorstore_path": "vectorstore/seu_agente"
    }
  }
}
```

##  Adicionando Conhecimento

### 1. Adicionar documentos

Coloque documentos (PDF, TXT, DOCX) em `data/raw/`

### 2. Processar documentos

```python
# Criar script de ingestão ou usar o do chatbot como referência
python ingest/ingest.py
```

### 3. Criar vectorstore

O vectorstore será criado em `vectorstore/default/` com embeddings dos documentos.

##  Tecnologias Utilizadas

- **FastAPI**: Framework web para API
- **Faster-Whisper**: Speech-to-Text local (CTranslate2 otimizado)
- **Coqui TTS**: Text-to-Speech local (XTTS v2 multilingual)
- **ChromaDB**: Vectorstore para busca semântica
- **SentenceTransformers**: Geração de embeddings
- **Ollama**: Execução local de LLMs
- **llama3:8b**: Modelo de linguagem

 **100% Local - Nenhuma API externa necessária!**

##  Analytics

O sistema coleta estatísticas de uso:
- Total de conversas (voz e texto)
- Tempo médio de resposta
- Mensagens por agente
- Conversas por dia

Acesse: http://localhost:8001/analytics

##  Segurança

- **Privacidade**: Todos os dados ficam na sua máquina local
- **Sem envio externo**: Nenhuma informação é enviada para APIs externas
- **CORS**: Configure origins permitidas em produção
- **Rate Limiting**: Considere adicionar rate limiting para produção

##  Troubleshooting

### Erro: "Model not found" ao iniciar

Os modelos são baixados automaticamente na primeira execução. Aguarde o download:
- **Whisper base**: ~150MB
- **XTTS v2**: ~1.8GB

Você pode pré-baixar com:
```bash
python -c "from faster_whisper import WhisperModel; WhisperModel('base')"
python -c "from TTS.api import TTS; TTS('tts_models/multilingual/multi-dataset/xtts_v2')"
```

### Erro: "Timeout ao conectar no Ollama"

Verifique se o Ollama está rodando:
```bash
ollama list
ollama serve
```

### Erro: "Microfone não acessível"

- Verifique permissões do navegador
- Use HTTPS em produção (HTTP funciona apenas em localhost)

### Erro: "Erro ao processar áudio"

- Verifique formato do áudio (suportados: WAV, MP3, OGG, WEBM)
- Verifique logs do servidor para detalhes
- Certifique-se que os modelos foram baixados corretamente

### Performance lenta

**Para STT (Whisper):**
- Use modelo menor: `WHISPER_MODEL=tiny` (mais rápido, menos preciso)
- Use modelo maior: `WHISPER_MODEL=medium` (mais lento, mais preciso)
- GPU acelera significativamente (CUDA para NVIDIA)

**Para TTS (Coqui):**
- Primeira síntese é mais lenta (carregamento do modelo)
- Sínteses subsequentes são mais rápidas
- GPU melhora a performance consideravelmente

### Erro ao reproduzir áudio da resposta

- Verifique se o navegador suporta reprodução de WAV
- Confira se há erros no console do navegador
- Tente recarregar a página

##  Notas

- A transcrição usa **Faster-Whisper local** (gratuito, privado)
- A síntese de voz usa **Coqui TTS local** (gratuito, privado)
- O LLM roda localmente via **Ollama** (gratuito)
- **Nenhum custo de API** - Tudo roda na sua máquina
- Áudios são processados temporariamente e deletados após uso
- Suporta múltiplos agentes simultaneamente
- Respostas em áudio são geradas em tempo real
- Primeira execução baixa modelos automaticamente (~2GB total)
- GPU (NVIDIA CUDA) acelera significativamente o processamento

##  Referências

- [Faster-Whisper GitHub](https://github.com/guillaumekln/faster-whisper)
- [Coqui TTS Documentation](https://github.com/coqui-ai/TTS)
- [Ollama Documentation](https://ollama.ai/docs)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

##  Suporte

Para dúvidas ou problemas, consulte a documentação do projeto ou entre em contato com a equipe de desenvolvimento.

---

**IVIBE Voicebot v2.0** | 100% Local | Desenvolvido com  pela equipe IVIBE
