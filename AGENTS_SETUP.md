# Claro Agents Setup & Integration Guide

Complete documentation for the three agent systems (PAP, Empresas, Diagnóstico) including environment variables, input/output schemas, database models, and front-back integration.

---

## 1. Environment Variables

### Core Configuration
```env
# Node.js & Server
NODE_ENV=development|test|production
PORT=3333

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/claro_db

# JWT Authentication
JWT_SECRET=your-secret-key-min-32-chars
JWT_EXPIRES_IN=7d

# File Upload
UPLOAD_DIR=./uploads
MAX_UPLOAD_MB=25

# CORS
CORS_ORIGIN=http://localhost:5173

# Chatbot Service (Python FastAPI)
CHATBOT_URL=http://localhost:8000
CHATBOT_HEALTH_CHECK_INTERVAL=30000

# AI Service (Optional advanced features)
AI_SERVICE_ENABLED=false
AI_SERVICE_URL=http://localhost:9000
AI_SERVICE_API_KEY=your-api-key

# Frontend
VITE_API_BASE_URL=http://localhost:3333
VITE_API_URL=http://localhost:3333
VITE_CHATBOT_API_URL=http://localhost:8000
```

### Agent-Specific Configuration (agents_config.json)
```json
{
  "pap": {
    "model": "neural-chat:7b",
    "temperature": 0.3,
    "max_tokens": 1024,
    "vectorstore_path": "./rag/pap_vectors",
    "prompt_file": "./prompts/pap.txt"
  },
  "empresas": {
    "model": "neural-chat:7b",
    "temperature": 0.5,
    "max_tokens": 1500,
    "vectorstore_path": "./rag/empresas_vectors",
    "prompt_file": "./prompts/empresas.txt"
  },
  "diagnostico": {
    "model": "llama3:8b",
    "temperature": 0.4,
    "max_tokens": 2048,
    "vectorstore_path": "./rag/diagnostico_vectors",
    "prompt_file": "./prompts/diagnostico.txt"
  }
}
```

---

## 2. Agent Specifications

### Agent: PAP (Porta a Porta - Field/Commercial)

**Purpose:** Contextual assistance for field sales representatives navigating opportunities, establishments, and closing deals.

**Input Schema:**
```json
{
  "channel": "PAP",
  "content": "string - user question/request",
  "context": {
    "establishmentId": "string (optional)",
    "opportunityId": "string (optional)",
    "establishmentName": "string (optional)",
    "segment": "string (optional)",
    "score": "number (0-100, optional)",
    "temperature": "string (optional) - hot|warm|cold",
    "contactStatus": "string (optional)",
    "lastInteraction": "date-time (optional)"
  }
}
```

**Output Schema:**
```json
{
  "reply": "string - guidance/advice",
  "agentName": "PAP Agent",
  "suggestions": ["string"],
  "metadata": { "responseTime": "number", "tokensUsed": "number" }
}
```

**System Prompt:** `agentes-first/chatbot/prompts/pap.txt`  
**Model:** neural-chat:7b | **Temperature:** 0.3 | **Max tokens:** 1024

---

### Agent: Empresas (B2B Enterprise)

**Purpose:** Consultative B2B assistance for enterprise sales, solution design, and client needs assessment.

**Input Schema:**
```json
{
  "channel": "EMPRESAS",
  "content": "string - user question/need",
  "context": {
    "companyName": "string (optional)",
    "industry": "string (optional)",
    "companySize": "string (optional) - small|medium|large",
    "currentProducts": ["string"] (optional),
    "budget": "string (optional)",
    "painPoint": "string (optional)",
    "decisionMaker": "string (optional)"
  }
}
```

**Output Schema:**
```json
{
  "reply": "string - consultative response",
  "agentName": "Empresas Agent",
  "recommendations": [
    { "product": "string", "reasoning": "string", "eligibility": "boolean" }
  ],
  "followUpQuestion": "string (optional)",
  "metadata": { "responseTime": "number", "tokensUsed": "number" }
}
```

**System Prompt:** `agentes-first/chatbot/prompts/empresas.txt`  
**Model:** neural-chat:7b | **Temperature:** 0.5 | **Max tokens:** 1500

---

### Agent: Diagnóstico (Root Cause Analysis & Training Planning)

