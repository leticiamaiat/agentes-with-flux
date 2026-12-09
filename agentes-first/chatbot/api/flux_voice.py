"""
Voz do agente Flux: Speech-to-Text (faster-whisper) e Text-to-Speech (Coqui XTTS v2), 100% local.

Adaptado de api/local_stt.py e api/local_tts.py da API da Claro (voice-clara), com as mesmas
correções de compatibilidade e de qualidade (frases curtas, nova tentativa quando o XTTS corta).
Diferenças, porque o Flux divide a GPU com a Claro e o Pharlab:

* Whisper roda na CPU por padrão (FLUX_WHISPER_DEVICE): não ocupa VRAM.
* O idioma é detectado no áudio, restrito a pt/en/es/it (o evento é multilíngue).
* O XTTS só carrega no primeiro pedido de áudio e é descarregado da GPU após
  FLUX_TTS_IDLE_MINUTES sem uso, devolvendo a VRAM para os modelos do Ollama.
* Bibliotecas pesadas (torch, TTS, faster-whisper) só são importadas quando usadas:
  a API sobe mesmo se a voz não estiver instalada.

Variáveis de ambiente:
  FLUX_WHISPER_MODEL   (small)       tiny, base, small, medium, large-v3
  FLUX_WHISPER_DEVICE  (cpu)         cpu ou cuda
  FLUX_TTS_DEVICE      (cuda se houver, senão cpu)
  FLUX_TTS_IDLE_MINUTES (10)         0 = nunca descarrega
  FLUX_TTS_SPEAKER     (Ana Florence) speaker embutido do XTTS (usado fora do português)
  FLUX_TTS_SPEAKER_WAV (data/voice_samples/voz_ptbr_referencia.wav) voz clonada para português
"""

import gc
import logging
import os
import re
import tempfile
import threading
import time
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[1]

ALLOWED_LANGUAGES = ("pt", "en", "es", "it")
DEFAULT_LANGUAGE = "pt"

WHISPER_MODEL = os.getenv("FLUX_WHISPER_MODEL", "small")
WHISPER_DEVICE = os.getenv("FLUX_WHISPER_DEVICE", "cpu")
# Nomes próprios do evento: puxa o reconhecimento para eles (ex.: "ATD" e não "ATT").
STT_INITIAL_PROMPT = os.getenv(
    "FLUX_STT_INITIAL_PROMPT",
    "ATD26, ATD 2026, EXPO, Learning Stage, keynote, Mainstage, Los Angeles Convention Center.",
)

TTS_MODEL = "tts_models/multilingual/multi-dataset/xtts_v2"
TTS_SPEAKER = os.getenv("FLUX_TTS_SPEAKER", "Ana Florence")
TTS_SPEAKER_WAV = os.getenv(
    "FLUX_TTS_SPEAKER_WAV", str(BASE_DIR / "data" / "voice_samples" / "voz_ptbr_referencia.wav")
)
TTS_IDLE_MINUTES = float(os.getenv("FLUX_TTS_IDLE_MINUTES", "10"))

MAX_SEGMENT_CHARS = 180  # abaixo do menor limite do XTTS entre pt/en/es/it (pt: 203)
MAX_CHARS_PER_SECOND = 17  # acima disso o XTTS provavelmente cortou a frase
MAX_SEGMENT_RETRIES = 2

# Whisper e XTTS não são thread-safe: serializa cada um.
_STT_LOCK = threading.Lock()
_TTS_LOCK = threading.Lock()

_whisper = None
_tts = None
_tts_device = None
_tts_last_use = 0.0
_unload_timer: Optional[threading.Timer] = None


# =========================
# STT (faster-whisper)
# =========================

def _load_whisper():
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel

        compute_type = "float16" if WHISPER_DEVICE == "cuda" else "int8"
        logger.info(f"[voz] Carregando Whisper '{WHISPER_MODEL}' ({WHISPER_DEVICE}, {compute_type})...")
        start = time.time()
        _whisper = WhisperModel(WHISPER_MODEL, device=WHISPER_DEVICE, compute_type=compute_type)
        logger.info(f"[voz] Whisper carregado em {time.time() - start:.1f}s")
    return _whisper


