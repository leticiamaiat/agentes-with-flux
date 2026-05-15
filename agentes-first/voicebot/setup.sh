#!/bin/bash

# Script de Setup do IVIBE Voicebot
# Configura ambiente Python e instala dependências

echo "======================================"
echo "  IVIBE Voicebot - Setup"
echo "======================================"
echo ""

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale Python 3.8 ou superior."
    exit 1
fi

echo "✅ Python encontrado: $(python3 --version)"
echo ""

# Criar ambiente virtual
echo "📦 Criando ambiente virtual..."
python3 -m venv venv

# Ativar ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Atualizar pip
echo "⬆️  Atualizando pip..."
pip install --upgrade pip

# Instalar dependências
echo "📥 Instalando dependências..."
pip install -r requirements.txt

echo ""
echo "======================================"
echo "  ✅ Setup concluído com sucesso!"
echo "======================================"
echo ""
echo "Próximos passos:"
echo "1. Configure a variável OPENAI_API_KEY:"
echo "   export OPENAI_API_KEY='sua-chave-aqui'"
echo ""
echo "2. Ative o ambiente virtual:"
echo "   source venv/bin/activate"
echo ""
echo "3. Inicie a API:"
echo "   uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload"
echo ""
echo "4. Acesse: http://localhost:8001/static/voice-chat.html"
echo ""
