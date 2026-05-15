"""
Módulo de Text-to-Speech Local usando Coqui TTS

Não requer APIs externas, roda 100% localmente com múltiplas vozes
e suporte a clonagem de voz.
"""

from pathlib import Path
import logging
from typing import Optional
import tempfile

try:
    from TTS.api import TTS
except ImportError:
    TTS = None

logger = logging.getLogger(__name__)

# Configurações padrão
DEFAULT_MODEL = "tts_models/multilingual/multi-dataset/xtts_v2"  # Suporta PT-BR
FALLBACK_MODEL = "tts_models/pt/cv/vits"  # Modelo em português mais leve
DEVICE = "cpu"  # ou "cuda" se tiver GPU


class LocalTTS:
    """
    Classe para síntese de voz usando Coqui TTS local.
    """
    
    def __init__(
        self, 
        model_name: str = DEFAULT_MODEL,
        device: str = DEVICE
    ):
        """
        Inicializa o modelo TTS local.
        
        Args:
            model_name: Nome do modelo TTS
            device: Dispositivo (cpu ou cuda)
        """
        if TTS is None:
            raise ImportError(
                "TTS (Coqui) não está instalado. "
                "Execute: pip install TTS"
            )
        
        self.model_name = model_name
        self.device = device
        self.tts = None
        
        logger.info(f"Inicializando Coqui TTS: {model_name} on {device}")
    
    def _load_model(self):
        """Carrega o modelo sob demanda (lazy loading)."""
        if self.tts is None:
            try:
                logger.info(f"Carregando modelo TTS '{self.model_name}'...")
                self.tts = TTS(model_name=self.model_name).to(self.device)
                logger.info("Modelo TTS carregado com sucesso")
            except Exception as e:
                logger.warning(f"Erro ao carregar {self.model_name}, tentando fallback: {e}")
                logger.info(f"Carregando modelo fallback: {FALLBACK_MODEL}")
                self.model_name = FALLBACK_MODEL
                self.tts = TTS(model_name=self.model_name).to(self.device)
                logger.info("Modelo fallback carregado com sucesso")
    
    def synthesize(
        self, 
        text: str,
        output_path: Optional[str] = None,
        speaker: Optional[str] = None,
        language: str = "pt"
    ) -> bytes:
        """
        Sintetiza voz a partir de texto.
        
        Args:
            text: Texto para converter em áudio
            output_path: Caminho do arquivo de saída (opcional)
            speaker: Nome do speaker (para modelos multi-speaker)
            language: Código do idioma
            
        Returns:
            bytes: Áudio em formato WAV
        """
        self._load_model()
        
        logger.info(f"Sintetizando texto ({len(text)} caracteres)...")
        
        try:
            # Se não especificou output_path, criar arquivo temporário
            if output_path is None:
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
                output_path = temp_file.name
                temp_file.close()
            
            # Sintetizar baseado no tipo de modelo
            if "xtts" in self.model_name.lower():
                # XTTS v2 - suporta múltiplos idiomas e clonagem
                self.tts.tts_to_file(
                    text=text,
                    file_path=output_path,
                    language=language,
                    speaker=speaker if speaker else "Claribel Dervla"  # Speaker padrão
                )
            else:
                # Modelos mais simples
                self.tts.tts_to_file(
                    text=text,
                    file_path=output_path
                )
            
            # Ler arquivo gerado
            with open(output_path, 'rb') as f:
                audio_bytes = f.read()
            
            logger.info(f"Áudio sintetizado: {len(audio_bytes)} bytes")
            
            return audio_bytes
            
        except Exception as e:
            logger.error(f"Erro ao sintetizar voz: {e}")
            raise
    
    def list_speakers(self) -> list:
        """
        Lista speakers disponíveis no modelo.
        
        Returns:
            list: Lista de nomes de speakers
        """
        self._load_model()
        
        if hasattr(self.tts, 'speakers') and self.tts.speakers:
            return self.tts.speakers
        else:
            return []
    
    def clone_voice(
        self,
        text: str,
        reference_audio: str,
        output_path: Optional[str] = None,
        language: str = "pt"
    ) -> bytes:
        """
        Sintetiza voz clonando uma voz de referência.
        Requer modelo XTTS.
        
        Args:
            text: Texto para sintetizar
            reference_audio: Caminho do áudio de referência (voz a clonar)
            output_path: Caminho de saída
            language: Idioma
            
        Returns:
            bytes: Áudio sintetizado
        """
        self._load_model()
        
        if "xtts" not in self.model_name.lower():
            raise ValueError("Clonagem de voz requer modelo XTTS")
        
        logger.info(f"Clonando voz de: {reference_audio}")
        
        try:
            if output_path is None:
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
                output_path = temp_file.name
                temp_file.close()
            
            self.tts.tts_to_file(
                text=text,
                file_path=output_path,
                speaker_wav=reference_audio,
                language=language
            )
            
            with open(output_path, 'rb') as f:
                audio_bytes = f.read()
            
            logger.info(f"Voz clonada: {len(audio_bytes)} bytes")
            
            return audio_bytes
            
        except Exception as e:
            logger.error(f"Erro ao clonar voz: {e}")
            raise


# Instância global (singleton)
_tts_instance: Optional[LocalTTS] = None


def get_tts_instance(
    model_name: str = DEFAULT_MODEL,
    device: str = DEVICE
) -> LocalTTS:
    """
    Retorna instância singleton do TTS.
    
    Args:
        model_name: Nome do modelo
        device: Dispositivo
        
    Returns:
        LocalTTS: Instância do sintetizador
    """
    global _tts_instance
    
    if _tts_instance is None:
        _tts_instance = LocalTTS(
            model_name=model_name,
            device=device
        )
    
    return _tts_instance


def text_to_speech(
    text: str,
    output_path: Optional[str] = None,
    speaker: Optional[str] = None,
    model_name: str = DEFAULT_MODEL
) -> bytes:
    """
    Função helper para sintetizar voz.
    
    Args:
        text: Texto para sintetizar
        output_path: Caminho de saída (opcional)
        speaker: Nome do speaker
        model_name: Nome do modelo
        
    Returns:
        bytes: Áudio em WAV
    """
    tts = get_tts_instance(model_name=model_name)
    return tts.synthesize(text, output_path=output_path, speaker=speaker)


if __name__ == "__main__":
    # Teste básico
    import sys
    
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
        output_file = "test_output.wav"
        
        print(f"\nSintetizando: {text}\n")
        
        audio = text_to_speech(text, output_path=output_file)
        
        print(f"\n{'='*60}")
        print(f"Áudio salvo em: {output_file}")
        print(f"Tamanho: {len(audio):,} bytes")
        print(f"{'='*60}\n")
        print("Para ouvir: start test_output.wav")
    else:
        print("Uso: python local_tts.py <texto>")
