# Script de Setup do IVIBE Voicebot (Windows PowerShell)
# Configura ambiente Python e instala dependências

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  IVIBE Voicebot - Setup" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Verificar se Python está instalado
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python encontrado: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python não encontrado. Por favor, instale Python 3.8 ou superior." -ForegroundColor Red
    exit 1
}

Write-Host ""

# Criar ambiente virtual
Write-Host "📦 Criando ambiente virtual..." -ForegroundColor Yellow
python -m venv venv

# Ativar ambiente virtual
Write-Host "🔧 Ativando ambiente virtual..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Atualizar pip
Write-Host "⬆️  Atualizando pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Instalar dependências
Write-Host "📥 Instalando dependências..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "  ✅ Setup concluído com sucesso!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "Próximos passos:" -ForegroundColor Cyan
Write-Host "1. Configure a variável OPENAI_API_KEY:"
Write-Host "   `$env:OPENAI_API_KEY='sua-chave-aqui'" -ForegroundColor Yellow
Write-Host ""
Write-Host "2. Ative o ambiente virtual:"
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host ""
Write-Host "3. Inicie a API:"
Write-Host "   uvicorn api.main:app --host 0.0.0.0 --port 8001 --reload" -ForegroundColor Yellow
Write-Host ""
Write-Host "4. Acesse: http://localhost:8001/static/voice-chat.html" -ForegroundColor Yellow
Write-Host ""