**Purpose:** Investigate performance gaps, classify root causes, and generate structured training/action plans.

**Input Schema - Start Diagnostic:**
```json
{
  "channel": "DIAGNOSTICO",
  "startRequest": {
    "kpiContext": {
      "kpi": "string - PDU|vendas|instalacao|etc",
      "region": "string (optional)",
      "partner": "string (optional)",
      "currentValue": "number",
      "targetValue": "number"
    },
    "investigationContext": {
      "area": "string - vendas_pap|suporte|etc",
      "role": "string - vendedor|supervisor|etc",
      "problem": "string - brief statement",
      "urgency": "HIGH|MEDIUM|LOW"
    }
  }
}
```

**Output Schema - Diagnostic Result:**
```json
{
  "sessionId": "string",
  "diagnosticResult": {
    "taxonomyType": "PRIMARY|SECONDARY|TERTIARY",
    "classification": "TRAINING|PROCESS|TOOL|ACESSO|DATA|LEADERSHIP|CULTURE",
    "isTrainingResolvable": "boolean",
    "trainingPlan": {
      "objective": "string",
      "blocks": [
        {
          "title": "string",
          "skills": ["string"],
          "criticalTasks": ["string"],
          "priority": "P0|P1|P2",
          "estimatedHours": "number"
        }
      ],
      "deliveryApproach": "onboarding|recycling|upgrade"
    },
    "mitigationMatrix": [
      {
        "criticalTask": "string",
        "requiredSkill": "string",
        "knowledgeBlock": "string",
        "kpiImpacted": "string"
      }
    ],
    "followUpMetrics": {
      "day30": { "metric": "string", "target": "number" },
      "day60": { "metric": "string", "target": "number" },
      "day90": { "metric": "string", "target": "number" }
    }
  }
}
```

**System Prompt:** `agentes-first/chatbot/prompts/diagnostico.txt`  
**Model:** llama3:8b | **Temperature:** 0.4 | **Max tokens:** 2048

---

## 3. API Endpoints

### Agent Session Endpoints
```
POST   /agent/sessions                      - Create new session
GET    /agent/sessions?channel=PAP          - List sessions (filtered)
GET    /agent/sessions/{sessionId}          - Get session with messages
POST   /agent/sessions/{sessionId}/messages - Send message
POST   /agent/sessions/{sessionId}/close    - Close session
POST   /agent/feedback                      - Add feedback (LIKE/DISLIKE)
```

### Diagnostic Endpoints (Future)
```
POST   /agent/diagnostic/start              - Start diagnostic
POST   /agent/diagnostic/{sessionId}/answer - Answer investigation Q
GET    /agent/diagnostic/{sessionId}        - Get results
GET    /agent/diagnostic                    - List diagnostics
```

### KPI & Diagnostics - Contract Examples

Below are concrete examples and snippets frontend/backend devs should use to interact with the chatbot VM. The OpenAPI spec and Postman collection are available at `agentes-first/chatbot/api/openapi.yaml` and `agentes-first/chatbot/api/postman_collection.json`.

1) Create KPI (server stores KPI in `kpis.json`)

Request (cURL):
```bash
curl -X POST https://chatbot.example.com/kpis \
  -H "Content-Type: application/json" \
  -H "x-user-id: user-123" \
  -d '{
    "category":"Performance",
    "name":"Venda bruta",
    "value":12000,
    "region":"NE",
    "targetValue":15000
  }'
```

Response (201):
```json
{
  "id": 1,
  "category": "Performance",
  "name": "Venda bruta",
  "value": 12000,
  "region": "NE",
  "targetValue": 15000,
  "timestamp": "2026-05-15T12:34:56.789Z"
}
```

JS fetch example (frontend):
```javascript
await fetch(`${CHATBOT_URL}/kpis`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'x-user-id': userId
  },
  body: JSON.stringify({ category:'Performance', name:'Venda bruta', value:12000, region:'NE', targetValue:15000 }),
  timeout: 30000
})
```

2) List KPIs (filters supported: `category`, `name`, `region`)

Request (cURL):
```bash
curl "https://chatbot.example.com/kpis?category=Performance" -H "x-user-id: user-123"
```

