#  Guia Completo de Deploy em VM

## Índice
- [Preparação da VM](#preparação-da-vm)
- [Deploy Manual](#deploy-manual)
- [Deploy com Systemd](#deploy-com-systemd)
- [Deploy com Docker](#deploy-com-docker)
- [Configuração de Firewall](#configuração-de-firewall)
- [HTTPS com Nginx](#https-com-nginx)
- [Monitoramento](#monitoramento)

---

##  Preparação da VM

### Requisitos Mínimos

| Recurso | Mínimo | Recomendado |
|---------|--------|-------------|
| **CPU** | 2 cores | 4+ cores |
| **RAM** | 4 GB | 8+ GB |
| **Disco** | 20 GB | 50+ GB |
| **OS** | Ubuntu 20.04+ | Ubuntu 22.04 LTS |

### 1. Criar VM

**Azure:**
```bash
az vm create \
  --resource-group ivibe-rg \
  --name chatbot-vm \
  --image Ubuntu2204 \
  --size Standard_D2s_v3 \
  --admin-username azureuser \
  --generate-ssh-keys
```

**AWS:**
```bash
aws ec2 run-instances \
  --image-id ami-0c7217cdde317cfec \
  --instance-type t3.medium \
  --key-name my-key \
  --security-group-ids sg-xxx
```

**Google Cloud:**
```bash
gcloud compute instances create chatbot-vm \
  --machine-type=e2-standard-2 \
  --image-family=ubuntu-2204-lts \
  --image-project=ubuntu-os-cloud
```

### 2. Conectar à VM

```powershell
# Do Windows
ssh usuario@IP_DA_VM

# Ou usando chave
ssh -i caminho/para/chave.pem usuario@IP_DA_VM
```

---

##  Deploy Manual

### Passo 1: Atualizar Sistema

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y build-essential curl git
```

### Passo 2: Instalar Python 3.11

```bash
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev
```

### Passo 3: Instalar Ollama

```bash
curl -fsSL https://ollama.ai/install.sh | sh

# Verificar instalação
ollama --version
```

### Passo 4: Transferir Projeto

**Opção A: Via SCP (do Windows)**
```powershell
scp -r "C:\Users\Letic\OneDrive\Documents\IVIS\IVIBE Agentes\chatbot" usuario@IP_DA_VM:/home/usuario/
```

**Opção B: Via Git**
```bash
cd ~
git clone https://github.com/seu-usuario/chatbot.git
cd chatbot
```

**Opção C: Via rsync**
```bash
rsync -avz --progress chatbot/ usuario@IP_DA_VM:~/chatbot/
```

### Passo 5: Configurar Ambiente Python

```bash
cd ~/chatbot

# Criar ambiente virtual
python3.11 -m venv venv

# Ativar
source venv/bin/activate

# Instalar dependências
pip install --upgrade pip
pip install -r requirements.txt
```

### Passo 6: Baixar Modelo Ollama

```bash
ollama pull mistral:7b-instruct

# Verificar
ollama list
```

### Passo 7: Ingerir Documentos

```bash
# Certifique-se que os documentos estão em data/raw/
python -m ingest.ingest
```

### Passo 8: Iniciar Serviços

```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: API
source venv/bin/activate
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Passo 9: Testar

```bash
# De outro terminal
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Olá!"}'
```

---

##  Deploy com Systemd (Produção)

### 1. Criar Serviço Ollama

```bash
sudo nano /etc/systemd/system/ollama.service
```

```ini
[Unit]
Description=Ollama LLM Service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=usuario
Group=usuario
ExecStart=/usr/local/bin/ollama serve
Environment="OLLAMA_HOST=0.0.0.0:11500"
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

### 2. Criar Serviço Chatbot

```bash
sudo nano /etc/systemd/system/chatbot.service
```

```ini
[Unit]
Description=IVIBE Chatbot API
After=network.target ollama.service
Requires=ollama.service

[Service]
Type=simple
User=usuario
Group=usuario
WorkingDirectory=/home/usuario/chatbot
Environment="PATH=/home/usuario/chatbot/venv/bin"
Environment="PYTHONUNBUFFERED=1"
ExecStart=/home/usuario/chatbot/venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 2
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 3. Habilitar e Iniciar

```bash
# Recarregar configurações
sudo systemctl daemon-reload

# Habilitar inicialização automática
sudo systemctl enable ollama
sudo systemctl enable chatbot

# Iniciar serviços
sudo systemctl start ollama
sleep 5  # Aguardar Ollama iniciar
sudo systemctl start chatbot

# Verificar status
sudo systemctl status ollama
sudo systemctl status chatbot
```

### 4. Comandos Úteis

```bash
# Ver logs em tempo real
sudo journalctl -u chatbot -f

# Reiniciar serviço
sudo systemctl restart chatbot

# Parar serviço
sudo systemctl stop chatbot

# Ver logs das últimas 100 linhas
sudo journalctl -u chatbot -n 100
```

---

##  Deploy com Docker

### Opção 1: Docker Compose (Recomendado)

#### 1. Criar Dockerfile

```bash
nano Dockerfile
```

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .

# Instalar dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY . .

# Expor porta
EXPOSE 8000

# Comando de inicialização
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 2. Criar docker-compose.yml

```bash
nano docker-compose.yml
```

```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    container_name: ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    restart: unless-stopped
    environment:
      - OLLAMA_HOST=0.0.0.0:11434

  chatbot:
    build: .
    container_name: chatbot
    ports:
      - "8000:8000"
    depends_on:
      - ollama
    environment:
      - OLLAMA_URL=http://ollama:11434/api/chat
    volumes:
      - ./vectorstore:/app/vectorstore
      - ./data:/app/data
    restart: unless-stopped

volumes:
  ollama_data:
```

#### 3. Criar .dockerignore

```bash
nano .dockerignore
```

```
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
venv/
env/
.git/
.gitignore
*.md
.vscode/
```

#### 4. Build e Deploy

```bash
# Build
docker-compose build

# Iniciar
docker-compose up -d

# Baixar modelo Ollama (apenas primeira vez)
docker exec ollama ollama pull mistral:7b-instruct

# Ingerir documentos
docker exec chatbot python -m ingest.ingest

# Ver logs
docker-compose logs -f

# Parar
docker-compose down
```

### Opção 2: Docker Individual

```bash
# Build imagem
docker build -t ivibe-chatbot .

# Executar
docker run -d \
  --name chatbot \
  -p 8000:8000 \
  -v $(pwd)/vectorstore:/app/vectorstore \
  ivibe-chatbot
```

---

##  Configuração de Firewall

### Ubuntu (UFW)

```bash
# Habilitar UFW
sudo ufw enable

# Permitir SSH
sudo ufw allow 22/tcp

# Permitir API
sudo ufw allow 8000/tcp

# Permitir Ollama (se necessário acesso externo)
sudo ufw allow 11434/tcp

# Permitir HTTP/HTTPS (se usar Nginx)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Verificar regras
sudo ufw status verbose
```

### Azure (Network Security Group)

```bash
az network nsg rule create \
  --resource-group ivibe-rg \
  --nsg-name chatbot-nsg \
  --name AllowHTTP \
  --priority 100 \
  --destination-port-ranges 8000 \
  --protocol Tcp \
  --access Allow
```

### AWS (Security Group)

```bash
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxx \
  --protocol tcp \
  --port 8000 \
  --cidr 0.0.0.0/0
```

---

##  HTTPS com Nginx

### 1. Instalar Nginx

```bash
sudo apt install -y nginx
```

### 2. Configurar Nginx

```bash
sudo nano /etc/nginx/sites-available/chatbot
```

```nginx
server {
    listen 80;
    server_name seu-dominio.com www.seu-dominio.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # Timeout para respostas longas
        proxy_read_timeout 180s;
        proxy_connect_timeout 180s;
    }
}
```

### 3. Ativar Site

```bash
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 4. Instalar Let's Encrypt (SSL)

```bash
sudo apt install -y certbot python3-certbot-nginx

# Obter certificado
sudo certbot --nginx -d seu-dominio.com -d www.seu-dominio.com

# Renovação automática já está configurada
```

**Agora sua API está em:** `https://seu-dominio.com/chat`

---

##  Monitoramento

### 1. Logs do Sistema

```bash
# Logs da API
sudo journalctl -u chatbot -f

# Logs do Ollama
sudo journalctl -u ollama -f

# Logs do Nginx
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### 2. Monitoramento de Recursos

```bash
# Instalar htop
sudo apt install -y htop

# Monitorar
htop

# Uso de disco
df -h

# Uso de memória
free -h
```

### 3. Script de Monitoramento

```bash
nano monitor.sh
```

```bash
#!/bin/bash

echo "=== Status dos Serviços ==="
systemctl status ollama | grep "Active:"
systemctl status chatbot | grep "Active:"

echo -e "\n=== Uso de Recursos ==="
echo "CPU: $(top -bn1 | grep "Cpu(s)" | awk '{print $2}')%"
echo "RAM: $(free -h | grep Mem | awk '{print $3 "/" $2}')"
echo "Disco: $(df -h / | tail -1 | awk '{print $5}')"

echo -e "\n=== Teste da API ==="
curl -s -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "teste"}' | grep -q "reply" && echo " API OK" || echo " API ERRO"
```

```bash
chmod +x monitor.sh
./monitor.sh
```

### 4. Configurar Alertas (Opcional)

```bash
# Instalar mailutils
sudo apt install -y mailutils

# Script de alerta
nano alert.sh
```

```bash
#!/bin/bash

if ! systemctl is-active --quiet chatbot; then
    echo "Chatbot API está offline!" | mail -s "ALERTA: Chatbot" seu@email.com
    sudo systemctl restart chatbot
fi
```

```bash
# Agendar verificação a cada 5 minutos
crontab -e
```

```
*/5 * * * * /home/usuario/alert.sh
```

---

##  Atualização do Sistema

### Atualizar Código

```bash
cd ~/chatbot
git pull origin main  # Se usando Git

# Ou via SCP
# scp -r chatbot/ usuario@IP_DA_VM:~/chatbot/

# Reiniciar serviço
sudo systemctl restart chatbot
```

### Atualizar Dependências

```bash
source venv/bin/activate
pip install -r requirements.txt --upgrade
sudo systemctl restart chatbot
```

### Atualizar Modelo Ollama

```bash
ollama pull mistral:7b-instruct
sudo systemctl restart ollama chatbot
```

---

##  Testes Pós-Deploy

### 1. Teste Local (na VM)

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "teste"}'
```

### 2. Teste Externo (do seu PC)

```powershell
curl -X POST "http://IP_DA_VM:8000/chat" `
  -H "Content-Type: application/json" `
  -d '{\"message\": \"teste\"}'
```

### 3. Teste de Carga

```bash
# Instalar Apache Bench
sudo apt install -y apache2-utils

# Testar 100 requisições com 10 concorrentes
ab -n 100 -c 10 -p request.json -T application/json http://localhost:8000/chat
```

---

##  Acesso Remoto

### Encontrar IP da VM

```bash
# IP público
curl ifconfig.me

# IP privado
hostname -I
```

### Acessar de Outros Dispositivos

**Do seu PC:**
```
http://IP_DA_VM:8000/chat
```

**De celular/tablet:**
```
http://IP_DA_VM:8000/chat
```

**Com domínio:**
```
https://seu-dominio.com/chat
```

---

##  Troubleshooting

### Serviço não inicia

```bash
# Ver erros detalhados
sudo journalctl -u chatbot -n 50 --no-pager

# Testar manualmente
cd ~/chatbot
source venv/bin/activate
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Ollama não conecta

```bash
# Verificar status
sudo systemctl status ollama

# Testar diretamente
curl http://localhost:11434/api/tags
```

### Porta 8000 já em uso

```bash
# Encontrar processo
sudo lsof -i :8000

# Matar processo
sudo kill -9 PID
```

### Sem espaço em disco

```bash
# Limpar logs antigos
sudo journalctl --vacuum-time=7d

# Limpar cache do Docker
docker system prune -a

# Limpar cache do Ollama
rm -rf ~/.ollama/models/*
ollama pull mistral:7b-instruct
```

---

##  Checklist de Deploy

- [ ] VM criada e acessível via SSH
- [ ] Sistema atualizado
- [ ] Python 3.11+ instalado
- [ ] Ollama instalado
- [ ] Modelo mistral:7b-instruct baixado
- [ ] Projeto transferido para VM
- [ ] Dependências Python instaladas
- [ ] Documentos ingeridos
- [ ] Serviços systemd configurados
- [ ] Firewall configurado
- [ ] Nginx configurado (se aplicável)
- [ ] SSL configurado (se aplicável)
- [ ] Testes executados com sucesso
- [ ] Monitoramento configurado

---

**Deploy concluído! **

Mais informações: [README.md](README.md)