def warmup_stt():
    try:
        with _STT_LOCK:
            _load_whisper()
    except Exception as e:  # voz não instalada: a API continua atendendo texto
        logger.warning(f"[voz] Whisper indisponível: {e}")


def transcribe(audio_path: str) -> Tuple[str, str]:
    """Transcreve o áudio. Retorna (texto, idioma em pt/en/es/it)."""
    from faster_whisper import decode_audio

    with _STT_LOCK:
        model = _load_whisper()
        audio = decode_audio(audio_path, sampling_rate=16000)
        if len(audio) < 16000 * 0.3:  # menos de 0,3 s
            return "", DEFAULT_LANGUAGE

        # Detecta o idioma entre os do evento (o Whisper sozinho às vezes escolhe
        # galego/catalão para português curto).
        try:
            _, _, all_probs = model.detect_language(audio)
            allowed = [(lang, p) for lang, p in all_probs if lang in ALLOWED_LANGUAGES]
            language = max(allowed, key=lambda lp: lp[1])[0] if allowed else DEFAULT_LANGUAGE
        except Exception as e:
            logger.warning(f"[voz] Falha ao detectar idioma, usando {DEFAULT_LANGUAGE}: {e}")
            language = DEFAULT_LANGUAGE

        segments, _ = model.transcribe(
            audio,
            language=language,
            beam_size=5,
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=500),
            initial_prompt=STT_INITIAL_PROMPT or None,
            # Em áudios longos o texto de uma janela realimentava a seguinte e o Whisper entrava em loop.
            condition_on_previous_text=False,
        )
        text = " ".join(s.text for s in segments).strip()
    return text, language


# =========================
# TTS (Coqui XTTS v2)
# =========================

def _patch_libraries():
    """Mesmos ajustes da API da Claro (ver voice-clara/.../api/local_tts.py e main.py)."""
    os.environ.setdefault("COQUI_TOS_AGREED", "1")
    import torch

    # torch >= 2.6 carrega com weights_only=True; o checkpoint do XTTS precisa de False.
    if not getattr(torch.load, "_flux_patched", False):
        original = torch.load

        def patched(f, *args, **kwargs):
            kwargs.setdefault("weights_only", False)
            return original(f, *args, **kwargs)

        patched._flux_patched = True
        torch.load = patched

    # coqui-tts 0.27.x ainda importa isin_mps_friendly, removido no transformers 5.x
    import transformers.pytorch_utils as pt_utils
    if not hasattr(pt_utils, "isin_mps_friendly"):
        pt_utils.isin_mps_friendly = lambda elements, test_elements: torch.isin(elements, test_elements)

    # torchaudio.load usa torchcodec, que no Windows exige DLLs do FFmpeg "full-shared".
    # O XTTS lê o WAV de referência da voz com ele: cai para soundfile se falhar.
    import torchaudio
    if not getattr(torchaudio.load, "_flux_patched", False):
        import soundfile
        original_load = torchaudio.load

        def load_with_fallback(filepath, *args, **kwargs):
            try:
                return original_load(filepath, *args, **kwargs)
            except Exception:
                data, sample_rate = soundfile.read(str(filepath), dtype="float32", always_2d=True)
                return torch.from_numpy(data.T), sample_rate

        load_with_fallback._flux_patched = True
        torchaudio.load = load_with_fallback


def _load_tts():
    global _tts, _tts_device
    if _tts is None:
        _patch_libraries()
        import torch
        from TTS.api import TTS

        _tts_device = os.getenv("FLUX_TTS_DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"[voz] Carregando XTTS v2 ({_tts_device})...")
        start = time.time()
        _tts = TTS(model_name=TTS_MODEL).to(_tts_device)
        logger.info(f"[voz] XTTS carregado em {time.time() - start:.1f}s")
    return _tts


def _unload_tts_if_idle():
    """Libera a VRAM do XTTS se ninguém pediu áudio desde o agendamento."""
    global _tts
    with _TTS_LOCK:
        if _tts is None or time.time() - _tts_last_use < TTS_IDLE_MINUTES * 60 - 1:
            return
        _tts = None
        gc.collect()
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass
        logger.info(f"[voz] XTTS descarregado após {TTS_IDLE_MINUTES:g} min sem uso (VRAM liberada)")


def _schedule_unload():
    global _unload_timer
    if TTS_IDLE_MINUTES <= 0:
        return
    if _unload_timer is not None:
        _unload_timer.cancel()
    _unload_timer = threading.Timer(TTS_IDLE_MINUTES * 60, _unload_tts_if_idle)
    _unload_timer.daemon = True
    _unload_timer.start()


def _strip_markdown(text: str) -> str:
    """Texto para ser LIDO: sem tabela, negrito, títulos, marcadores ou emojis."""
    text = re.sub(r"^\s*\|?\s*:?-{3,}.*$", "", text, flags=re.MULTILINE)  # separador de tabela
    text = re.sub(
        r"^\s*\|(.+)\|\s*$",
        lambda m: ", ".join(c.strip() for c in m.group(1).split("|") if c.strip()) + ".",
        text,
        flags=re.MULTILINE,
    )
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)
    text = re.sub(r"(?<!\w)\*(\S.*?\S|\S)\*(?!\w)", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[\-\*•]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]+", "", text)
    return text


