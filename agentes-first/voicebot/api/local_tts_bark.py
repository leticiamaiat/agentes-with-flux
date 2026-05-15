"""
Módulo de Text-to-Speech usando Bark (Suno AI) - Modelo moderno com voice cloning

Bark é um modelo TTS transformer-based desenvolvido pela Suno AI em 2023/2024.
Suporta:
- Múltiplos idiomas (incluindo português)
- Voice cloning através de voice presets
- Emoções e entonações naturais
- Efeitos sonoros ([laughs], [sighs], etc.)
- 100% local e open-source

Características:
- Qualidade superior ao Coqui TTS
- Menor uso de memória que XTTS
- Mais rápido para inferência
- Compatível com Python 3.8-3.13
"""

import os
import tempfile
import logging
import numpy as np
from pathlib import Path
from typing import Optional, Union
import warnings
import torch

# Configurar torch para permitir carregamento de modelos Bark (PyTorch 2.6+)
# Bark usa numpy.core.multiarray.scalar que não é permitido por padrão
try:
    # Tentar registrar o global numpy
    if hasattr(torch.serialization, 'add_safe_globals'):
        from numpy.core import multiarray
        torch.serialization.add_safe_globals([multiarray.scalar])
except Exception:
    pass

# Fallback: Monkey-patch torch.load para usar weights_only=False no Bark
_original_torch_load = torch.load
def _patched_torch_load(f, *args, **kwargs):
    # Forçar weights_only=False para compatibilidade com Bark
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_load(f, *args, **kwargs)

torch.load = _patched_torch_load

# Suprimir warnings
warnings.filterwarnings("ignore")

logger = logging.getLogger(__name__)

# Lazy loading dos modelos
_bark_model = None
_bark_available = None

def check_bark_available():
    """Verifica se Bark está disponível"""
    global _bark_available
    if _bark_available is None:
        try:
            import bark
            from scipy.io.wavfile import write as write_wav
            _bark_available = True
            logger.info("✅ Bark TTS está disponível")
        except ImportError as e:
            _bark_available = False
            logger.error(f"⚠️ Erro ao importar Bark: {e}")
            logger.warning("⚠️ Bark não está instalado. Use: pip install git+https://github.com/suno-ai/bark.git scipy")
    return _bark_available


def load_bark_model():
    """
    Carrega modelo Bark (lazy loading) com suporte a GPU
    """
    global _bark_model
    
    if not check_bark_available():
        raise ImportError("Bark não está instalado. Instale com: pip install git+https://github.com/suno-ai/bark.git scipy")
    
    if _bark_model is None:
        logger.info("🔄 Carregando modelo Bark TTS...")
        from bark import SAMPLE_RATE, generate_audio, preload_models
        
        # FORÇAR CPU devido a incompatibilidade RTX 5070 (sm_120)
        device = "cpu"
        logger.warning("⚠️ Usando CPU (RTX 5070 sm_120 não suportada no PyTorch atual)")
        os.environ["SUNO_USE_SMALL_MODELS"] = "True"
        os.environ["SUNO_USE_GPU"] = "False"
        
        # Pré-carregar modelos (baixa automaticamente na primeira vez)
        logger.info(f"📥 Carregando modelos Bark no {device.upper()}...")
        preload_models(
            text_use_gpu=False,
            coarse_use_gpu=False, 
            fine_use_gpu=False
        )
        
        _bark_model = {
            'generate': generate_audio,
            'sample_rate': SAMPLE_RATE,
            'device': device
        }
        
        logger.info(f"✅ Modelo Bark carregado com sucesso no {device.upper()}!")
    
    return _bark_model


