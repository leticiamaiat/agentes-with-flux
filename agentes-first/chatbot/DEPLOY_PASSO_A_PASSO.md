#  Guia de Deploy Passo a Passo - VM Ubuntu

##  Pré-requisitos

-  Repositório clonado: `git clone https://github.com/SEU_USUARIO/ivibe-agentes.git`
-  Chave SSH para o servidor (arquivo `.pem`)
-  IP ou domínio do servidor
-  Acesso SSH configurado com privilégios sudo

**Variáveis que você precisa substituir nos comandos:**
- `sua-chave.pem` = caminho da sua chave SSH
- `IP` = IP do seu servidor (ex: 201.49.23.97)
- `usuario` = usuário SSH (geralmente `ubuntu` ou `root`)

---

##  Passo 1: Conectar na VM

### Conectar via SSH:

```bash
# Conecte no servidor (substitua as variáveis)
ssh -i sua-chave.pem usuario@IP
```

**Exemplo:**
```bash
ssh -i ~/.ssh/servidor.pem ubuntu@201.49.23.97
```

** Se der erro de permissões no Windows:**
- Clique com botão direito em `ssh-chatbot.pem`
- Propriedades → Segurança → Avançado
- Desabilitar herança → Remover todas as permissões herdadas
- Adicionar → Selecione seu usuário → Controle total

---

##  Passo 2: Preparar a VM (dentro da VM via SSH)

### 2.1 Atualizar o sistema

```bash
sudo apt update && sudo apt upgrade -y
```

### 2.2 Instalar Python 3.11+

```bash
# Verificar versão atual
python3 --version

# Se for menor que 3.11, instalar:
sudo apt install python3.11 python3.11-venv python3-pip -y

# Criar link simbólico
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1
```

### 2.3 Instalar dependências do sistema

```bash
sudo apt install -y \
    build-essential \
    curl \
    git \
    nginx \
    supervisor
```

### 2.4 Instalar Ollama

```bash
# Baixar e instalar
curl -fsSL https://ollama.com/install.sh | sh

# Verificar instalação
ollama --version

# Baixar o modelo Llama3
ollama pull llama3:8b

# Testar
ollama run llama3:8b "Olá, está funcionando?"
```

**⏱ Aguarde**: O download do modelo pode levar 5-10 minutos (4.7GB)

---

##  Passo 3: Transferir arquivos para a VM

### No seu computador (após clonar do GitHub):

```bash
# Clone o repositório (se ainda não fez)
git clone https://github.com/SEU_USUARIO/ivibe-agentes.git
cd ivibe-agentes/chatbot

# Transferir todo o projeto
scp -i sua-chave.pem -r * usuario@IP:~/chatbot/
```

**Exemplo:**
```bash
scp -i ~/.ssh/servidor.pem -r * ubuntu@201.49.23.97:~/chatbot/
```

**⏱ Aguarde**: Transferência pode levar 2-5 minutos dependendo da conexão

---

##  Passo 4: Configurar ambiente Python (na VM)

```bash
# Entrar na pasta do projeto
cd ~/chatbot

# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente virtual
source venv/bin/activate

# Atualizar pip
pip install --upgrade pip

# Instalar dependências
pip install -r requirements.txt
```

**⏱ Aguarde**: Instalação pode levar 3-5 minutos

---

##  Passo 5: Configurar o ChromaDB

```bash
# Ainda na pasta ~/chatbot com venv ativado

# Se a pasta vectorstore/chroma já existe, não precisa fazer nada
# Se não existe, criar a estrutura:
mkdir -p vectorstore/chroma

# Se quiser adicionar documentos, coloque em data/raw/ e execute:
# python ingest/ingest.py
```

---

##  Passo 6: Testar a API localmente

```bash
# Ativar ambiente virtual (se não estiver ativo)
source venv/bin/activate

# Entrar na pasta do projeto
cd ~/chatbot

# Iniciar a API
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

** Se aparecer:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```
**Está funcionando!** Pressione `Ctrl+C` para parar.

### Testar de outro terminal:

```bash
# Abra outro terminal SSH
ssh -i ssh-chatbot.pem ubuntu@201.49.23.97

# Teste o endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Olá!"}'
```