Response (200):
```json
[
  { "id":1, "category":"Performance", "name":"Venda bruta", "value":12000, "region":"NE", "timestamp":"..." },
  { "id":2, "category":"Performance", "name":"Instalação", "value":50, "region":"NE", "timestamp":"..." }
]
```

3) Run Diagnostic (by KPI IDs)

Request (cURL):
```bash
curl -X POST https://chatbot.example.com/diagnostics \
  -H "Content-Type: application/json" \
  -H "x-user-id: user-123" \
  -d '{ "kpi_ids": [1,2], "region":"NE", "problem":"Queda PDU","urgency":"ALTA" }'
```

Or send KPIs inline (no prior save):
```bash
curl -X POST https://chatbot.example.com/diagnostics \
  -H "Content-Type: application/json" \
  -H "x-user-id: user-123" \
  -d '{ "kpis":[{"category":"Produtividade","name":"PDU","value":8,"targetValue":12,"region":"NE"}], "region":"NE","problem":"PDU abaixo da meta","urgency":"ALTA" }'
```

Diagnostic response (200) — `diagnosis` contains the human-readable plan (text) and `raw` is the model payload:
```json
{
  "diagnosis": "Resumo: PDU caiu 25%...\nCLASSIFICAÇÃO: TREINAMENTO\nPLANO: ...\nFOLLOW-UP: ...",
  "raw": { /* full model response object */ }
}
```

Errors (examples):
- 400 Bad Request — missing KPIs or invalid payload
- 401 Unauthorized — missing/invalid `x-user-id` or JWT (if enabled)
- 504 Gateway Timeout — model timeout

Notes for devs (frontend & backend):
- Always include `x-user-id` header; backend services should also add `Authorization: Bearer <jwt>` when interacting server-to-server.
- Recommended client timeout for diagnostic calls: 120s (model may take longer); consider async job + webhook if you need sub-10s responses.
- Use the provided `openapi.yaml` for codegen (clients/SDKs) and import the Postman collection for manual testing.
- For create operations that must be idempotent (e.g. KPI ingestion from ETL), attach an `Idempotency-Key` header and deduplicate on server side.
- Validate responses: backend should verify `diagnosis` is present and persist the `raw` payload in the `diagnostics` table for audit.


---

## 4. Database Schema

### AgentSession Model
```
id: UUID (PK)
userId: UUID (FK users)
channel: ENUM (PAP, EMPRESAS, DIAGNOSTICO)
title: String
status: ENUM (ACTIVE, CLOSED) 
startedAt: Timestamp
endedAt: Timestamp
lastMessageAt: Timestamp
metadata: JSON
```

### AgentMessage Model
```
id: UUID (PK)
sessionId: UUID (FK agent_sessions)
role: ENUM (USER, ASSISTANT, SYSTEM)
content: Text
metadata: JSON
createdAt: Timestamp
```

### Diagnostic Model (For Future Enhancement)
```
id: UUID (PK)
sessionId: UUID (FK agent_sessions)
userId: UUID (FK users)
taxonomyType: ENUM (PRIMARY, SECONDARY, TERTIARY)
classification: ENUM (TRAINING, PROCESS, TOOL, ACESSO, DATA, LEADERSHIP, CULTURE)
kpiContext: JSON
investigativeAnswers: JSON
trainingPlan: JSON
mitigationMatrix: JSON
followupMetrics: JSON
status: ENUM (IN_PROGRESS, COMPLETED)
```

---

## 5. Frontend-Backend Integration

### Service Layer (`src/services/agentService.js`)
```javascript
createSession(channel) → sessionId
listSessions(channel, limit, offset) → { sessions, total }
getSession(sessionId) → sessionData
sendMessage(sessionId, content) → { userMessage, agentMessage }
addFeedback(sessionId, rating, comment, messageId?) → feedbackId
closeSession(sessionId) → { status: 'CLOSED' }

// Diagnostic functions (future)
startDiagnostic(kpiContext, context) → sessionId
answerQuestion(sessionId, questionId, answer) → { nextQuestions? }
getDiagnosticResults(sessionId) → diagnosticResult
```