def _prepare_segments(text: str) -> list:
    """Quebra em frases curtas e tira pontuação que o XTTS pronuncia ("dois pontos", "ponto final")."""
    text = _strip_markdown(text)
    text = text.replace(":", ",").replace(";", ",").replace("–", ", ").replace("—", ", ")
    segments = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", text.strip()):
        sentence = sentence.strip().rstrip(".").strip()
        if not sentence:
            continue
        if len(sentence) <= MAX_SEGMENT_CHARS:
            segments.append(sentence)
            continue
        part = ""
        for piece in sentence.split(","):
            piece = piece.strip()
            candidate = f"{part}, {piece}" if part else piece
            if len(candidate) > MAX_SEGMENT_CHARS and part:
                segments.append(part)
                part = piece
            else:
                part = candidate
        if part:
            segments.append(part[:MAX_SEGMENT_CHARS * 2])
    return segments


def _synthesize_segment(tts, segment: str, language: str, speaker_wav: Optional[str]):
    from pydub import AudioSegment

    best = None
    for attempt in range(1 + MAX_SEGMENT_RETRIES):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            path = tmp.name
        try:
            if speaker_wav:
                tts.tts_to_file(text=segment, file_path=path, language=language, speaker_wav=speaker_wav)
            else:
                tts.tts_to_file(text=segment, file_path=path, language=language, speaker=TTS_SPEAKER)
            audio = AudioSegment.from_wav(path)
        finally:
            os.unlink(path)
        if best is None or audio.duration_seconds > best.duration_seconds:
            best = audio
        rate = len(segment) / max(audio.duration_seconds, 0.01)
        if len(segment) < 20 or rate <= MAX_CHARS_PER_SECOND:
            break
        logger.warning(f"[voz] Frase possivelmente cortada pelo XTTS ({rate:.0f} car/s, tentativa {attempt + 1})")
    return best


def synthesize(text: str, language: str = DEFAULT_LANGUAGE) -> bytes:
    """Texto → WAV. Português usa a voz clonada (se o arquivo existir); os demais, o speaker embutido."""
    from io import BytesIO
    from pydub import AudioSegment

    global _tts_last_use
    language = language if language in ALLOWED_LANGUAGES else DEFAULT_LANGUAGE
    # A referência é uma voz em pt-BR: em outros idiomas ela carregaria sotaque.
    speaker_wav = TTS_SPEAKER_WAV if language == "pt" and os.path.isfile(TTS_SPEAKER_WAV) else None
    segments = _prepare_segments(text) or [text]

    with _TTS_LOCK:
        tts = _load_tts()
        combined = AudioSegment.empty()
        silence = AudioSegment.silent(duration=200)
        for i, segment in enumerate(segments):
            combined += _synthesize_segment(tts, segment, language, speaker_wav)
            if i < len(segments) - 1:
                combined += silence
        _tts_last_use = time.time()
    _schedule_unload()

    buffer = BytesIO()
    combined.export(buffer, format="wav")
    return buffer.getvalue()


def status() -> dict:
    return {
        "stt_loaded": _whisper is not None,
        "stt": f"faster-whisper {WHISPER_MODEL} ({WHISPER_DEVICE})",
        "tts_loaded": _tts is not None,
        "tts": f"xtts_v2 ({_tts_device or 'carrega sob demanda'})",
    }
