"""
Script de teste rápido do voicebot - Verifica componentes
"""
import sys
import os

print("🔍 TESTE RÁPIDO DO VOICEBOT\n")
print("="*60)

# 1. Testar importações
print("\n1️⃣ Testando importações...")
try:
    import fastapi
    print("   ✅ FastAPI instalado")
except:
    print("   ❌ FastAPI não instalado")
    sys.exit(1)

try:
    from faster_whisper import WhisperModel
    print("   ✅ Faster-Whisper instalado")
except:
    print("   ❌ Faster-Whisper não instalado")
    sys.exit(1)

try:
    import bark
    print("   ✅ Bark TTS instalado")
except:
    print("   ❌ Bark TTS não instalado")
    sys.exit(1)

try:
    import chromadb
    print("   ✅ ChromaDB instalado")
except:
    print("   ❌ ChromaDB não instalado")
    sys.exit(1)

# 2. Testar Ollama
print("\n2️⃣ Testando Ollama...")
import subprocess
try:
    result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print("   ✅ Ollama instalado e funcionando")
        if 'llama3' in result.stdout:
            print("   ✅ Modelo llama3 disponível")
        else:
            print("   ⚠️  Modelo llama3 não encontrado")
            print("   💡 Execute: ollama pull llama3:8b")
    else:
        print("   ❌ Ollama não responde")
except FileNotFoundError:
    print("   ❌ Ollama não instalado")
    print("   💡 Instale em: https://ollama.ai/download")
except subprocess.TimeoutExpired:
    print("   ❌ Ollama timeout")

# 3. Verificar estrutura de pastas
print("\n3️⃣ Verificando estrutura...")
required_dirs = ['api', 'rag', 'prompts', 'static', 'vectorstore']
for dir_name in required_dirs:
    if os.path.exists(dir_name):
        print(f"   ✅ {dir_name}/ encontrado")
    else:
        print(f"   ❌ {dir_name}/ não encontrado")

# 4. Verificar arquivos importantes
print("\n4️⃣ Verificando arquivos...")
required_files = [
    'api/main.py',
    'api/local_stt.py',
    'api/local_tts_bark.py',
    'requirements.txt'
]
for file_path in required_files:
    if os.path.exists(file_path):
        print(f"   ✅ {file_path}")
    else:
        print(f"   ❌ {file_path} não encontrado")

# 5. Status final
print("\n" + "="*60)
print("📊 RESUMO:")
print("   • Dependências Python: ✅")
print("   • STT (Whisper): ✅")
print("   • TTS (Bark): ✅")
print("   • Ollama: Verificar acima")
print("\n💡 PRÓXIMOS PASSOS:")
print("   1. Se Ollama OK: python -m uvicorn api.main:app --host 127.0.0.1 --port 8001")
print("   2. Testar: curl http://localhost:8001/health")
print("   3. Abrir: http://localhost:8001/static/voice-chat.html")
print("\n" + "="*60)
