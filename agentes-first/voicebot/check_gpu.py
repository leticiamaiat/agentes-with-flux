"""
Script para verificar GPU e otimizar performance do Voicebot
"""
import torch
import sys

print("="*60)
print("🔍 DIAGNÓSTICO DE PERFORMANCE - VOICEBOT")
print("="*60)

# 1. Verificar CUDA/GPU
print("\n1️⃣ GPU/CUDA:")
print(f"   PyTorch versão: {torch.__version__}")
print(f"   CUDA disponível: {'✅ SIM' if torch.cuda.is_available() else '❌ NÃO'}")

if torch.cuda.is_available():
    print(f"   GPU detectada: {torch.cuda.get_device_name(0)}")
    print(f"   CUDA versão: {torch.version.cuda}")
    print(f"   Memória GPU: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    print(f"   Compute Capability: {torch.cuda.get_device_capability(0)}")
else:
    print("   ⚠️  Rodando em CPU - Será MUITO LENTO para chat em tempo real")
    print("   💡 Considere:")
    print("      - Instalar CUDA Toolkit")
    print("      - Reinstalar PyTorch com suporte CUDA")
    print("      - Usar GPU cloud (RunPod, Vast.ai)")

# 2. Testar Whisper (STT)
print("\n2️⃣ Whisper (STT):")
try:
    from faster_whisper import WhisperModel
    print("   ✅ Faster-Whisper instalado")
    
    # Testar carga do modelo
    print("   📊 Testando modelo 'tiny' (mais rápido)...")
    model = WhisperModel("tiny", device="cuda" if torch.cuda.is_available() else "cpu")
    print("   ✅ Modelo carregado!")
    
except Exception as e:
    print(f"   ❌ Erro: {e}")

# 3. Testar Bark (TTS)
print("\n3️⃣ Bark TTS:")
try:
    import bark
    print("   ✅ Bark instalado")
    
    if torch.cuda.is_available():
        print("   🚀 Bark usará GPU (muito mais rápido)")
    else:
        print("   ⚠️  Bark usará CPU (10-30s por resposta)")
        
except Exception as e:
    print(f"   ❌ Erro: {e}")

# 4. Benchmark esperado
print("\n4️⃣ Performance Esperada:")
print("\n   COM GPU (NVIDIA):")
print("      • Whisper tiny: ~0.5-1s")
print("      • Ollama (LLM): ~2-4s")
print("      • Bark TTS: ~3-5s")
print("      • TOTAL: ~6-10s ✅ Viável para chat")

print("\n   SEM GPU (CPU):")
print("      • Whisper tiny: ~2-4s")
print("      • Ollama (LLM): ~5-10s (depende CPU)")
print("      • Bark TTS: ~15-30s ⚠️")
print("      • TOTAL: ~22-44s ❌ Muito lento para chat")

# 5. Recomendações
print("\n5️⃣ RECOMENDAÇÕES:")

if not torch.cuda.is_available():
    print("\n   ⚠️  SEM GPU DETECTADA - Para chat em tempo real:")
    print("\n   OPÇÃO 1: Instalar CUDA (se tem GPU NVIDIA)")
    print("      1. Verificar GPU: nvidia-smi")
    print("      2. Instalar CUDA Toolkit 11.8+")
    print("      3. Reinstalar PyTorch:")
    print("         pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
    
    print("\n   OPÇÃO 2: Usar TTS mais rápido (sacrifica qualidade)")
    print("      - pyttsx3: instantâneo mas robótico")
    print("      - Piper: 1-2s, qualidade OK")
    
    print("\n   OPÇÃO 3: Deploy em servidor com GPU")
    print("      - VM na AWS/Azure com GPU")
    print("      - RunPod (~$0.30/hora)")
    print("      - Vast.ai (~$0.15/hora)")
else:
    print("\n   ✅ GPU DETECTADA - Configuração OK para chat tempo real!")
    print("   📌 Otimizações adicionais:")
    print("      • Use Whisper 'tiny' ou 'base' (não 'large')")
    print("      • Configure Bark com SUNO_USE_GPU=True")
    print("      • Pré-carregue modelos no startup")

# 6. Instalar CUDA (se necessário)
print("\n6️⃣ Como instalar CUDA:")
print("   1. nvidia-smi  # Verificar se tem GPU NVIDIA")
print("   2. Baixar CUDA: https://developer.nvidia.com/cuda-downloads")
print("   3. Reinstalar PyTorch com CUDA:")
print("      pip uninstall torch torchvision torchaudio")
print("      pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")

print("\n" + "="*60)
