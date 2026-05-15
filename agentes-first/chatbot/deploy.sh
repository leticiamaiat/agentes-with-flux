#!/bin/bash

###############################################################################
# Script de Deploy Automatizado - IVIBE Chatbot
# VM: Ubuntu 22.04 @ 201.49.23.97
###############################################################################

set -e  # Parar em caso de erro

echo "🚀 Iniciando deploy do IVIBE Chatbot..."
echo "================================================"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Função para print colorido
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# Verificar se está rodando como ubuntu
if [ "$USER" != "ubuntu" ]; then
    print_error "Este script deve ser executado como usuário ubuntu"
    exit 1
fi

###############################################################################
# Passo 1: Atualizar sistema
###############################################################################
echo ""
echo "📦 Passo 1: Atualizando sistema..."
sudo apt update -qq
sudo apt upgrade -y -qq
print_success "Sistema atualizado"

###############################################################################
# Passo 2: Instalar dependências
###############################################################################
echo ""
echo "🔧 Passo 2: Instalando dependências..."

# Python
if ! command -v python3.11 &> /dev/null; then
    print_info "Instalando Python 3.11..."
    sudo apt install -y python3.11 python3.11-venv python3-pip
    sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1
    print_success "Python 3.11 instalado"
else
    print_success "Python 3.11 já instalado"
fi

# Build essentials
sudo apt install -y build-essential curl git nginx supervisor -qq
print_success "Dependências instaladas"

###############################################################################
# Passo 3: Instalar Ollama
###############################################################################
echo ""
echo "🤖 Passo 3: Configurando Ollama..."

if ! command -v ollama &> /dev/null; then
    print_info "Instalando Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
    print_success "Ollama instalado"
else
    print_success "Ollama já instalado"
fi

# Iniciar Ollama em background
print_info "Iniciando Ollama..."
ollama serve > /dev/null 2>&1 &
sleep 5

# Baixar modelo se não existir
if ! ollama list | grep -q "llama3:8b"; then
    print_info "Baixando modelo llama3:8b (isso pode demorar 5-10 minutos)..."
    ollama pull llama3:8b
    print_success "Modelo llama3:8b baixado"
else
    print_success "Modelo llama3:8b já existe"
fi

###############################################################################
# Passo 4: Configurar projeto Python
###############################################################################
echo ""
echo "🐍 Passo 4: Configurando ambiente Python..."

cd ~/chatbot

# Criar venv se não existir
if [ ! -d "venv" ]; then
    print_info "Criando ambiente virtual..."
    python3 -m venv venv
    print_success "Ambiente virtual criado"
else
    print_success "Ambiente virtual já existe"
fi

# Ativar venv e instalar dependências
source venv/bin/activate
pip install --upgrade pip -qq
print_info "Instalando dependências Python..."
pip install -r requirements.txt -qq
print_success "Dependências Python instaladas"

###############################################################################
# Passo 5: Configurar vectorstore
###############################################################################
echo ""
echo "🗄️  Passo 5: Verificando vectorstore..."

if [ ! -d "vectorstore/chroma" ]; then
    print_info "Criando estrutura do vectorstore..."
    mkdir -p vectorstore/chroma
    print_success "Vectorstore criado"
else
    print_success "Vectorstore já existe"
fi

###############################################################################
# Passo 6: Testar API
###############################################################################
echo ""
echo "🧪 Passo 6: Testando API..."

# Iniciar API temporariamente
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 > /tmp/api-test.log 2>&1 &
API_PID=$!
sleep 5

# Testar endpoint
if curl -s -f -X POST http://localhost:8000/chat \
    -H "Content-Type: application/json" \
    -d '{"message":"teste"}' > /dev/null; then
    print_success "API está respondendo"
else
    print_error "API não está respondendo"
    cat /tmp/api-test.log
    kill $API_PID 2>/dev/null || true
    exit 1
fi

# Parar API temporária
kill $API_PID 2>/dev/null || true
sleep 2