---

##  Passo 7: Configurar para rodar 24/7 com Supervisor

### 7.1 Criar arquivo de configuração do Supervisor

```bash
sudo nano /etc/supervisor/conf.d/chatbot.conf
```

**Cole este conteúdo:**

```ini
[program:chatbot-api]
directory=/home/ubuntu/chatbot
command=/home/ubuntu/chatbot/venv/bin/python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
user=ubuntu
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/chatbot-api.err.log
stdout_logfile=/var/log/chatbot-api.out.log
environment=HOME="/home/ubuntu",USER="ubuntu"

[program:ollama-serve]
command=/usr/local/bin/ollama serve
user=ubuntu
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/ollama.err.log
stdout_logfile=/var/log/ollama.out.log
environment=HOME="/home/ubuntu",USER="ubuntu"
```

**Salvar:** `Ctrl+O` → `Enter` → `Ctrl+X`

### 7.2 Aplicar configuração

```bash
# Recarregar configuração
sudo supervisorctl reread
sudo supervisorctl update

# Iniciar serviços
sudo supervisorctl start ollama-serve
sudo supervisorctl start chatbot-api

# Verificar status
sudo supervisorctl status
```

** Deve aparecer:**
```
chatbot-api                      RUNNING   pid 1234, uptime 0:00:05
ollama-serve                     RUNNING   pid 1235, uptime 0:00:05
```

---

##  Passo 8: Configurar Nginx como Proxy Reverso

### 8.1 Criar configuração do Nginx

```bash
sudo nano /etc/nginx/sites-available/chatbot
```

**Cole este conteúdo:**

```nginx
server {
    listen 80;
    server_name IP;  # Substitua pelo seu IP ou domínio

    # Aumentar timeouts para o Ollama
    proxy_read_timeout 300s;
    proxy_connect_timeout 300s;
    proxy_send_timeout 300s;

    # Logs
    access_log /var/log/nginx/chatbot-access.log;
    error_log /var/log/nginx/chatbot-error.log;

    # API
    location /chat {
        proxy_pass http://localhost:8000/chat;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Arquivos estáticos (iframe e widget)
    location /static/ {
        proxy_pass http://localhost:8000/static/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Frontend React (se usar)
    location / {
        root /home/ubuntu/chatbot/lyve-agent-frontend/dist;
        try_files $uri $uri/ /index.html;
    }
}
```

**Salvar:** `Ctrl+O` → `Enter` → `Ctrl+X`

### 8.2 Ativar o site

```bash
# Criar link simbólico
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/

# Remover site padrão (opcional)
sudo rm /etc/nginx/sites-enabled/default

# Testar configuração
sudo nginx -t

# Se aparecer "test is successful", reiniciar nginx
sudo systemctl restart nginx

# Habilitar nginx para iniciar com o sistema
sudo systemctl enable nginx
```

---

##  Passo 9: Configurar Firewall

```bash
# Permitir HTTP (porta 80)
sudo ufw allow 80/tcp

# Permitir HTTPS (porta 443) - para uso futuro
sudo ufw allow 443/tcp

# Permitir SSH
sudo ufw allow 22/tcp

# Ativar firewall
sudo ufw enable

# Verificar status
sudo ufw status
```

---

##  Passo 10: Testar tudo funcionando

### 10.1 Verificar serviços

```bash
# Status do supervisor
sudo supervisorctl status

# Status do nginx
sudo systemctl status nginx

# Logs da API
tail -f /var/log/chatbot-api.out.log
```

### 10.2 Testar do seu computador

```bash
# Testar API (substitua IP)
curl -X POST http://IP/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Olá, está funcionando?"}'
```

**Exemplo:**
```bash
curl -X POST http://201.49.23.97/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Olá, está funcionando?"}'
```

### 10.3 Testar no navegador

Abra no navegador (substitua `IP`):

1. **API Test:**
   ```
   http://IP/chat
   ```

2. **Chat Iframe:**
   ```
   http://IP/static/chat-iframe.html
   ```

3. **Exemplos:**
   ```
   http://IP/static/examples.html
   ```

