#  Guia de Instalação do Nó - IVIBE Chatbot

Este guia contém todas as instruções e arquivos necessários para preparar um servidor/VM que hospedará os agentes de chatbot.

---

##  Requisitos do Servidor

### Hardware Mínimo
- **CPU**: 4 cores (recomendado: 8 cores)
- **RAM**: 8 GB (recomendado: 16 GB)
- **Disco**: 50 GB livres (para modelos + dados)
- **GPU**: Não obrigatória, mas acelera muito o processamento

### Sistema Operacional
- **Linux**: Ubuntu 20.04+, Debian 11+, ou CentOS 8+
- **Acesso**: SSH com privilégios sudo

---

##  Instalação Automática (Recomendado)

### Passo 1: Clonar o repositório

No seu computador (PowerShell ou terminal):

```bash
# Clone o repositório do GitHub
git clone https://github.com/SEU_USUARIO/ivibe-agentes.git
cd ivibe-agentes/chatbot
```

### Passo 2: Transferir arquivos para o servidor

No PowerShell (Windows) ou terminal (Linux/Mac):

```powershell
# Transfira os arquivos (substitua IP e arquivo .pem)
scp -i sua-chave.pem -r * ubuntu@SEU_IP:~/chatbot/
```

**Nota**: Se não tiver a chave SSH (.pem), solicite ao administrador do servidor.

### Passo 3: Conectar no servidor

```bash
ssh -i sua-chave.pem ubuntu@SEU_IP
```

### Passo 4: Executar setup automático

```bash
cd ~/chatbot
chmod +x setup.sh
./setup.sh
```

O script irá:
1.  Atualizar o sistema
2.  Instalar Python 3.11
3.  Instalar Ollama
4.  Baixar modelo Mistral 7B (~4GB)
5.  Criar ambiente virtual Python
6.  Instalar dependências
7.  Configurar serviços systemd
8.  Configurar Nginx (reverso proxy)
9.  Iniciar servidor

**Tempo estimado**: 15-30 minutos (dependendo da internet)

---

##  Instalação Manual

### 1. Atualizar Sistema

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git build-essential python3.11 python3.11-venv python3-pip nginx supervisor
```

### 2. Instalar Ollama

```bash
# Baixar e instalar
curl -fsSL https://ollama.ai/install.sh | sh

# Verificar
ollama --version

# Baixar modelo
ollama pull mistral:7b-instruct
```

### 3. Configurar Projeto Python

```bash
# Criar estrutura
mkdir -p ~/chatbot
cd ~/chatbot

# Criar ambiente virtual
python3.11 -m venv venv
source venv/bin/activate

# Instalar dependências
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Processar Documentos (RAG)

```bash
# Adicione seus documentos em data/raw/
# Depois execute:
python ingest/ingest.py
```

### 5. Configurar Serviço (systemd)

Crie `/etc/systemd/system/chatbot.service`:

