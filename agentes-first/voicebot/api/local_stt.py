"""
Módulo de Speech-to-Text Local usando Faster-Whisper

Não requer APIs externas, roda 100% localmente usando modelos Whisper otimizados.
"""

from pathlib import Path
import logging
from typing import Optional

try:
    from faster_whisper import WhisperModel
except ImportError:
    WhisperModel = None

logger = logging.getLogger(__name__)

# Configurações padrão
DEFAULT_MODEL = "base"  # tiny, base, small, medium, large-v3
DEFAULT_LANGUAGE = "pt"  # português
DEVICE = "cpu"  # ou "cuda" se tiver GPU
COMPUTE_TYPE = "int8"  # int8, float16, float32


class LocalSTT:
    """
    Classe para transcrição de áudio usando Faster-Whisper local.
    """
    
    def __init__(
        self, 
        model_name: str = DEFAULT_MODEL,
        device: str = DEVICE,
        compute_type: str = COMPUTE_TYPE
    ):
        """
        Inicializa o modelo Whisper local.
        
        Args:
            model_name: Tamanho do modelo (tiny, base, small, medium, large-v3)
            device: Dispositivo (cpu ou cuda)
            compute_type: Tipo de computação (int8, float16, float32)
        """
        if WhisperModel is None:
            raise ImportError(
                "faster-whisper não está instalado. "
                "Execute: pip install faster-whisper"
            )
        
        self.model_name = model_name
        self.device = device
        self.compute_type = compute_type
        self.model = None
        
        logger.info(f"Inicializando Faster-Whisper: {model_name} on {device}")
    
    def _load_model(self):
        """Carrega o modelo sob demanda (lazy loading)."""
        if self.model is None:
            logger.info(f"Carregando modelo Whisper '{self.model_name}'...")
            self.model = WhisperModel(
                self.model_name,
                device=self.device,
                compute_type=self.compute_type
            )
            logger.info("Modelo carregado com sucesso")
    
    def transcribe(
        self, 
        audio_path: str, 
        language: str = DEFAULT_LANGUAGE,
        beam_size: int = 5
    ) -> str:
        """
        Transcreve um arquivo de áudio.
        
        Args:
            audio_path: Caminho do arquivo de áudio
            language: Código do idioma (pt, en, es, etc.)
            beam_size: Tamanho do beam search (maior = mais preciso mas mais lento)
            
        Returns:
            str: Texto transcrito
        """
        self._load_model()
        
        logger.info(f"Transcrevendo áudio: {Path(audio_path).name}")
        
        try:
            segments, info = self.model.transcribe(
                audio_path,
                language=language,
                beam_size=beam_size,
                vad_filter=True,  # Voice Activity Detection
                vad_parameters=dict(min_silence_duration_ms=500)
            )
            
            # Combinar todos os segmentos
            transcription = " ".join([segment.text for segment in segments])
            
            logger.info(f"Transcrição concluída: {transcription[:100]}...")
            logger.info(f"Idioma detectado: {info.language} (prob: {info.language_probability:.2f})")
            
            return transcription.strip()
            
        except Exception as e:
            logger.error(f"Erro ao transcrever áudio: {e}")
            raise


# Instância global (singleton)
_stt_instance: Optional[LocalSTT] = None


def get_stt_instance(
    model_name: str = DEFAULT_MODEL,
    device: str = DEVICE,
    compute_type: str = COMPUTE_TYPE
) -> LocalSTT:
    """
    Retorna instância singleton do STT.
    
    Args:
        model_name: Tamanho do modelo
        device: Dispositivo (cpu ou cuda)
        compute_type: Tipo de computação
        
    Returns:
        LocalSTT: Instância do transcriptor
    """
    global _stt_instance
    
    if _stt_instance is None:
        _stt_instance = LocalSTT(
            model_name=model_name,
            device=device,
            compute_type=compute_type
        )
    
    return _stt_instance


def transcribe_audio(
    audio_path: str,
    language: str = DEFAULT_LANGUAGE,
    model_name: str = DEFAULT_MODEL
) -> str:
    """
    Função helper para transcrever áudio.
    
    Args:
        audio_path: Caminho do arquivo de áudio
        language: Código do idioma
        model_name: Tamanho do modelo
        
    Returns:
        str: Texto transcrito
    """
    stt = get_stt_instance(model_name=model_name)
    return stt.transcribe(audio_path, language=language)


if __name__ == "__main__":
    # Teste básico
    import sys
    
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
        print(f"\nTranscrevendo: {audio_file}\n")
        
        result = transcribe_audio(audio_file)
        
        print(f"\n{'='*60}")
        print(f"TRANSCRIÇÃO:")
        print(f"{'='*60}")
        print(result)
        print(f"{'='*60}\n")
    else:
        print("Uso: python local_stt.py <arquivo_audio>")