**Exemplo com IP 201.49.23.97:**
- http://201.49.23.97/chat
- http://201.49.23.97/static/chat-iframe.html

---

##  Comandos Úteis de Manutenção

### Ver logs em tempo real

```bash
# API logs
tail -f /var/log/chatbot-api.out.log

# Ollama logs
tail -f /var/log/ollama.out.log

# Nginx logs
tail -f /var/log/nginx/chatbot-access.log
```

### Reiniciar serviços

```bash
# Reiniciar API
sudo supervisorctl restart chatbot-api

# Reiniciar Ollama
sudo supervisorctl restart ollama-serve

# Reiniciar Nginx
sudo systemctl restart nginx

# Reiniciar tudo
sudo supervisorctl restart all && sudo systemctl restart nginx
```

### Parar/Iniciar serviços

```bash
# Parar
sudo supervisorctl stop chatbot-api
sudo supervisorctl stop ollama-serve

# Iniciar
sudo supervisorctl start chatbot-api
sudo supervisorctl start ollama-serve
```

### Atualizar código

```bash
# No seu computador (transferir arquivos atualizados)
cd ivibe-agentes/chatbot
scp -i sua-chave.pem -r api/ usuario@IP:~/chatbot/

# Na VM (reiniciar serviço)
sudo supervisorctl restart chatbot-api
```

**Exemplo:**
```bash
scp -i ~/.ssh/servidor.pem -r api/ ubuntu@201.49.23.97:~/chatbot/
```

---

##  Troubleshooting

###  Problema: API não inicia

```bash
# Ver erros
tail -50 /var/log/chatbot-api.err.log

# Testar manualmente
cd ~/chatbot
source venv/bin/activate
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

###  Problema: Ollama não responde

```bash
# Verificar se está rodando
ps aux | grep ollama

# Reiniciar
sudo supervisorctl restart ollama-serve

# Testar manualmente
ollama run llama3:8b "teste"
```

###  Problema: Erro 502 Bad Gateway

```bash
# Verificar se a API está rodando na porta 8000
sudo netstat -tulpn | grep 8000

# Verificar logs do nginx
tail -50 /var/log/nginx/chatbot-error.log

# Reiniciar nginx
sudo systemctl restart nginx
```

###  Problema: Timeout na primeira requisição

**Normal!** A primeira requisição demora ~8-12 segundos porque:
- Ollama carrega o modelo na memória
- ChromaDB carrega os embeddings

Requisições seguintes serão mais rápidas (3-5 segundos).

---

##  Checklist Final

- [ ] VM acessível via SSH
- [ ] Python 3.11+ instalado
- [ ] Ollama instalado e modelo llama3:8b baixado
- [ ] Arquivos transferidos para `~/chatbot`
- [ ] Dependências Python instaladas
- [ ] Supervisor configurado e serviços rodando
- [ ] Nginx configurado e rodando
- [ ] Firewall configurado (portas 80, 443, 22)
- [ ] API respondendo em `http://201.49.23.97/chat`
- [ ] Chat iframe acessível em `http://201.49.23.97/static/chat-iframe.html`
- [ ] Widget  acessível em `http://201.49.23.97/static/chat-widget.js`

---

##  Pronto!

Seu chatbot está rodando 24/7 na VM!

**URLs finais** (substitua `IP`):
-  API: `http://IP/chat`
-  Chat Iframe: `http://IP/static/chat-iframe.html`
-  Chat Widget: `http://IP/static/chat-widget.js`
-  Exemplos: `http://IP/static/examples.html`

**Embed nos seus sites:**

```html
<!-- Iframe (substitua IP) -->
<iframe src="http://IP/static/chat-iframe.html" width="100%" style="height: 700px" frameborder="0"></iframe>

<!-- Widget (substitua IP) -->
<script src="http://IP/static/chat-widget.js"></script>
```

**Exemplo com IP 201.49.23.97:**
```html
<iframe src="http://201.49.23.97/static/chat-iframe.html" width="100%" style="height: 700px" frameborder="0"></iframe>
<script src="http://201.49.23.97/static/chat-widget.js"></script>
```