def text_to_speech(
    text: str,
    output_file: Optional[str] = None,
    voice_preset: str = "v2/pt_speaker_6",  # Voz em português
    add_music: bool = False
) -> str:
    """
    Converte texto em áudio usando Bark
    
    Args:
        text: Texto para converter (pode incluir [laughs], [sighs], etc.)
        output_file: Caminho do arquivo de saída (opcional)
        voice_preset: Preset de voz. Opções:
            - v2/pt_speaker_0 até v2/pt_speaker_9 (português)
            - v2/en_speaker_0 até v2/en_speaker_9 (inglês)
        add_music: Se True, adiciona música de fundo (experimental)
    
    Returns:
        Caminho do arquivo de áudio gerado
    
    Exemplo:
        text_to_speech("Olá! [laughs] Como você está hoje?", voice_preset="v2/pt_speaker_3")
    """
    try:
        logger.info(f"🎤 Sintetizando com Bark (voz: {voice_preset})...")
        
        # Carregar modelo
        model = load_bark_model()
        
        # Preparar texto com marcadores de voz
        full_text = f"[{voice_preset}] {text}"
        if add_music:
            full_text = f"♪ {full_text} ♪"
        
        # Gerar áudio
        logger.info("🔊 Gerando áudio...")
        audio_array = model['generate'](full_text, history_prompt=voice_preset)
        
        # Preparar arquivo de saída
        if output_file is None:
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            output_file = temp_file.name
            temp_file.close()
        
        # Garantir diretório existe
        os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else ".", exist_ok=True)
        
        # Salvar como WAV
        from scipy.io.wavfile import write as write_wav
        write_wav(output_file, model['sample_rate'], audio_array)
        
        file_size = os.path.getsize(output_file)
        logger.info(f"✅ Áudio gerado: {output_file} ({file_size:,} bytes)")
        
        return output_file
        
    except Exception as e:
        logger.error(f"❌ Erro na síntese Bark: {str(e)}")
        raise


def clone_voice(
    reference_audio: str,
    text: str,
    output_file: Optional[str] = None
) -> str:
    """
    Clona uma voz a partir de áudio de referência e sintetiza novo texto
    
    NOTA: Bark usa "history prompts" ao invés de voice cloning tradicional.
    Para clonar voz, use os presets disponíveis ou crie novos manualmente.
    
    Args:
        reference_audio: Caminho do áudio de referência (não usado diretamente)
        text: Texto para sintetizar
        output_file: Arquivo de saída
    
    Returns:
        Caminho do arquivo gerado
    """
    logger.warning("⚠️ Bark usa voice presets ao invés de clonagem direta")
    logger.info("💡 Use voice_preset='v2/pt_speaker_X' para diferentes vozes")
    
    # Por padrão, usar uma voz genérica
    return text_to_speech(text, output_file, voice_preset="v2/pt_speaker_5")


def list_voice_presets() -> list:
    """
    Lista voice presets disponíveis
    
    Returns:
        Lista de voice presets por idioma
    """
    presets = {
        "português": [f"v2/pt_speaker_{i}" for i in range(10)],
        "inglês": [f"v2/en_speaker_{i}" for i in range(10)],
        "espanhol": [f"v2/es_speaker_{i}" for i in range(10)],
        "francês": [f"v2/fr_speaker_{i}" for i in range(10)],
        "alemão": [f"v2/de_speaker_{i}" for i in range(10)],
        "italiano": [f"v2/it_speaker_{i}" for i in range(10)],
        "polonês": [f"v2/pl_speaker_{i}" for i in range(10)],
        "turco": [f"v2/tr_speaker_{i}" for i in range(10)],
        "russo": [f"v2/ru_speaker_{i}" for i in range(10)],
        "holandês": [f"v2/nl_speaker_{i}" for i in range(10)],
        "tcheco": [f"v2/cs_speaker_{i}" for i in range(10)],
        "árabe": [f"v2/ar_speaker_{i}" for i in range(10)],
        "chinês": [f"v2/zh_speaker_{i}" for i in range(10)],
        "japonês": [f"v2/ja_speaker_{i}" for i in range(10)],
        "coreano": [f"v2/ko_speaker_{i}" for i in range(10)],
        "hindi": [f"v2/hi_speaker_{i}" for i in range(10)]
    }
    return presets


def test_bark():
    """
    Testa síntese com Bark
    """
    print("🎤 Testando Bark TTS...")
    
    if not check_bark_available():
        print("❌ Bark não está instalado!")
        print("📦 Instale com: pip install git+https://github.com/suno-ai/bark.git scipy")
        return
    
    print("\n📋 Voice presets disponíveis:")
    presets = list_voice_presets()
    for lang, voices in list(presets.items())[:3]:  # Mostrar primeiros 3 idiomas
        print(f"\n{lang.upper()}:")
        for voice in voices[:3]:  # Mostrar primeiras 3 vozes
            print(f"  - {voice}")
    
    print("\n🔊 Gerando áudio de teste...")
    test_text = "Olá! Este é um teste do sistema Bark TTS. A qualidade é excelente!"
    
    output_file = "teste_bark.wav"
    result = text_to_speech(test_text, output_file, voice_preset="v2/pt_speaker_3")
    
    print(f"✅ Áudio gerado: {result}")
    print(f"📊 Tamanho: {os.path.getsize(result):,} bytes")


# Configuração via variável de ambiente
DEFAULT_VOICE = os.getenv("BARK_VOICE_PRESET", "v2/pt_speaker_6")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_bark()
