"""
API de Chatbot com RAG (Retrieval-Augmented Generation)

Este módulo implementa uma API FastAPI que integra:
- Recuperação de contexto via RAG (Retrieval-Augmented Generation)
- Geração de respostas usando Ollama (llama3:8b)
- Vectorstore ChromaDB para busca semântica

Endpoints disponíveis:
- POST /chat: Envia uma mensagem e recebe resposta contextualizada
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import logging
import json

from rag.retriever import retrieve_context, retrieve_context_multi

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="IVIBE Chatbot API",
    description="API dos agentes IVIBE",
    version="1.0.0"
)

# Configurar CORS para permitir requisições do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, precismoas especificar os domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir arquivos estáticos
BASE_DIR = Path(__file__).resolve().parents[1]
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Carregar configuração dos agentes
CONFIG_FILE = BASE_DIR / "agents_config.json"
with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
    AGENTS_CONFIG = json.load(f)

# Configuração padrão (retrocompatibilidade)
PERSONA = (BASE_DIR / "prompts" / "persona.txt").read_text(encoding="utf-8")
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3:8b"


# =========================
# Funções Auxiliares
# =========================
def save_analytics(agent_id: str, agent_name: str, message: str, response: str, response_time: float):
    """Salva estatísticas de uso."""
    from datetime import datetime
    import threading
    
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
                        "messages_today": 0,
                        "avg_response_time": 0.0,
                        "success_rate": 100.0
                    },
                    "agents": {
                        "wilson_borges": {
                            "total_messages": 0,
                            "today_messages": 0,
                            "avg_response_time": 0.0,
                            "total_tokens": 0
                        },
                        "tulio": {
                            "total_messages": 0,
                            "today_messages": 0,
                            "avg_response_time": 0.0,
                            "total_tokens": 0
                        }
                    }
                }
            
            # Estimar tokens
            tokens = len(message + response) // 4
            
            # Adicionar nova conversa
            conversation = {
                "timestamp": datetime.now().isoformat(),
                "agent_id": agent_id,
                "agent_name": agent_name,
                "message": message[:100],  # Limitar tamanho da mansafgem
                "response_time": response_time,
                "tokens": tokens
            }
            data["conversations"].append(conversation)
            
            # Limitar histórico a 1000 conversas
            if len(data["conversations"]) > 1000:
                data["conversations"] = data["conversations"][-1000:]
            
            # Atualizar summary
            data["summary"]["total_conversations"] = len(data["conversations"])
            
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
                    "today_messages": 0,
                    "avg_response_time": 0.0,
                    "total_tokens": 0
                }
            
            agent_data = data["agents"][agent_id]
            agent_data["total_messages"] += 1
            agent_data["total_tokens"] += tokens
            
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


# Schemas
class ChatRequest(BaseModel):
    message: str
    agent_id: str = "tulio"
class ChatResponse(BaseModel):
    reply: str
    agent_name: str
    agent_id: str


# Endpoints
@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """
    Endpoint principal para interação com o chatbot multi-agente.
    
    Args:
        req (ChatRequest): Objeto contendo a mensagem do usuário e agent_id
        
    Returns:
        ChatResponse: Resposta do chatbot com informações do agente
        
    Raises:
        HTTPException: Erro de conexão ou processamento
    """
    # Validação
    if req.agent_id not in AGENTS_CONFIG["agents"]:
        available = list(AGENTS_CONFIG["agents"].keys())
        raise HTTPException(
            status_code=400,
            detail=f"Agente '{req.agent_id}' não encontrado. Disponíveis: {available}"
        )
    
    agent = AGENTS_CONFIG["agents"][req.agent_id]
    logger.info(f"[{req.agent_id}] Recebida mensagem: {req.message}")
    
    import time
    start_time = time.time()
    rag_start = time.time()

    # Recuperação do contexto via RAG do vectorstore específico
    try:
        logger.info(f"[{req.agent_id}] Recuperando contexto via RAG...")
        context = retrieve_context_multi(
            query=req.message,
            vectorstore_path=agent["vectorstore_path"]
        )
        rag_time = round(time.time() - rag_start, 2)
        logger.info(f"[{req.agent_id}] Contexto recuperado: {len(context)} caracteres em {rag_time}s")
    except Exception as e:
        logger.error(f"[{req.agent_id}] Erro ao recuperar contexto: {e}")
        context = ""

    # Carrega persona do agente
    persona_start = time.time()
    persona_path = BASE_DIR / agent["persona_file"]
    try:
        persona = persona_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        logger.warning(f"[{req.agent_id}] Persona não encontrada, usando padrão")
        persona = PERSONA
    persona_time = round(time.time() - persona_start, 2)
    logger.info(f"[{req.agent_id}] Persona carregada em {persona_time}s")
    
    # Monta mensagens no formato de dialogo, incluindo instruções claras para o modelo
    messages = [
        {
            "role": "system",
            "content": persona
        },
        {
            "role": "system",
            "content": (
                "=== CONTEXT FROM YOUR KNOWLEDGE ===\n"
                f"{context if context else '[NO RELEVANT INFORMATION FOUND]'}\n\n"
                "=== HOW TO RESPOND ===\n"
                "1. ALWAYS base your answer on the Context above - cite experiences, facts and insights from it\n"
                "2. Write naturally, like you're having a conversation with someone\n"
                "3. Share personal stories and examples from your journey when relevant\n"
                "4. Be authentic - use your personality, expressions and way of speaking\n"
                "5. Structure your answer clearly with numbered lists (1., 2., 3.) when organizing multiple points\n"
                "6. Keep it engaging but concise - aim for 3-5 paragraphs\n"
                "7. Don't be overly formal - be approachable and human\n"
                "8. Connect concepts to real experiences and practical applications\n"
                "9. NEVER use markdown formatting like **bold**, *italic*, or __underline__ - write in plain text only"
            )
        },
        {
            "role": "user",
            "content": req.message
        }
    ]

    # Chamada ao Ollama com configurações do agente
    ollama_start = time.time()
    logger.info(f"[{req.agent_id}] Enviando requisição para Ollama (modelo: {agent['model']})...")
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": agent["model"],
                "messages": messages,
                "stream": False,
                "options": {
                    "num_ctx": 1024,       # Reduzido de 2048 para velocidade
                    "num_predict": 300,    # Reduzido de 600 para velocidade
                    "temperature": 0.6,    # Mais natural e com personalidade
                    "top_p": 0.92,         # Variedade balanceada
                    "top_k": 40,           # Reduzido de 50 para velocidade
                    "repeat_penalty": 1.2, # Aumentado de 1.15 para evitar repetições
                    "stop": ["User:", "###", "\n\nUser:", "\n\nHuman:"]  # Stop tokens
                }
            },
            timeout=120  # Reduzido de 180 para 120 segundos
        )
        ollama_time = round(time.time() - ollama_start, 2)
        logger.info(f"[{req.agent_id}] Resposta do Ollama recebida em {ollama_time}s (status: {response.status_code})")
    except requests.Timeout:
        logger.error(f"[{req.agent_id}] Timeout ao conectar no Ollama")
        raise HTTPException(status_code=504, detail="Timeout ao aguardar resposta do modelo")
    except requests.RequestException as e:
        logger.error(f"[{req.agent_id}] Erro ao conectar no Ollama: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao conectar no Ollama: {e}")

    # Processa resposta do Ollama
    try:
        ollama_response = response.json()
        logger.info(f"[{req.agent_id}] Resposta JSON parseada com sucesso")
    except ValueError:
        logger.error(f"[{req.agent_id}] Resposta do Ollama não é JSON válido")
        raise HTTPException(status_code=500, detail="Resposta inválida do Ollama (não é JSON)")

    if "message" not in ollama_response:
        logger.error(f"[{req.agent_id}] Resposta sem campo 'message': {ollama_response}")
        raise HTTPException(status_code=500, detail=str(ollama_response))

    output = ollama_response["message"]["content"]
    total_time = round(time.time() - start_time, 2)
    logger.info(f"[{req.agent_id}] Resposta gerada com sucesso ({len(output)} caracteres)")
    logger.info(f"[{req.agent_id}] TEMPO TOTAL: {total_time}s (RAG: {rag_time}s, Ollama: {ollama_time}s)")

    # Salvar analytics
    try:
        response_time = total_time
        save_analytics(req.agent_id, agent["name"], req.message, output, response_time)
    except Exception as e:
        logger.warning(f"Erro ao salvar analytics: {e}")

    # Retorno com informações do agente
    return ChatResponse(
        reply=output.strip(),
        agent_name=agent["name"],
        agent_id=req.agent_id
    )


@app.get("/agents")
def list_agents():
    """
    Lista todos os agentes disponíveis.
    
    Returns:
        dict: Dicionário com informações de cada agente
    """
    return {
        "agents": {
            agent_id: {
                "name": config["name"],
                "description": config["description"],
                "model": config["model"],
                "temperature": config["temperature"]
            }
            for agent_id, config in AGENTS_CONFIG["agents"].items()
        }
    }


@app.get("/health")
def health():
    """
    Verifica o status da API.
    
    Returns:
        dict: Status e número de agentes disponíveis
    """
    return {
        "status": "ok",
        "total_agents": len(AGENTS_CONFIG["agents"]),
        "agents": list(AGENTS_CONFIG["agents"].keys())
    }


@app.get("/analytics")
def get_analytics():
    """
    Retorna estatísticas de uso dos agentes.
    """
    # Carregar dados de analytics
    analytics_file = BASE_DIR / "analytics.json"
    
    if not analytics_file.exists():
        # Criar arquivo inicial se não existir
        initial_data = {
            "conversations": [],
            "summary": {
                "total_conversations": 0,
                "messages_today": 0,
                "avg_response_time": 0.0,
                "success_rate": 100.0
            },
            "agents": {
                "wilson_borges": {
                    "total_messages": 0,
                    "today_messages": 0,
                    "avg_response_time": 0.0,
                    "total_tokens": 0
                },
                "tulio": {
                    "total_messages": 0,
                    "today_messages": 0,
                    "avg_response_time": 0.0,
                    "total_tokens": 0
                }
            }
        }
        analytics_file.write_text(json.dumps(initial_data, indent=2, ensure_ascii=False))
        return {**initial_data, "charts": get_chart_data(initial_data), "recent_conversations": []}
    
    try:
        data = json.loads(analytics_file.read_text(encoding='utf-8'))
        
        # Adicionar dados dos gráficos
        charts = get_chart_data(data)
        
        # Últimas 10 conversas
        recent = sorted(data.get("conversations", []), key=lambda x: x.get("timestamp", ""), reverse=True)[:10]
        
        return {
            **data,
            "charts": charts,
            "recent_conversations": recent
        }
    except Exception as e:
        logger.error(f"Erro ao carregar analytics: {e}")
        return {"error": str(e)}


# -------------------------
# KPI storage and diagnostics
# -------------------------
from typing import List, Optional
from pydantic import Field

KPIS_FILE = BASE_DIR / "kpis.json"
DIAGNOSTICS_FILE = BASE_DIR / "diagnostics.json"


def load_json_file(path):
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_json_file(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str))


class KPIIn(BaseModel):
    category: str
    name: str
    value: float
    timestamp: Optional[str] = None
    region: Optional[str] = None
    partner: Optional[str] = None
    targetValue: Optional[float] = None
    variance: Optional[float] = None


class KPIOut(KPIIn):
    id: int


class DiagnosticRequest(BaseModel):
    kpi_ids: Optional[List[int]] = Field(default=None)
    kpis: Optional[List[KPIIn]] = Field(default=None)
    region: Optional[str] = None
    partner: Optional[str] = None
    problem: Optional[str] = None
    urgency: Optional[str] = "MÉDIA"


class DiagnosticResponse(BaseModel):
    diagnosis: str
    raw: dict


@app.post("/kpis", response_model=KPIOut)
def create_kpi(kpi: KPIIn):
    items = load_json_file(KPIS_FILE)
    next_id = max((it.get("id", 0) for it in items), default=0) + 1
    obj = kpi.dict()
    obj.update({"id": next_id})
    if not obj.get("timestamp"):
        from datetime import datetime
        obj["timestamp"] = datetime.now().isoformat()
    items.append(obj)
    save_json_file(KPIS_FILE, items)
    return obj


@app.get("/kpis")
def list_kpis(category: Optional[str] = None, name: Optional[str] = None, region: Optional[str] = None):
    items = load_json_file(KPIS_FILE)
    def matches(it):
        if category and it.get("category") != category:
            return False
        if name and it.get("name") != name:
            return False
        if region and it.get("region") != region:
            return False
        return True
    return [it for it in items if matches(it)]


@app.post("/diagnostics", response_model=DiagnosticResponse)
def run_diagnostic(req: DiagnosticRequest):
    """Gerar diagnóstico automático a partir de KPIs ou dados enviados."""
    # Reunir KPIs
    kpis_list = []
    stored = load_json_file(KPIS_FILE)
    if req.kpi_ids:
        for kid in req.kpi_ids:
            found = next((x for x in stored if x.get("id") == kid), None)
            if found:
                kpis_list.append(found)
    if req.kpis:
        for k in req.kpis:
            d = k.dict()
            from datetime import datetime
            if not d.get("timestamp"):
                d["timestamp"] = datetime.now().isoformat()
            kpis_list.append(d)

    # If no KPIs, error
    if not kpis_list:
        raise HTTPException(status_code=400, detail="Nenhum KPI fornecido para diagnóstico")

    # Construir contexto resumido de KPIs
    kpi_context_lines = []
    for k in kpis_list:
        line = f"- {k.get('name')} ({k.get('category')}) | value={k.get('value')} | target={k.get('targetValue')} | region={k.get('region')} | partner={k.get('partner')} | variance={k.get('variance')}"
        kpi_context_lines.append(line)
    kpi_context = "\n".join(kpi_context_lines)

    # Preparar mensagens para o agente 'diagnostico'
    agent_conf = AGENTS_CONFIG["agents"]["diagnostico"]
    persona_path = BASE_DIR / agent_conf["persona_file"]
    try:
        persona = persona_path.read_text(encoding="utf-8")
    except Exception:
        persona = PERSONA

    user_msg = (
        f"Por favor gere um diagnóstico estruturado com base nos KPIs abaixo:\n{kpi_context}\n\n"
        f"Contexto adicional (region={req.region}, partner={req.partner}, problem={req.problem}, urgency={req.urgency})\n"
        "Siga o fluxo em diagnostico.txt e gere PLANO, MATRIZ e FOLLOW-UP 30/60/90 dias."
    )

    messages = [
        {"role": "system", "content": persona},
        {"role": "system", "content": "=== KPI CONTEXT ===\n" + kpi_context},
        {"role": "user", "content": user_msg}
    ]

    # Chamar Ollama
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": agent_conf["model"],
                "messages": messages,
                "stream": False,
                "options": {
                    "num_ctx": 1024,
                    "num_predict": 400,
                    "temperature": agent_conf.get("temperature", 0.4),
                    "top_p": 0.92,
                    "top_k": 40,
                    "repeat_penalty": 1.2,
                    "stop": ["User:", "###", "\n\nUser:", "\n\nHuman:"]
                }
            },
            timeout=120
        )
    except requests.RequestException as e:
        logger.error(f"Erro ao chamar Ollama para diagnóstico: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    try:
        ollama_response = response.json()
    except ValueError:
        raise HTTPException(status_code=500, detail="Resposta inválida do modelo de diagnóstico")

    if "message" not in ollama_response:
        raise HTTPException(status_code=500, detail="Resposta do modelo sem campo 'message'")

    output = ollama_response["message"]["content"].strip()

    # Salvar diagnóstico básico
    diags = load_json_file(DIAGNOSTICS_FILE)
    next_id = max((d.get("id", 0) for d in diags), default=0) + 1
    diag_obj = {
        "id": next_id,
        "timestamp": __import__('datetime').datetime.now().isoformat(),
        "kpis": kpis_list,
        "region": req.region,
        "partner": req.partner,
        "problem": req.problem,
        "urgency": req.urgency,
        "diagnosis": output
    }
    diags.append(diag_obj)
    save_json_file(DIAGNOSTICS_FILE, diags)

    return DiagnosticResponse(diagnosis=output, raw=ollama_response)


def get_chart_data(data):
    """Gera dados para os gráficos."""
    from datetime import datetime, timedelta
    
    # Últimos 7 dias
    today = datetime.now()
    labels = [(today - timedelta(days=i)).strftime("%d/%m") for i in range(6, -1, -1)]
    
    # Mensagens por dia e agente
    wilson_daily = [0] * 7
    tulio_daily = [0] * 7
    
    for conv in data.get("conversations", []):
        try:
            conv_date = datetime.fromisoformat(conv["timestamp"].replace("Z", "+00:00"))
            days_ago = (today - conv_date).days
            if 0 <= days_ago < 7:
                idx = 6 - days_ago
                if conv["agent_id"] == "wilson_borges":
                    wilson_daily[idx] += 1
                elif conv["agent_id"] == "tulio":
                    tulio_daily[idx] += 1
        except:
            pass
    
    # Uso por hora (hoje)
    hourly_data = [0] * 24
    for conv in data.get("conversations", []):
        try:
            conv_date = datetime.fromisoformat(conv["timestamp"].replace("Z", "+00:00"))
            if conv_date.date() == today.date():
                hourly_data[conv_date.hour] += 1
        except:
            pass
        
    return {
        "daily_messages": {
            "labels": labels,
            "wilson_borges": wilson_daily,
            "tulio": tulio_daily
        },
        "hourly_usage": {
            "labels": [f"{h:02d}:00" for h in range(24)],
            "data": hourly_data
        }
    }


@app.get("/")
def root():
    """Redireciona para o dashboard."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/dashboard.html")
