# Como Configurar Seu Ambiente de Desenvolvimento

Este guia é para desenvolvedores que clonaram o repositório e querem configurar o ambiente local.

---

##  Pré-requisitos

Antes de começar, certifique-se de ter instalado:

- **Git** ([Download](https://git-scm.com/downloads))
- **Python 3.11+** ([Download](https://www.python.org/downloads/))
- **Ollama** ([Download](https://ollama.ai/download))

---

##  Setup Inicial

### 1. Clonar o Repositório

```bash
# Clone o projeto
git clone https://github.com/SEU_USUARIO/ivibe-agentes.git
cd ivibe-agentes
```

### 2. Configurar Variáveis Personalizadas

Você precisará substituir as seguintes variáveis nos comandos:

| Variável | Descrição | Exemplo |
|----------|-----------|---------|
| `SEU_USUARIO` | Seu usuário do GitHub | `joaosilva` |
| `SEU_IP` | IP do seu servidor | `201.49.23.97` |
| `sua-chave.pem` | Caminho da sua chave SSH | `~/.ssh/servidor.pem` |
| `usuario` | Usuário SSH do servidor | `ubuntu` ou `root` |

### 3. Escolher o Agente para Desenvolver

#### Chatbot (Texto)

```bash
cd chatbot
```

#### Voicebot (Voz)

```bash
cd voicebot
```

---

##  Desenvolvimento Local

### Windows

```powershell
# Execute o script de setup
.\setup.ps1

# Ou manualmente:
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Linux/Mac

```bash
# Execute o script de setup
chmod +x setup.sh
./setup.sh

# Ou manualmente:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Adicionar Documentos

```bash
# Copie seus PDFs/DOCX para:
chatbot/data/raw/seu_documento.pdf

# Processe os documentos
python ingest/ingest.py
```

### Instalar e Configurar Ollama

```bash
# Baixar modelo
ollama pull mistral:7b-instruct

# Verificar
ollama list
```

### Iniciar Servidor de Desenvolvimento

```bash
# Ativar ambiente virtual
# Windows: .\venv\Scripts\Activate.ps1
# Linux/Mac: source venv/bin/activate

# Iniciar API
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### Testar

```bash
# Abrir no navegador
# http://localhost:8000/static/chat-iframe.html

# Ou via curl
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Olá!"}'
```

---

##  Deploy em Servidor

### 1. Preparar Servidor

Você precisará de:
- Servidor Linux (Ubuntu 20.04+)
- Acesso SSH com chave privada (.pem)
- Privilégios sudo

### 2. Transferir Arquivos

```bash
# Da pasta do projeto (chatbot ou voicebot)
scp -i ~/.ssh/sua-chave.pem -r * usuario@SEU_IP:~/chatbot/
```

### 3. Conectar no Servidor

```bash
ssh -i ~/.ssh/sua-chave.pem usuario@SEU_IP
```

### 4. Executar Setup Automático

```bash
cd ~/chatbot
chmod +x setup.sh
./setup.sh
```

O script irá:
-  Instalar Python 3.11
-  Instalar Ollama
-  Criar ambiente virtual
-  Instalar dependências
-  Configurar serviços (systemd)
-  Configurar Nginx

### 5. Verificar Instalação

```bash
# Status dos serviços
sudo systemctl status chatbot
sudo systemctl status ollama

# Testar API
curl http://localhost:8000/health
```

---

##  Configuração de Chave SSH

### Windows

Se tiver problemas de permissão:

1. Clique com botão direito no arquivo `.pem`
2. Propriedades → Segurança → Avançado
3. Desabilitar herança
4. Remover todas as permissões herdadas
5. Adicionar → Selecione seu usuário → Controle total

### Linux/Mac

```bash
chmod 400 ~/.ssh/sua-chave.pem
```

---

##  Estrutura do Projeto

```
ivibe-agentes/
 README.md                    # Este arquivo
 .gitignore                   # Arquivos ignorados pelo Git

 chatbot/                     # Agente de texto
    api/
       main.py             # FastAPI app
    rag/
       query.py            # Lógica de busca RAG
       retriever.py        # Retrieval
    ingest/
       ingest.py           # Processa documentos
       ingest_multi.py     # Multi-agente
    data/
       raw/                #  Adicione seus PDFs aqui
       processed/          # Gerado automaticamente
    prompts/
       persona.txt         # Persona do agente
    static/
       chat-iframe.html    # Frontend
       chat-widget.js      # Widget embed
    requirements.txt         # Dependências Python
    setup.sh                # Setup Linux/Mac
    setup.ps1               # Setup Windows

 voicebot/                    # Agente de voz
     (estrutura similar)
     ...
```

---

##  Desenvolvimento

### Adicionar Novo Agente

1. Edite `agents_config.json`:
```json
{
  "novo_agente": {
    "name": "Novo Agente",
    "description": "Descrição",
    "vectorstore_path": "./vectorstore/novo_agente",
    "data_path": "./data/novo_agente/raw",
    "persona_path": "./prompts/novo_agente.txt"
  }
}
```

2. Crie a pasta de dados:
```bash
mkdir -p data/novo_agente/raw
```

3. Adicione documentos e processe:
```bash
python ingest/ingest_multi.py
```

### Modificar Persona

Edite `prompts/persona.txt` com as instruções para o agente.

### Trocar Modelo LLM

```bash
# Baixar novo modelo
ollama pull llama3:8b

# Atualizar em api/main.py
# model="llama3:8b"
```

---

##  Boas Práticas

### Git

```bash
# Antes de commitar, verifique:
git status

# NUNCA adicione:
# - Chaves SSH (*.pem)
# - Variáveis de ambiente (.env)
# - Dados sensíveis (data/raw/*)
# - Vectorstores (vectorstore/*)
```

### Documentos

- Coloque apenas documentos públicos ou autorizados em `data/raw/`
- Documentos sensíveis devem estar no `.gitignore`

### Secrets

```bash
# Use variáveis de ambiente para segredos
# Nunca hardcode no código

# Exemplo - criar .env:
OPENAI_API_KEY=sk-...
OLLAMA_HOST=http://localhost:11500
```

---

##  Troubleshooting

### "ModuleNotFoundError"

```bash
# Verifique se o venv está ativado
# Windows: .\venv\Scripts\Activate.ps1
# Linux/Mac: source venv/bin/activate

# Reinstale dependências
pip install -r requirements.txt
```

### "Ollama not responding"

```bash
# Verifique se Ollama está rodando
ollama list

# Se não estiver, inicie:
ollama serve
```

### "No vectorstore found"

```bash
# Processe documentos primeiro
python ingest/ingest.py
```

### Porta 8000 já em uso

```bash
# Windows (PowerShell como Admin):
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -i :8000
kill -9 <PID>
```

---

##  Recursos

- **Documentação Ollama**: https://ollama.ai/docs
- **FastAPI**: https://fastapi.tiangolo.com
- **ChromaDB**: https://docs.trychroma.com
- **Sentence Transformers**: https://www.sbert.net

---

##  Contribuindo

1. Fork o repositório
2. Crie uma branch: `git checkout -b feature/minha-feature`
3. Faça commit: `git commit -m 'Adiciona minha feature'`
4. Push: `git push origin feature/minha-feature`
5. Abra um Pull Request

---

##  Dúvidas?

- Abra uma **Issue** no GitHub
- Consulte a documentação específica:
  - [chatbot/README.md](chatbot/README.md)
  - [voicebot/README.md](voicebot/README.md)

---

**Última atualização**: 25 de fevereiro de 2026