### State Management (`src/store/agentStore.js` - Zustand)
```javascript
{
  sessions: AgentSession[]
  currentSession: AgentSession | null
  selectedChannel: 'PAP' | 'EMPRESAS' | 'DIAGNOSTICO' | null
  loading: boolean
  error: string | null
  
  // Actions
  setSelectedChannel(channel)
  addSession(session)
  addMessageToSession(sessionId, message)
  addFeedbackToSession(sessionId, feedback)
  closeSession(sessionId)
}
```

### User Context
- **Header:** `x-user-id: string` (passed with every authenticated request)
- **Storage:** userId in localStorage, pulled from auth store
- **Fallback:** "demo-user-123" for development

---

## 6. Message Flow Example

**User sends message in PAP chat:**
```
1. Frontend: User types "Como abordo essa oportunidade cold?"
2. Frontend: agentService.sendMessage(sessionId, content)
3. API: POST /agent/sessions/{sessionId}/messages
4. Backend: Save user message to DB
5. Backend: Call Python chatbot service
6. Python: Load PAP agent config + prompt
7. Python: Retrieve RAG context (if available)
8. Python: Call Ollama (neural-chat:7b)
9. Python: Return response
10. Backend: Save agent response to DB
11. API: Return { userMessage, agentMessage }
12. Frontend: Update Zustand store
13. Frontend: Render new messages, scroll to bottom
```

---

## 7. Local Development Setup

### Prerequisites
- Node.js 18+
- PostgreSQL 14+
- Python 3.10+
- Ollama (with models: neural-chat:7b, llama3:8b)

### Backend
```bash
cd Flux/apps/api
npm install
# Set DATABASE_URL, CHATBOT_URL in .env
npx prisma migrate dev
npm run dev  # http://localhost:3333
```

### Python Chatbot
```bash
cd agentes-first/chatbot
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
ollama serve  # In separate terminal
python scripts/init_vectorstores.py  # Initialize RAG
uvicorn api.main:app --reload --port 8000
```

### Frontend
```bash
cd Flux/apps/web
npm install
# Set VITE_API_URL, VITE_CHATBOT_API_URL in .env.local
npm run dev  # http://localhost:5173
```

### Health Checks
```bash
curl http://localhost:3333      # Backend
curl http://localhost:8000      # Chatbot
curl http://localhost:5173      # Frontend
```

---

## 8. Troubleshooting

| Problem | Check | Solution |
|---------|-------|----------|
| "Chatbot unavailable" | `ollama serve` running? | Start Ollama in separate terminal |
| Generic agent responses | RAG vectorstore empty? | Run `init_vectorstores.py` |
| DB migration fails | PostgreSQL running? | `psql -U postgres -d claro_db` |
| Frontend can't reach API | CORS_ORIGIN matches? | Verify env vars match your URLs |
| x-user-id header missing | Auth store initialized? | Check localStorage for userId |

---

## 9. Key Files to Understand

| File | Purpose |
|------|---------|
| `Flux/apps/api/src/modules/agent/agent.schemas.ts` | Request/response validation |
| `Flux/apps/api/src/modules/agent/agent.service.ts` | Agent session CRUD logic |
| `Flux/apps/api/src/shared/integrations/chatbotClient.ts` | Python chatbot HTTP client |
| `agentes-first/chatbot/prompts/pap.txt` | PAP agent system prompt |
| `agentes-first/chatbot/prompts/empresas.txt` | Empresas agent system prompt |
| `agentes-first/chatbot/prompts/diagnostico.txt` | Diagnostic agent system prompt |
| `Flux/apps/web/src/services/agentService.js` | Frontend API service layer |
| `Flux/apps/web/src/store/agentStore.js` | Session state management |

---

## 10. Quick Reference

**Create PAP session:**
```bash
curl -X POST http://localhost:3333/agent/sessions \
  -H "x-user-id: user-123" \
  -H "Content-Type: application/json" \
  -d '{"channel": "PAP"}'
```

**Send message:**
```bash
curl -X POST http://localhost:3333/agent/sessions/{sessionId}/messages \
  -H "x-user-id: user-123" \
  -H "Content-Type: application/json" \
  -d '{"content": "Your question here"}'
```

**List sessions:**
```bash
curl http://localhost:3333/agent/sessions?channel=PAP \
  -H "x-user-id: user-123"
```

---

**Last Updated:** 2026-05-15 | **Version:** 2.0 | **Status:** Complete Architecture
