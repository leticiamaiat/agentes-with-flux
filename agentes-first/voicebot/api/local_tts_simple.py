"""
Módulo alternativo de Text-to-Speech usando pyttsx3 (100% offline, compatível com Python 3.13)

Este módulo é uma alternativa mais simples ao Coqui TTS quando há problemas de
compatibilidade. O pyttsx3 usa engines nativas do sistema operacional:
- Windows: SAPI5
- macOS: NSSpeechSynthesizer
- Linux: espeak

Vantagens:
- Sem dependências pesadas
- Funciona com qualquer versão do Python
- 100% offline
- Instantâneo (sem download de modelos)

Desvantagens:
- Voz menos natural que Coqui TTS
- Menos opções de customização
"""

import pyttsx3
import tempfile
import os
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Singleton para reusar engine
_tts_engine = None

def get_tts_engine():
    """
    Retorna engine TTS singleton
    """
    global _tts_engine
    if _tts_engine is None:
        logger.info("Inicializando pyttsx3 TTS engine...")
        _tts_engine = pyttsx3.init()
        
        # Configurar propriedades padrão
        # Rate: velocidade da fala (words per minute)
        _tts_engine.setProperty('rate', 150)  # Padrão: 200, mais lento: 150
        
        # Volume: 0.0 a 1.0
        _tts_engine.setProperty('volume', 0.9)
        
        # Tentar usar voz em português se disponível
        voices = _tts_engine.getProperty('voices')
        for voice in voices:
            # Procurar voz em português
            if 'portuguese' in voice.name.lower() or 'brazil' in voice.name.lower():
                _tts_engine.setProperty('voice', voice.id)
                logger.info(f"Usando voz em português: {voice.name}")
                break
        else:
            # Se não encontrou português, usar primeira voz disponível
            if voices:
                _tts_engine.setProperty('voice', voices[0].id)
                logger.info(f"Voz em português não encontrada, usando: {voices[0].name}")
        
        logger.info("pyttsx3 TTS engine inicializado com sucesso!")
    
    return _tts_engine


def text_to_speech(text: str, output_file: Optional[str] = None) -> str:
    """
    Converte texto em áudio usando pyttsx3
    
    Args:
        text: Texto para converter em áudio
        output_file: Caminho para salvar o arquivo (opcional)
    
    Returns:
        Caminho do arquivo de áudio gerado
    
    Raises:
        Exception: Se houver erro na síntese
    """
    try:
        logger.info("Iniciando síntese de voz com pyttsx3...")
        
        # Obter engine
        engine = get_tts_engine()
        
        # Se não foi fornecido um arquivo de saída, criar temporário
        if output_file is None:
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            output_file = temp_file.name
            temp_file.close()
        
        # Garantir que o diretório existe
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Sintetizar e salvar
        engine.save_to_file(text, output_file)
        engine.runAndWait()
        
        # Verificar se arquivo foi criado
        if not os.path.exists(output_file):
            raise Exception(f"Arquivo de áudio não foi criado: {output_file}")
        
        file_size = os.path.getsize(output_file)
        logger.info(f"Síntese concluída! Arquivo: {output_file} ({file_size} bytes)")
        
        return output_file
        
    except Exception as e:
        logger.error(f"Erro na síntese de voz: {str(e)}")
        raise


def list_available_voices():
    """
    Lista todas as vozes disponíveis no sistema
    
    Returns:
        Lista de dicionários com informações sobre as vozes
    """
    try:
        engine = get_tts_engine()
        voices = engine.getProperty('voices')
        
        voice_list = []
        for voice in voices:
            voice_info = {
                'id': voice.id,
                'name': voice.name,
                'languages': getattr(voice, 'languages', []),
                'gender': getattr(voice, 'gender', 'unknown'),
                'age': getattr(voice, 'age', 'unknown')
            }
            voice_list.append(voice_info)
        
        return voice_list
        
    except Exception as e:
        logger.error(f"Erro ao listar vozes: {str(e)}")
        return []


def set_voice_properties(rate: int = 150, volume: float = 0.9, voice_id: Optional[str] = None):
    """
    Configura propriedades da voz
    
    Args:
        rate: Velocidade da fala (words per minute), padrão 150
        volume: Volume (0.0 a 1.0), padrão 0.9
        voice_id: ID da voz específica (opcional)
    """
    try:
        engine = get_tts_engine()
        
        if rate:
            engine.setProperty('rate', rate)
            logger.info(f"Taxa de fala definida para: {rate} wpm")
        
        if volume is not None:
            engine.setProperty('volume', volume)
            logger.info(f"Volume definido para: {volume}")
        
        if voice_id:
            engine.setProperty('voice', voice_id)
            logger.info(f"Voz definida para ID: {voice_id}")
            
    except Exception as e:
        logger.error(f"Erro ao configurar propriedades: {str(e)}")


def test_tts():
    """
    Testa a síntese de voz com uma frase simples
    """
    print("🔊 Testando síntese de voz...")
    print("\nVozes disponíveis:")
    voices = list_available_voices()
    for i, voice in enumerate(voices[:5]):  # Mostrar primeiras 5
        print(f"{i+1}. {voice['name']} - {voice['languages']}")
    
    print("\nSintetizando texto de teste...")
    test_text = "Olá! Este é um teste do sistema de síntese de voz local usando pyttsx3."
    
    output_file = "teste_tts.wav"
    result = text_to_speech(test_text, output_file)
    print(f"✅ Áudio gerado: {result}")
    print(f"📊 Tamanho: {os.path.getsize(result)} bytes")


if __name__ == "__main__":
    # Configurar logging para testes
    logging.basicConfig(level=logging.INFO)
    
    # Executar teste
    test_tts()
