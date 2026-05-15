# =============================================================================
# Script de Setup Automático - IVIBE Chatbot (Windows)
# =============================================================================
# Este script automatiza a configuração do chatbot no Windows
# 
# Uso:
#   .\setup.ps1
#
# Requisitos:
#   - Windows 10/11
#   - PowerShell 5.1+
#   - Ollama instalado manualmente (https://ollama.ai)
# =============================================================================

# Configurar política de execução (se necessário)
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

Write-Host "🚀 Iniciando setup do IVIBE Chatbot..." -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green

# =============================================================================
# 1. Verificar Python
# =============================================================================
Write-Host ""
Write-Host "1️⃣  Verificando Python..." -ForegroundColor Cyan

$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python instalado: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python não encontrado!" -ForegroundColor Red
    Write-Host "  Baixe em: https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# =============================================================================
# 2. Verificar Ollama
# =============================================================================
Write-Host ""
Write-Host "2️⃣  Verificando Ollama..." -ForegroundColor Cyan

$ollamaVersion = ollama --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Ollama instalado: $ollamaVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Ollama não encontrado!" -ForegroundColor Red
    Write-Host "  Baixe em: https://ollama.ai/download" -ForegroundColor Yellow
    exit 1
}

# =============================================================================
# 3. Verificar diretório do projeto
# =============================================================================
Write-Host ""
Write-Host "3️⃣  Verificando projeto..." -ForegroundColor Cyan

$projectPath = "C:\Users\Letic\OneDrive\Documents\IVIS\IVIBE Agentes\chatbot"

if (Test-Path $projectPath) {
    Set-Location $projectPath
    Write-Host "✓ Diretório do projeto: $projectPath" -ForegroundColor Green
} else {
    Write-Host "✗ Diretório não encontrado: $projectPath" -ForegroundColor Red
    exit 1
}

# =============================================================================
# 4. Criar ambiente virtual
# =============================================================================
Write-Host ""
Write-Host "4️⃣  Criando ambiente virtual..." -ForegroundColor Cyan

if (Test-Path "venv") {
    Write-Host "⚠ Ambiente virtual já existe" -ForegroundColor Yellow
} else {
    python -m venv venv
    Write-Host "✓ Ambiente virtual criado" -ForegroundColor Green
}

# =============================================================================
# 5. Instalar dependências
# =============================================================================
Write-Host ""
Write-Host "5️⃣  Instalando dependências..." -ForegroundColor Cyan

& .\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt

Write-Host "✓ Dependências instaladas" -ForegroundColor Green

# =============================================================================
# 6. Baixar modelo Mistral
# =============================================================================
Write-Host ""
Write-Host "6️⃣  Verificando modelo Mistral..." -ForegroundColor Cyan

$models = ollama list
if ($models -match "mistral:7b-instruct") {
    Write-Host "⚠ Modelo já baixado" -ForegroundColor Yellow
} else {
    Write-Host "Baixando modelo (pode demorar)..." -ForegroundColor Yellow
    ollama pull mistral:7b-instruct
    Write-Host "✓ Modelo baixado" -ForegroundColor Green
}

# =============================================================================
# 7. Processar documentos
# =============================================================================
Write-Host ""
Write-Host "7️⃣  Processando documentos..." -ForegroundColor Cyan

$rawPath = Join-Path $projectPath "data\raw"
if ((Test-Path $rawPath) -and (Get-ChildItem $rawPath).Count -gt 0) {
    python -m ingest.ingest
    Write-Host "✓ Documentos processados" -ForegroundColor Green
} else {
    Write-Host "⚠ Nenhum documento em data\raw\" -ForegroundColor Yellow
    Write-Host "  Adicione arquivos e execute: python -m ingest.ingest" -ForegroundColor Yellow
}

# =============================================================================
# 8. Criar scripts de inicialização
# =============================================================================
Write-Host ""
Write-Host "8️⃣  Criando scripts de inicialização..." -ForegroundColor Cyan

# Script para iniciar Ollama
$startOllamaScript = @"
@echo off
echo Iniciando Ollama...
ollama serve
"@
$startOllamaScript | Out-File -FilePath "start_ollama.bat" -Encoding ASCII

# Script para iniciar API
$startApiScript = @"
@echo off
echo Ativando ambiente virtual...
call venv\Scripts\activate.bat
echo Iniciando API...
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
pause
"@
$startApiScript | Out-File -FilePath "start_api.bat" -Encoding ASCII