###############################################################################
# Passo 7: Configurar Supervisor
###############################################################################
echo ""
echo "⚙️  Passo 7: Configurando Supervisor..."

# Criar configuração do Supervisor
sudo tee /etc/supervisor/conf.d/chatbot.conf > /dev/null << 'EOF'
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
EOF

# Aplicar configuração
sudo supervisorctl reread
sudo supervisorctl update
sleep 3

# Iniciar serviços
sudo supervisorctl start ollama-serve 2>/dev/null || true
sleep 3
sudo supervisorctl start chatbot-api 2>/dev/null || true
sleep 3

# Verificar status
if sudo supervisorctl status | grep -q "RUNNING"; then
    print_success "Serviços do Supervisor iniciados"
    sudo supervisorctl status
else
    print_error "Erro ao iniciar serviços"
    sudo supervisorctl status
    exit 1
fi

###############################################################################
# Passo 8: Configurar Nginx
###############################################################################
echo ""
echo "🌐 Passo 8: Configurando Nginx..."

# Criar configuração do Nginx
sudo tee /etc/nginx/sites-available/chatbot > /dev/null << 'EOF'
server {
    listen 80;
    server_name 201.49.23.97;

    # Aumentar timeouts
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

    # Arquivos estáticos
    location /static/ {
        proxy_pass http://localhost:8000/static/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Frontend React
    location / {
        root /home/ubuntu/chatbot/lyve-agent-frontend/dist;
        try_files $uri $uri/ /index.html;
    }
}
EOF

# Ativar site
sudo ln -sf /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Testar configuração
if sudo nginx -t; then
    print_success "Configuração do Nginx válida"
else
    print_error "Erro na configuração do Nginx"
    exit 1
fi

# Reiniciar nginx
sudo systemctl restart nginx
sudo systemctl enable nginx
print_success "Nginx configurado e rodando"

###############################################################################
# Passo 9: Configurar Firewall
###############################################################################
echo ""
echo "🔥 Passo 9: Configurando Firewall..."

sudo ufw allow 80/tcp -q
sudo ufw allow 443/tcp -q
sudo ufw allow 22/tcp -q
echo "y" | sudo ufw enable
print_success "Firewall configurado"

###############################################################################
# Passo 10: Verificação final
###############################################################################
echo ""
echo "✅ Passo 10: Verificação final..."

sleep 5

# Testar API via nginx
if curl -s -f http://localhost/chat \
    -X POST \
    -H "Content-Type: application/json" \
    -d '{"message":"teste de deploy"}' > /dev/null; then
    print_success "API acessível via Nginx"
else
    print_error "API não acessível via Nginx"
    echo "Logs do Nginx:"
    sudo tail -20 /var/log/nginx/chatbot-error.log
    exit 1
fi

# Verificar arquivos estáticos
if curl -s -f http://localhost/static/chat-iframe.html > /dev/null; then
    print_success "Arquivos estáticos acessíveis"
else
    print_error "Arquivos estáticos não acessíveis"
fi

###############################################################################
# Conclusão
###############################################################################
echo ""
echo "================================================"
echo "🎉 Deploy concluído com sucesso!"
echo "================================================"
echo ""
echo "📊 Status dos serviços:"
sudo supervisorctl status
echo ""
echo "🔗 URLs disponíveis:"
echo "   • API: http://201.49.23.97/chat"
echo "   • Chat Iframe: http://201.49.23.97/static/chat-iframe.html"
echo "   • Chat Widget: http://201.49.23.97/static/chat-widget.js"
echo "   • Exemplos: http://201.49.23.97/static/examples.html"
echo ""
echo "📝 Comandos úteis:"
echo "   • Ver logs da API: tail -f /var/log/chatbot-api.out.log"
echo "   • Ver logs do Ollama: tail -f /var/log/ollama.out.log"
echo "   • Reiniciar API: sudo supervisorctl restart chatbot-api"
echo "   • Status dos serviços: sudo supervisorctl status"
echo ""
echo "✨ Tudo pronto para uso!"