```ini
[Unit]
Description=IVIBE Chatbot API
After=network.target ollama.service
Wants=ollama.service

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/chatbot
Environment="PATH=/home/ubuntu/chatbot/venv/bin"
ExecStart=/home/ubuntu/chatbot/venv/bin/python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Ative o serviço:

```bash
sudo systemctl daemon-reload
sudo systemctl enable chatbot
sudo systemctl start chatbot
sudo systemctl status chatbot
```

### 6. Configurar Nginx (Opcional)

Crie `/etc/nginx/sites-available/chatbot`:

```nginx
server {
    listen 80;
    server_name SEU_DOMINIO_OU_IP;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Ative:

```bash
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

##  Arquivos Necessários

### Arquivos Essenciais (devem estar no servidor)

```
chatbot/
 api/
    main.py                  # API principal
 rag/
    query.py                 # Motor de busca RAG
    retriever.py             # Retrieval de documentos
 ingest/
    ingest.py                # Processamento de docs
    ingest_multi.py          # Multi-agente
 data/
    raw/                     # Seus documentos (PDF, DOCX, TXT)
 prompts/
    persona.txt              # Persona do agente
 requirements.txt             # Dependências Python
 setup.sh                     # Script de instalação (Linux)
 agents_config.json           # Configuração multi-agente
```

### Arquivos de Configuração

#### `requirements.txt`
```
chromadb
sentence-transformers
pypdf
python-docx
tqdm
fastapi
uvicorn
requests
```

#### `agents_config.json` (exemplo)
```json
{
  "wilson_borges": {
    "name": "Wilson Borges",
    "description": "Especialista em produtos farmacêuticos",
    "vectorstore_path": "./vectorstore/wilson_borges",
    "data_path": "./data/wilson_borges/raw",
    "persona_path": "./prompts/wilson_borges.txt"
  }
}
```

---

##  Configurações Importantes

### Variáveis de Ambiente (opcional)

Crie `.env`:

```bash
OLLAMA_HOST=http://localhost:11500
OLLAMA_MODEL=mistral:7b-instruct
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHROMADB_PATH=./vectorstore
```

### Firewall

```bash
# Liberar porta 8000 (API)
sudo ufw allow 8000/tcp

# Liberar porta 80 (HTTP - se usar Nginx)
sudo ufw allow 80/tcp

# Ativar firewall
sudo ufw enable
```

---

##  Verificação da Instalação

### 1. Verificar Ollama

```bash
ollama list
# Deve mostrar: mistral:7b-instruct

curl http://localhost:11434/api/tags
```

### 2. Verificar Chatbot API

```bash
curl http://localhost:8000/health

# Deve retornar:
# {"status":"healthy","model":"mistral:7b-instruct"}
```

### 3. Testar Chat

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Olá, como você funciona?"}'
```

### 4. Verificar Logs

```bash
# Logs do chatbot
sudo journalctl -u chatbot -f

# Logs do Ollama
sudo journalctl -u ollama -f
```

---

##  Troubleshooting

### Erro: "Ollama not responding"

```bash
# Reiniciar Ollama
sudo systemctl restart ollama
sudo systemctl status ollama

# Verificar se está rodando
curl http://localhost:11434/api/tags
```

### Erro: "No vectorstore found"

```bash
# Processar documentos primeiro
cd ~/chatbot
source venv/bin/activate
python ingest/ingest.py
```

### Erro: "Module not found"

```bash
# Reinstalar dependências
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### API não responde

```bash
# Verificar se está rodando
sudo systemctl status chatbot

# Reiniciar
sudo systemctl restart chatbot

# Ver logs
sudo journalctl -u chatbot -n 50
```

---

##  Monitoramento

### Recursos do Sistema

```bash
# CPU e RAM
htop

# Uso de disco
df -h

# Processos Ollama/Python
ps aux | grep -E "ollama|python"
```

### Logs em Tempo Real

```bash
# Chatbot
sudo journalctl -u chatbot -f

# Ollama
sudo journalctl -u ollama -f

# Nginx (se usar)
sudo tail -f /var/log/nginx/access.log
```

---

##  Atualização

### Atualizar código

```bash
cd ~/chatbot
git pull  # Se estiver usando Git

# Ou via SCP do Windows:
# scp -i ssh-chatbot.pem -r * ubuntu@IP:~/chatbot/

# Reiniciar serviço
sudo systemctl restart chatbot
```

### Atualizar modelo

```bash
ollama pull mistral:7b-instruct
sudo systemctl restart ollama
sudo systemctl restart chatbot
```

---

##  Recursos Adicionais

- **Documentação Ollama**: https://ollama.ai/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **ChromaDB Docs**: https://docs.trychroma.com

---

##  Dicas de Produção

1. **Use HTTPS**: Configure certificado SSL com Let's Encrypt
2. **Backup**: Configure backup automático do vectorstore
3. **Monitoramento**: Use Prometheus + Grafana
4. **Rate Limiting**: Configure limite de requisições
5. **Logs**: Configure rotação de logs
6. **Segurança**: Use firewall e mantenha sistema atualizado

---

**Última atualização**: 25 de fevereiro de 2026
