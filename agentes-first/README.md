# IVIBE Agentes - Chatbot e Voicebot com RAG

Sistema de agentes conversacionais inteligentes usando RAG (Retrieval-Augmented Generation) com Ollama e ChromaDB.

---

##  Estrutura do Projeto

```
ivibe-agentes/
 chatbot/          # Agente de chat por texto (PRODUÇÃO )
    api/          # FastAPI backend
    rag/          # Sistema RAG
    ingest/       # Processamento de documentos
    data/         # Documentos e vectorstore
    static/       # Frontend web

 voicebot/         # Agente de voz (DESENVOLVIMENTO )
     api/          # FastAPI backend com STT/TTS
     rag/          # Sistema RAG
     static/       # Frontend web
```

---

##  Quick Start

### Pré-requisitos

- **Git** instalado
- **Python 3.11+**
- **Chave SSH** para o servidor (se for fazer deploy)

### 1. Clonar o Repositório

```bash
# Clone o projeto
git clone https://github.com/SEU_USUARIO/ivibe-agentes.git
cd ivibe-agentes
```

### 2. Escolher o Agente

#### Para Chatbot (Texto):

```bash
cd chatbot
```

Siga o guia: [chatbot/QUICKSTART.md](chatbot/QUICKSTART.md)

#### Para Voicebot (Voz):

```bash
cd voicebot
```

Siga o guia: [voicebot/QUICKSTART.md](voicebot/QUICKSTART.md)

** Atenção**: Voicebot requer GPU ou APIs externas (OpenAI)

---

##  Documentação Completa

### Chatbot

| Documento | Descrição |
|-----------|-----------|
| [QUICKSTART.md](chatbot/QUICKSTART.md) | Início rápido (desenvolvimento local) |
| [README.md](chatbot/README.md) | Documentação completa |
| [GUIA_INSTALACAO_NO.md](chatbot/GUIA_INSTALACAO_NO.md) | Setup de servidor/VM de produção |
| [COMANDOS_RAPIDOS.md](chatbot/COMANDOS_RAPIDOS.md) | Referência de comandos |
| [DEPLOY_PASSO_A_PASSO.md](chatbot/DEPLOY_PASSO_A_PASSO.md) | Deploy detalhado |

### Voicebot

| Documento | Descrição |
|-----------|-----------|
| [QUICKSTART.md](voicebot/QUICKSTART.md) | Início rápido |
| [README.md](voicebot/README.md) | Documentação completa |
| [PROBLEMA_GPU.md](voicebot/PROBLEMA_GPU.md) | Análise de requisitos de GPU |
| [ALTERNATIVAS_TTS.md](voicebot/ALTERNATIVAS_TTS.md) | Opções de TTS |

---

##  Casos de Uso

### Desenvolvimento Local (Testar)

1. Clone o repositório
2. Entre na pasta `chatbot/` ou `voicebot/`
3. Execute `setup.sh` (Linux/Mac) ou `setup.ps1` (Windows)
4. Adicione documentos em `data/raw/`
5. Execute `python ingest/ingest.py`
6. Inicie: `uvicorn api.main:app`

### Deploy em Servidor (Produção)

1. Clone o repositório no seu computador
2. Transfira arquivos para o servidor:
   ```bash
   cd ivibe-agentes/chatbot
   scp -i sua-chave.pem -r * usuario@servidor:~/chatbot/
   ```
3. Conecte no servidor: `ssh -i sua-chave.pem usuario@servidor`
4. Execute: `cd ~/chatbot && chmod +x setup.sh && ./setup.sh`

Ver guia completo: [chatbot/GUIA_INSTALACAO_NO.md](chatbot/GUIA_INSTALACAO_NO.md)

---

##  Configuração Inicial

### 1. Variáveis que Você Precisa Definir

Antes de começar, tenha em mãos:

