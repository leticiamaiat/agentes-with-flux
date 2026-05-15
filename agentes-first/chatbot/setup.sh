#!/bin/bash
# =============================================================================
# Script de Setup Automático - IVIBE Chatbot
# =============================================================================
# Este script automatiza a instalação completa do chatbot em uma VM Linux
# 
# Uso:
#   chmod +x setup.sh
#   ./setup.sh
#
# Requisitos:
#   - Ubuntu 20.04+ ou Debian 11+
#   - Acesso sudo
# =============================================================================

set -e  # Parar em caso de erro

echo "🚀 Iniciando setup do IVIBE Chatbot..."
echo "======================================"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Função para imprimir com cor
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# =============================================================================
# 1. Verificar sistema
# =============================================================================
echo ""
echo "1️⃣  Verificando sistema operacional..."

if [[ -f /etc/os-release ]]; then
    . /etc/os-release
    print_status "Sistema: $NAME $VERSION"
else
    print_error "Sistema operacional não suportado"
    exit 1
fi

# =============================================================================
# 2. Atualizar sistema
# =============================================================================
echo ""
echo "2️⃣  Atualizando sistema..."

sudo apt update
sudo apt upgrade -y
sudo apt install -y curl wget git build-essential software-properties-common

print_status "Sistema atualizado"

# =============================================================================
# 3. Instalar Python 3.11
# =============================================================================
echo ""
echo "3️⃣  Instalando Python 3.11..."

if command -v python3.11 &> /dev/null; then
    print_warning "Python 3.11 já instalado"
else
    sudo add-apt-repository -y ppa:deadsnakes/ppa
    sudo apt update
    sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip
    print_status "Python 3.11 instalado"
fi

python3.11 --version

# =============================================================================
# 4. Instalar Ollama
# =============================================================================
echo ""
echo "4️⃣  Instalando Ollama..."

if command -v ollama &> /dev/null; then
    print_warning "Ollama já instalado"
else
    curl -fsSL https://ollama.ai/install.sh | sh
    print_status "Ollama instalado"
fi

ollama --version

# =============================================================================
# 5. Iniciar Ollama
# =============================================================================
echo ""
echo "5️⃣  Iniciando Ollama..."

# Criar serviço systemd
sudo tee /etc/systemd/system/ollama.service > /dev/null <<EOF
[Unit]
Description=Ollama LLM Service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$USER
Group=$USER
ExecStart=/usr/local/bin/ollama serve
Environment="OLLAMA_HOST=0.0.0.0:11434"
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable ollama
sudo systemctl start ollama

print_status "Ollama iniciado"

# Aguardar Ollama estar pronto
sleep 5

# =============================================================================
# 6. Baixar modelo Mistral
# =============================================================================
echo ""
echo "6️⃣  Baixando modelo Mistral 7B (pode demorar)..."

ollama pull mistral:7b-instruct

print_status "Modelo baixado"

# =============================================================================
# 7. Configurar projeto
# =============================================================================
echo ""
echo "7️⃣  Configurando projeto Python..."

# Se já estiver em chatbot/, não precisa criar
if [[ ! -d ~/chatbot ]]; then
    print_warning "Diretório ~/chatbot não encontrado. Crie e transfira os arquivos primeiro."
    exit 1
fi

cd ~/chatbot

# Criar ambiente virtual
if [[ ! -d venv ]]; then
    python3.11 -m venv venv
    print_status "Ambiente virtual criado"
else
    print_warning "Ambiente virtual já existe"
fi

# Ativar e instalar dependências
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

print_status "Dependências instaladas"

# =============================================================================
# 8. Ingerir documentos
# =============================================================================
echo ""
echo "8️⃣  Processando documentos..."

if [[ -d data/raw ]] && [[ "$(ls -A data/raw)" ]]; then
    python -m ingest.ingest
    print_status "Documentos processados"
else
    print_warning "Nenhum documento encontrado em data/raw/"
    print_warning "Adicione arquivos em data/raw/ e execute: python -m ingest.ingest"
fi

# =============================================================================
# 9. Criar serviço systemd para API
# =============================================================================
echo ""
echo "9️⃣  Criando serviço systemd..."

sudo tee /etc/systemd/system/chatbot.service > /dev/null <<EOF
[Unit]
Description=IVIBE Chatbot API
After=network.target ollama.service
Requires=ollama.service

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=$HOME/chatbot
Environment="PATH=$HOME/chatbot/venv/bin"
Environment="PYTHONUNBUFFERED=1"
ExecStart=$HOME/chatbot/venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 2
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable chatbot
sudo systemctl start chatbot

print_status "Serviço criado e iniciado"

# =============================================================================
# 10. Configurar firewall
# =============================================================================
echo ""
echo "🔟 Configurando firewall..."

if command -v ufw &> /dev/null; then
    sudo ufw allow 22/tcp
    sudo ufw allow 8000/tcp
    sudo ufw --force enable
    print_status "Firewall configurado"
else
    print_warning "UFW não disponível, configure o firewall manualmente"
fi

# =============================================================================
# 11. Teste da API
# =============================================================================
echo ""
echo "1️⃣1️⃣  Testando API..."

sleep 5  # Aguardar API iniciar

if curl -s -X POST "http://localhost:8000/chat" \
   -H "Content-Type: application/json" \
   -d '{"message": "teste"}' | grep -q "reply"; then
    print_status "API funcionando!"
else
    print_error "API não respondeu corretamente"
    echo "Execute: sudo journalctl -u chatbot -n 50"
fi

# =============================================================================
# 12. Resumo
# =============================================================================
echo ""
echo "======================================"
echo "✅ Setup concluído com sucesso!"
echo "======================================"
echo ""
echo "📊 Informações do sistema:"
echo "   - Python: $(python3.11 --version)"
echo "   - Ollama: $(ollama --version)"
echo "   - Modelo: mistral:7b-instruct"
echo ""
echo "🌐 Acessos:"
echo "   - Local:   http://localhost:8000/chat"
echo "   - Externo: http://$(curl -s ifconfig.me):8000/chat"
echo "   - Docs:    http://localhost:8000/docs"
echo ""
echo "🔧 Comandos úteis:"
echo "   - Ver status:      sudo systemctl status chatbot"
echo "   - Ver logs:        sudo journalctl -u chatbot -f"
echo "   - Reiniciar API:   sudo systemctl restart chatbot"
echo "   - Parar API:       sudo systemctl stop chatbot"
echo ""
echo "📚 Documentação:"
echo "   - README:     ~/chatbot/README.md"
echo "   - Deploy:     ~/chatbot/DEPLOYMENT.md"
echo "   - Exemplos:   ~/chatbot/EXAMPLES.md"
echo "   - FAQ:        ~/chatbot/FAQ.md"
echo ""
echo "🎯 Próximos passos:"
echo "   1. Adicione documentos em ~/chatbot/data/raw/"
echo "   2. Execute: python -m ingest.ingest"
echo "   3. Teste: curl -X POST http://localhost:8000/chat -H 'Content-Type: application/json' -d '{\"message\": \"teste\"}'"
echo ""
print_status "Pronto para usar! 🚀"