# Script para adicionar documentos
$ingestScript = @"
@echo off
echo Ativando ambiente virtual...
call venv\Scripts\activate.bat
echo Processando documentos...
python -m ingest.ingest
pause
"@
$ingestScript | Out-File -FilePath "ingest_documents.bat" -Encoding ASCII

# Script tudo-em-um
$startAllScript = @"
@echo off
echo ========================================
echo  IVIBE Chatbot - Inicialização
echo ========================================
echo.

echo [1/3] Iniciando Ollama...
start /min cmd /c "ollama serve"
timeout /t 5 /nobreak > nul

echo [2/3] Verificando Ollama...
curl http://localhost:11434/api/tags > nul 2>&1
if errorlevel 1 (
    echo ERRO: Ollama não está rodando
    pause
    exit /b 1
)

echo [3/3] Iniciando API...
call venv\Scripts\activate.bat
start cmd /k "uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"

echo.
echo ✓ Sistema iniciado com sucesso!
echo.
echo Acessos:
echo   - API:  http://localhost:8000/chat
echo   - Docs: http://localhost:8000/docs
echo.
echo Pressione qualquer tecla para abrir o navegador...
pause > nul

start http://localhost:8000/docs

exit
"@
$startAllScript | Out-File -FilePath "start.bat" -Encoding ASCII

Write-Host "✓ Scripts criados:" -ForegroundColor Green
Write-Host "  - start.bat              (inicia tudo)" -ForegroundColor White
Write-Host "  - start_ollama.bat       (apenas Ollama)" -ForegroundColor White
Write-Host "  - start_api.bat          (apenas API)" -ForegroundColor White
Write-Host "  - ingest_documents.bat   (processar docs)" -ForegroundColor White

# =============================================================================
# 9. Testar instalação
# =============================================================================
Write-Host ""
Write-Host "9️⃣  Testando instalação..." -ForegroundColor Cyan

# Verificar se Ollama está rodando
$ollamaRunning = $false
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method Get -TimeoutSec 2 -ErrorAction SilentlyContinue
    if ($response.StatusCode -eq 200) {
        $ollamaRunning = $true
        Write-Host "✓ Ollama está rodando" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠ Ollama não está rodando" -ForegroundColor Yellow
    Write-Host "  Execute: ollama serve" -ForegroundColor Yellow
}

# =============================================================================
# 10. Resumo
# =============================================================================
Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "✅ Setup concluído com sucesso!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Informações do sistema:" -ForegroundColor Cyan
Write-Host "   - Python: $pythonVersion"
Write-Host "   - Ollama: $ollamaVersion"
Write-Host "   - Projeto: $projectPath"
Write-Host ""
Write-Host "🚀 Para iniciar o sistema:" -ForegroundColor Cyan
Write-Host "   1. Execute: start.bat" -ForegroundColor Yellow
Write-Host "   2. Aguarde ~10 segundos"
Write-Host "   3. Acesse: http://localhost:8000/docs"
Write-Host ""
Write-Host "📝 Para adicionar documentos:" -ForegroundColor Cyan
Write-Host "   1. Coloque arquivos em: data\raw\" -ForegroundColor Yellow
Write-Host "   2. Execute: ingest_documents.bat"
Write-Host ""
Write-Host "🔧 Comandos manuais:" -ForegroundColor Cyan
Write-Host "   - Iniciar Ollama:  ollama serve" -ForegroundColor Yellow
Write-Host "   - Iniciar API:     .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host "                      uvicorn api.main:app --reload"
Write-Host ""
Write-Host "📚 Documentação:" -ForegroundColor Cyan
Write-Host "   - README.md"
Write-Host "   - DEPLOYMENT.md"
Write-Host "   - EXAMPLES.md"
Write-Host "   - FAQ.md"
Write-Host ""
Write-Host "✓ Pronto para usar! 🎉" -ForegroundColor Green
Write-Host ""

# Perguntar se deseja iniciar agora
$response = Read-Host "Deseja iniciar o sistema agora? (S/N)"
if ($response -eq "S" -or $response -eq "s") {
    Write-Host ""
    Write-Host "Iniciando sistema..." -ForegroundColor Yellow
    Start-Process "start.bat"
}
