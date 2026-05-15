"""
API de Voicebot com RAG (Retrieval-Augmented Generation) e Speech-to-Text

Este módulo implementa uma API FastAPI que integra:
- Conversão de áudio para texto usando Whisper LOCAL (faster-whisper)
- Recuperação de contexto via RAG (Retrieval-Augmented Generation)
- Geração de respostas usando Ollama (llama3:8b)
- Conversão de texto para áudio usando Bark TTS LOCAL
- Vectorstore ChromaDB para busca semântica

100% LOCAL - Sem dependências de APIs externas!

Endpoints disponíveis:
- POST /voice-chat: Envia um arquivo de áudio e recebe resposta em áudio
- POST /chat: Endpoint alternativo com texto (compatibilidade)
- GET /health: Verifica status da API
"""

# IMPORTANTE: Configurar torch ANTES de qualquer outro import que use torch
import torch
import numpy as np
import warnings
warnings.filterwarnings("ignore")

# Monkey-patch torch.load para usar weights_only=False (necessário para Bark com PyTorch 2.6+)
_original_torch_load = torch.load
def _patched_torch_load(f, *args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_load(f, *args, **kwargs)
torch.load = _patched_torch_load

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
import requests
import logging
import json
import tempfile
import os
from typing import Optional
import time
import threading

# Importar módulos RAG
from rag.retriever import retrieve_context_multi

# Importar módulos locais de STT e TTS
from api.local_stt import transcribe_audio as local_transcribe
from api.local_tts_bark import text_to_speech as local_tts  # Bark TTS (compatível Python 3.13)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="IVIBE Voicebot API",
    description="API de voicebot com RAG e Speech-to-Text para respostas contextualizadas via áudio",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuração de diretórios
BASE_DIR = Path(__file__).resolve().parents[1]
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Carregar configuração dos agentes
CONFIG_FILE = BASE_DIR / "agents_config.json"
with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
    AGENTS_CONFIG = json.load(f)

# Configuração do Ollama
OLLAMA_URL = "http://localhost:11434/api/chat"

# Configuração do Whisper Local
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")  # tiny, base, small, medium, large-v3
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")  # cpu ou cuda

# Configuração do TTS Local (Bark)
BARK_VOICE_PRESET = os.getenv("BARK_VOICE_PRESET", "v2/pt_speaker_6")  # Voice preset padrão do Bark


# =========================
# Funções Auxiliares
# =========================

def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcreve áudio para texto usando Whisper LOCAL.
    
    Args:
        audio_file_path: Caminho para o arquivo de áudio
        
    Returns:
        str: Texto transcrito
        
    Raises:
        Exception: Erro ao transcrever áudio
    """
    try:
        logger.info(f"Transcrevendo áudio localmente: {audio_file_path}")
        
        # Usar faster-whisper local
        transcription = local_transcribe(
            audio_path=audio_file_path,
            language="pt",
            model_name=WHISPER_MODEL
        )
        
        logger.info(f"Transcrição concluída: {transcription[:100]}...")
        return transcription
        
    except Exception as e:
        logger.error(f"Erro ao transcrever áudio: {e}")
        raise


def text_to_speech(text: str, voice_preset: str = BARK_VOICE_PRESET) -> bytes:
    """
    Converte texto para áudio usando Bark TTS LOCAL.
    
    Args:
        text: Texto a ser convertido
        voice_preset: Voice preset do Bark (ex: v2/pt_speaker_6)
        
    Returns:
        bytes: Áudio em formato WAV
        
    Raises:
        Exception: Erro ao gerar áudio
    """
    try:
        logger.info(f"Gerando áudio TTS localmente (voice: {voice_preset})...")
        
        # Usar Bark TTS local
        audio_file = local_tts(
            text=text,
            voice_preset=voice_preset
        )
        
        # Ler arquivo gerado e retornar bytes
        with open(audio_file, 'rb') as f:
            audio_bytes = f.read()
        
        # Limpar arquivo temporário
        try:
            os.unlink(audio_file)
        except:
            pass
        
        logger.info(f"Áudio TTS gerado: {len(audio_bytes)} bytes")
        
        return audio_bytes
        
    except Exception as e:
        logger.error(f"Erro ao gerar áudio TTS: {e}")
        raise


def save_analytics(agent_id: str, agent_name: str, message: str, response: str, response_time: float, source: str = "voice"):
    """Salva estatísticas de uso."""
    from datetime import datetime
    
    def save():
        try:
            analytics_file = BASE_DIR / "analytics.json"
            
            # Carregar dados existentes
            if analytics_file.exists():
                data = json.loads(analytics_file.read_text(encoding='utf-8'))
            else:
                data = {
                    "conversations": [],
                    "summary": {
                        "total_conversations": 0,
                        "voice_conversations": 0,
                        "text_conversations": 0,
                        "messages_today": 0,
                        "avg_response_time": 0.0,
                        "success_rate": 100.0
                    },
                    "agents": {}
                }
            
            # Estimar tokens
            tokens = len(message + response) // 4
            
            # Adicionar nova conversa
            conversation = {
                "timestamp": datetime.now().isoformat(),
                "agent_id": agent_id,
                "agent_name": agent_name,
                "message": message[:100],
                "response_time": response_time,
                "tokens": tokens,
                "source": source  # "voice" ou "text"
            }
            data["conversations"].append(conversation)
            
            # Limitar histórico a 1000 conversas
            if len(data["conversations"]) > 1000:
                data["conversations"] = data["conversations"][-1000:]
            
            # Atualizar summary
            data["summary"]["total_conversations"] = len(data["conversations"])
            data["summary"]["voice_conversations"] = sum(1 for c in data["conversations"] if c.get("source") == "voice")
            data["summary"]["text_conversations"] = sum(1 for c in data["conversations"] if c.get("source") == "text")
            
            # Mensagens de hoje
            today = datetime.now().date()
            data["summary"]["messages_today"] = sum(
                1 for c in data["conversations"]
                if datetime.fromisoformat(c["timestamp"]).date() == today
            )
            
            # Tempo médio de resposta
            response_times = [c["response_time"] for c in data["conversations"][-100:]]
            data["summary"]["avg_response_time"] = round(sum(response_times) / len(response_times), 2) if response_times else 0.0
            
            # Atualizar stats do agente
            if agent_id not in data["agents"]:
                data["agents"][agent_id] = {
                    "total_messages": 0,
                    "voice_messages": 0,
                    "text_messages": 0,
                    "today_messages": 0,
                    "avg_response_time": 0.0,
                    "total_tokens": 0
                }
            
            agent_data = data["agents"][agent_id]
            agent_data["total_messages"] += 1
            agent_data["total_tokens"] += tokens
            
            if source == "voice":
                agent_data["voice_messages"] = agent_data.get("voice_messages", 0) + 1
            else:
                agent_data["text_messages"] = agent_data.get("text_messages", 0) + 1
            
            agent_messages_today = sum(
                1 for c in data["conversations"]
                if c["agent_id"] == agent_id and datetime.fromisoformat(c["timestamp"]).date() == today
            )
            agent_data["today_messages"] = agent_messages_today
            
            # Tempo médio do agente
            agent_times = [c["response_time"] for c in data["conversations"][-100:] if c["agent_id"] == agent_id]
            agent_data["avg_response_time"] = round(sum(agent_times) / len(agent_times), 2) if agent_times else 0.0
            
            # Salvar
            analytics_file.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str))
            
        except Exception as e:
            logger.error(f"Erro ao salvar analytics: {e}")
    
    # Execução em thread separada para não bloquear
    threading.Thread(target=save, daemon=True).start()


def generate_llm_response(message: str, agent_id: str, agent_config: dict, persona: str) -> str:
    """
    Gera resposta usando LLM com RAG.
    
    Args:
        message: Mensagem do usuário (texto)
        agent_id: ID do agente
        agent_config: Configuração do agente
        persona: Persona do agente
        
    Returns:
        str: Resposta gerada
    """
    # Recuperar contexto via RAG
    try:
        logger.info(f"[{agent_id}] Recuperando contexto via RAG...")
        context = retrieve_context_multi(
            query=message,
            vectorstore_path=agent_config["vectorstore_path"]
        )
        logger.info(f"[{agent_id}] Contexto recuperado: {len(context)} caracteres")
    except Exception as e:
        logger.error(f"[{agent_id}] Erro ao recuperar contexto: {e}")
        context = ""

    # Montar mensagens
    messages = [
        {
            "role": "system",
            "content": persona
        },
        {
            "role": "system",
            "content": (
                "=== CONTEXTO DO SEU CONHECIMENTO ===\n"
                f"{context if context else '[NENHUMA INFORMAÇÃO RELEVANTE ENCONTRADA]'}\n\n"
                "=== COMO RESPONDER ===\n"
                "1. SEMPRE baseie sua resposta no Contexto acima - cite experiências, fatos e insights dele\n"
                "2. Escreva naturalmente, como se estivesse conversando\n"
                "3. Compartilhe histórias pessoais e exemplos da sua jornada quando relevante\n"
                "4. Seja autêntico - use sua personalidade e forma de falar\n"
                "5. Estruture sua resposta de forma clara\n"
                "6. Seja envolvente mas conciso - 3-5 parágrafos\n"
                "7. Não seja excessivamente formal - seja acessível e humano\n"
                "8. Conecte conceitos a experiências reais e aplicações práticas\n"
                "9. IMPORTANTE: Esta é uma conversa por voz, então seja natural e conversacional"
            )
        },
        {
            "role": "user",
            "content": message
        }
    ]

    # Chamar Ollama
    logger.info(f"[{agent_id}] Enviando para Ollama (modelo: {agent_config['model']})...")
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": agent_config["model"],
                "messages": messages,
                "stream": False,
                "options": {
                    "num_ctx": 2048,
                    "num_predict": 600,
                    "temperature": 0.6,
                    "top_p": 0.92,
                    "top_k": 50,
                    "repeat_penalty": 1.15,
                    "stop": ["User:", "###", "\n\nUser:", "\n\nHuman:"]
                }
            },
            timeout=180
        )
        
        if response.status_code != 200:
            raise Exception(f"Ollama retornou status {response.status_code}")
        
        ollama_response = response.json()
        
        if "message" not in ollama_response:
            raise Exception(f"Resposta inválida do Ollama: {ollama_response}")
        
        output = ollama_response["message"]["content"]
        logger.info(f"[{agent_id}] Resposta gerada ({len(output)} caracteres)")
        
        return output
        
    except Exception as e:
        logger.error(f"[{agent_id}] Erro ao gerar resposta: {e}")
        raise


# =========================
# Schemas
# =========================

class ChatRequest(BaseModel):
    message: str
    agent_id: str = "default"


class VoiceChatResponse(BaseModel):
    transcription: str
    reply: str
    agent_name: str
    agent_id: str
    response_time: float


class ChatResponse(BaseModel):
    reply: str
    agent_name: str
    agent_id: str
    response_time: float


# =========================
# Endpoints
# =========================

@app.get("/health")
def health_check():
    """Verifica se a API está funcionando."""
    return {
        "status": "ok",
        "service": "IVIBE Voicebot API",
        "version": "1.0.0",
        "agents": list(AGENTS_CONFIG["agents"].keys())
    }


@app.post("/voice-chat")
async def voice_chat(
    audio: UploadFile = File(...),
    agent_id: str = Form("default"),
    return_audio: str = Form("true")  # "true" para retornar áudio, "false" para JSON
):
    """
    Endpoint principal para interação por voz.
    
    Recebe um arquivo de áudio, transcreve para texto, processa com RAG e LLM,
    e retorna a resposta em áudio (TTS) ou JSON.
    
    Args:
        audio: Arquivo de áudio (WAV, MP3, OGG, etc.)
        agent_id: ID do agente a ser usado
        return_audio: "true" para retornar MP3, "false" para retornar JSON com texto
        
    Returns:
        Response: Áudio MP3 da resposta ou JSON com transcrição e resposta
    """
    start_time = time.time()
    
    # Validar agente
    if agent_id not in AGENTS_CONFIG["agents"]:
        available = list(AGENTS_CONFIG["agents"].keys())
        raise HTTPException(
            status_code=400,
            detail=f"Agente '{agent_id}' não encontrado. Disponíveis: {available}"
        )
    
    agent = AGENTS_CONFIG["agents"][agent_id]
    logger.info(f"[{agent_id}] Recebido áudio de {audio.filename}")
    
    # Salvar áudio temporariamente
    temp_audio_path = None
    try:
        # Criar arquivo temporário
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(audio.filename).suffix) as temp_file:
            temp_audio_path = temp_file.name
            content = await audio.read()
            temp_file.write(content)
        
        logger.info(f"[{agent_id}] Áudio salvo temporariamente: {temp_audio_path}")
        
        # Transcrever áudio
        transcription = transcribe_audio(temp_audio_path)
        logger.info(f"[{agent_id}] Transcrição: {transcription}")
        
        # Carregar persona
        persona_path = BASE_DIR / agent["persona_file"]
        try:
            persona = persona_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            logger.warning(f"[{agent_id}] Persona não encontrada")
            persona = "Você é um assistente útil e prestativo."
        
        # Gerar resposta
        response_text = generate_llm_response(transcription, agent_id, agent, persona)
        
        # Calcular tempo de resposta
        response_time = round(time.time() - start_time, 2)
        
        # Salvar analytics
        save_analytics(
            agent_id=agent_id,
            agent_name=agent["name"],
            message=transcription,
            response=response_text,
            response_time=response_time,
            source="voice"
        )
        
        # Decidir formato de resposta
        if return_audio.lower() == "true":
            # Gerar áudio da resposta
            try:
                audio_bytes = text_to_speech(response_text)
                
                # Retornar áudio com headers customizados
                return Response(
                    content=audio_bytes,
                    media_type="audio/wav",
                    headers={
                        "X-Transcription": transcription[:200],  # Limitado a 200 chars
                        "X-Agent-Name": agent["name"],
                        "X-Agent-Id": agent_id,
                        "X-Response-Time": str(response_time),
                        "Content-Disposition": f'inline; filename="response.wav"'
                    }
                )
            except Exception as e:
                logger.error(f"[{agent_id}] Erro ao gerar TTS, retornando JSON: {e}")
                # Fallback para JSON se TTS falhar
                return JSONResponse({
                    "transcription": transcription,
                    "reply": response_text,
                    "agent_name": agent["name"],
                    "agent_id": agent_id,
                    "response_time": response_time,
                    "audio_error": str(e)
                })
        else:
            # Retornar JSON
            return JSONResponse({
                "transcription": transcription,
                "reply": response_text,
                "agent_name": agent["name"],
                "agent_id": agent_id,
                "response_time": response_time
            })
        
    except Exception as e:
        logger.error(f"[{agent_id}] Erro ao processar áudio: {e}")
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        # Limpar arquivo temporário
        if temp_audio_path and os.path.exists(temp_audio_path):
            try:
                os.unlink(temp_audio_path)
                logger.info(f"[{agent_id}] Arquivo temporário removido")
            except Exception as e:
                logger.warning(f"[{agent_id}] Erro ao remover arquivo temporário: {e}")


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """
    Endpoint alternativo com entrada de texto (compatibilidade).
    
    Args:
        req: Requisição com mensagem em texto
        
    Returns:
        ChatResponse: Resposta do agente
    """
    start_time = time.time()
    
    # Validar agente
    if req.agent_id not in AGENTS_CONFIG["agents"]:
        available = list(AGENTS_CONFIG["agents"].keys())
        raise HTTPException(
            status_code=400,
            detail=f"Agente '{req.agent_id}' não encontrado. Disponíveis: {available}"
        )
    
    agent = AGENTS_CONFIG["agents"][req.agent_id]
    logger.info(f"[{req.agent_id}] Mensagem de texto: {req.message}")
    
    try:
        # Carregar persona
        persona_path = BASE_DIR / agent["persona_file"]
        try:
            persona = persona_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            logger.warning(f"[{req.agent_id}] Persona não encontrada")
            persona = "Você é um assistente útil e prestativo."
        
        # Gerar resposta
        response_text = generate_llm_response(req.message, req.agent_id, agent, persona)
        
        # Calcular tempo de resposta
        response_time = round(time.time() - start_time, 2)
        
        # Salvar analytics
        save_analytics(
            agent_id=req.agent_id,
            agent_name=agent["name"],
            message=req.message,
            response=response_text,
            response_time=response_time,
            source="text"
        )
        
        return ChatResponse(
            reply=response_text,
            agent_name=agent["name"],
            agent_id=req.agent_id,
            response_time=response_time
        )
        
    except Exception as e:
        logger.error(f"[{req.agent_id}] Erro ao processar mensagem: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/analytics")
def get_analytics():
    """Retorna estatísticas de uso."""
    try:
        analytics_file = BASE_DIR / "analytics.json"
        if analytics_file.exists():
            data = json.loads(analytics_file.read_text(encoding='utf-8'))
            return data
        else:
            return {"error": "Nenhuma estatística disponível ainda"}
    except Exception as e:
        logger.error(f"Erro ao carregar analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