- **Servidor SSH**:
  - IP do servidor (ex: `201.49.23.97`)
  - Usuário SSH (ex: `ubuntu`)
  - Chave SSH privada (`.pem` file)

- **Repositório Git**:
  - URL do seu fork/clone (ex: `https://github.com/seu-usuario/ivibe-agentes.git`)

### 2. Adicionar Seus Documentos

```bash
# Adicione PDFs, DOCX ou TXT em:
chatbot/data/raw/
 manual_produto.pdf
 catalogo.pdf
 procedimentos.docx
```

### 3. Personalizar Persona

Edite o arquivo de persona:

```bash
# Chatbot
chatbot/prompts/persona.txt

# Voicebot
voicebot/prompts/persona.txt
```

---

##  Requisitos Técnicos

### Para Chatbot

| Requisito | Mínimo | Recomendado |
|-----------|--------|-------------|
| **CPU** | 4 cores | 8 cores |
| **RAM** | 8 GB | 16 GB |
| **Disco** | 50 GB | 100 GB |
| **GPU** | Não necessária | - |
| **SO** | Ubuntu 20.04+ | Ubuntu 22.04 LTS |

### Para Voicebot

| Requisito | Mínimo | Recomendado |
|-----------|--------|-------------|
| **CPU** | 8 cores | 16 cores |
| **RAM** | 16 GB | 32 GB |
| **Disco** | 100 GB | 200 GB |
| **GPU** | 6 GB VRAM | 12+ GB VRAM |
| **SO** | Ubuntu 20.04+ | Ubuntu 22.04 LTS |

** Importante**: Voicebot sem GPU terá performance muito limitada (30s+ por resposta)

---

##  Arquitetura

```

   Cliente   
  (Browser)  

        HTTP
       

   Nginx       (Reverse Proxy)

       
       

  FastAPI      (Backend API)

       
       
                                   
      
 ChromaDB      Ollama      Whisper/ 
  (RAG)        (LLM)         TTS    
      
```

---

##  Variáveis de Ambiente

Crie um arquivo `.env` na pasta do agente (opcional):

```bash
# Chatbot/Voicebot
OLLAMA_HOST=http://localhost:11500
OLLAMA_MODEL=mistral:7b-instruct
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Voicebot (se usar APIs externas)
OPENAI_API_KEY=sk-...
```

---

##  Dependências

Instaladas automaticamente pelos scripts de setup:

- **Python**: FastAPI, Uvicorn, ChromaDB, Sentence-Transformers
- **Sistema**: Ollama, Nginx, Supervisor
- **Voicebot**: Faster-Whisper, Bark/Piper (TTS)

---

##  Troubleshooting Comum

### "Erro ao clonar repositório"

Verifique se o Git está instalado:
```bash
git --version
```

### "Permissão negada (SSH)"

Ajuste permissões da chave:
```bash
chmod 400 sua-chave.pem
```

### "Ollama not found"

Instale Ollama:
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### "No vectorstore found"

Processe documentos primeiro:
```bash
python ingest/ingest.py
```

---

##  Suporte

- **Issues**: Abra uma issue no GitHub
- **Docs**: Consulte os READMEs específicos de cada agente
- **Logs**: Verifique logs em `/var/log/` (produção)

---

##  Licença

[Adicione sua licença aqui]

---

##  Contribuindo

1. Fork o projeto
2. Crie uma branch: `git checkout -b feature/nova-feature`
3. Commit: `git commit -m 'Adiciona nova feature'`
4. Push: `git push origin feature/nova-feature`
5. Abra um Pull Request

---

##  Roadmap

- [x] Chatbot com RAG
- [x] Multi-agente
- [x] Deploy em VM
- [x] Frontend web
- [ ] Voicebot com GPU
- [ ] Autenticação de usuários
- [ ] Dashboard de analytics
- [ ] Docker/Kubernetes
- [ ] Testes automatizados

---

**Desenvolvido com  para IVIBE**
