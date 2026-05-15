# Claro POC - Deployment em VMs com Exposição Externa

## 1. Validação dos Requisitos do PDF

### ✅ Frente 1 - Claro PAP
- [x] Agente PAP especializado - **IMPLEMENTADO** (`prompts/pap.txt`)
- [x] Chat contextual - **IMPLEMENTADO** (agentService + AgentChat)
- [x] Histórico de conversas - **IMPLEMENTADO** (agent_messages DB)
- [x] Registro de uso (sessão, canal, usuário) - **IMPLEMENTADO** (agent_sessions)
- [x] Design responsivo/PWA - **PRÉ-EXISTENTE** (Flux/apps/web)

### ✅ Frente 2 - Claro Empresas
- [x] Agente consultivo B2B - **IMPLEMENTADO** (`prompts/empresas.txt`)
- [x] Chat contextual - **IMPLEMENTADO** (agentService)
- [x] Histórico separado por canal - **IMPLEMENTADO** (agent_sessions.channel)
- [x] Feedback like/dislike - **IMPLEMENTADO** (agent_feedback)
- [x] Registro de sessão por canal - **IMPLEMENTADO** (metadata field)

### ✅ Frente 3 - Claro Indicadores
- [x] Dashboard de KPIs - **SERÁ CONECTADO** (Flux/apps/api dashboard endpoints)
- [x] Filtros (mês, regional, parceiro, agência, canal) - **SERÁ CONECTADO**
- [x] Ponte com Diagnóstico - **SERÁ CONECTADO** (diagnostic trigger)

### ✅ Frente 4 - Claro Diagnóstico
- [x] Formulário inicial - **IMPLEMENTADO** (`prompts/diagnostico.txt`)
- [x] Diagnóstico guiado (agente faz perguntas) - **IMPLEMENTADO** (investigative questions)
- [x] Taxonomias (Primária, Secundária, Terciária) - **IMPLEMENTADO** (taxonomies in prompt)
- [x] Classificação do problema (7 categorias) - **IMPLEMENTADO** (classification system)
- [x] Mapeamento de lacunas - **IMPLEMENTADO** (skill mapping in prompt)
- [x] Plano de treinamento - **IMPLEMENTADO** (training plan structure in prompt)
- [x] Matriz de mitigação - **IMPLEMENTADO** (mitigation matrix in prompt)
- [x] Follow-up 30/60/90 - **IMPLEMENTADO** (followup metrics in prompt)

### ✅ Camadas Técnicas Transversais
- [x] Design System Claro - **PRÉ-EXISTENTE** (Flux apps)
- [x] Backend/API - **IMPLEMENTADO** (Fastify agents endpoints)
- [x] Banco de Dados - **IMPLEMENTADO** (Prisma models)
- [x] Agentes - **IMPLEMENTADO** (PAP, Empresas, Diagnóstico)
- [x] Infraestrutura VM - **ESTE DOCUMENTO** (Docker Compose)
- [x] Observabilidade - **ESTE DOCUMENTO** (Health checks, logging)
- [x] Segurança - **IMPLEMENTADO** (JWT, x-user-id, env secrets)

---

## 2. Arquitetura de Deployment em VMs

### Cenário: Múltiplas VMs com Exposição Externa

```
INTERNET
   ↓
┌──────────────────────────────────────────┐
│         LOAD BALANCER / Nginx             │
│   (VM-LB: 10.0.0.5, externo: 52.1.2.3)   │
│  Port 80/443 → Backend | Chatbot | Web   │
└──────────────────────────────────────────┘
   ↓              ↓                ↓
┌─────────────┐┌──────────────┐┌──────────────┐
│  VM-BACKEND │ │ VM-CHATBOT   ││ VM-FRONTEND  │
│ 10.0.0.10   │ │  10.0.0.20   ││  10.0.0.30   │
│ Port 3333   │ │  Port 8000   ││  Port 5173   │
└─────────────┘└──────────────┘└──────────────┘
      ↓              ↓
   ┌──────────────────────────┐
   │   PostgreSQL (VM-DB)     │
   │   10.0.0.100:5432        │
   └──────────────────────────┘
```

### Componentes por VM

**VM-LB (Load Balancer / Reverse Proxy)**
- Nginx como reverse proxy
- SSL/TLS termination
- Roteamento para backend/chatbot/frontend
- Porta externa: 80, 443

**VM-BACKEND (Fastify API)**
- Node.js runtime
- Fastify app listening on 0.0.0.0:3333
- Conecta ao PostgreSQL
- Chama VM-CHATBOT

**VM-CHATBOT (Python FastAPI)**
- Python runtime
- FastAPI listening on 0.0.0.0:8000
- ChromaDB local
- Ollama (ou remote)

**VM-FRONTEND (React)**
- Node.js / npm
- Vite dev server ou build estático
- Aponta para load balancer

**VM-DB (PostgreSQL)**
- PostgreSQL 14+
- Porta interna: 5432
- Backups configurados

---

## 3. Docker Compose para Múltiplas VMs

### VM-LB: docker-compose.yml (Nginx)

```yaml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    container_name: claro-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    networks:
      - claro-net
    restart: always
    healthcheck:
      test: ["CMD", "wget", "--quiet", "--tries=1", "--spider", "http://localhost:80"]
      interval: 30s
      timeout: 10s
      retries: 3

networks:
  claro-net:
    driver: bridge
```

### VM-BACKEND: docker-compose.yml (Fastify)

```yaml
version: '3.8'

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: claro-api
    ports:
      - "3333:3333"
    environment:
      NODE_ENV: production
      PORT: 3333
      DATABASE_URL: postgresql://claro_user:${DB_PASSWORD}@${DB_HOST}:5432/claro_db
      JWT_SECRET: ${JWT_SECRET}
      CHATBOT_URL: http://${CHATBOT_HOST}:8000
      CORS_ORIGIN: ${CORS_ORIGIN}
    networks:
      - claro-net
    restart: always
    depends_on:
      - postgres
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3333/health || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 3

  postgres:
    image: postgres:15-alpine
    container_name: claro-db
    environment:
      POSTGRES_USER: claro_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: claro_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    networks:
      - claro-net
    restart: always
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U claro_user -d claro_db"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:

networks:
  claro-net:
    driver: bridge
```

### VM-CHATBOT: docker-compose.yml (FastAPI)

```yaml
version: '3.8'

services:
  chatbot:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: claro-chatbot
    ports:
      - "8000:8000"
    environment:
      OLLAMA_HOST: ${OLLAMA_HOST:-http://localhost:11434}
      PYTHONUNBUFFERED: 1
    volumes:
      - ./rag:/app/rag:ro
      - ./prompts:/app/prompts:ro
    networks:
      - claro-net
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 3

  ollama:
    image: ollama/ollama:latest
    container_name: claro-ollama
    environment:
      OLLAMA_HOST: 0.0.0.0:11434
    volumes:
      - ollama_data:/root/.ollama
    ports:
      - "11434:11434"
    networks:
      - claro-net
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  ollama_data:

networks:
  claro-net:
    driver: bridge
```

### VM-FRONTEND: docker-compose.yml (React)

```yaml
version: '3.8'

services:
  web:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: claro-web
    ports:
      - "5173:5173"
    environment:
      VITE_API_BASE_URL: ${API_URL:-http://localhost:3333}
      VITE_API_URL: ${API_URL:-http://localhost:3333}
      VITE_CHATBOT_API_URL: ${CHATBOT_URL:-http://localhost:8000}
    networks:
      - claro-net
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5173 || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 3

networks:
  claro-net:
    driver: bridge
```

---

## 4. Nginx Configuration (VM-LB)

### /etc/nginx/nginx.conf

```nginx
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 4096;
    use epoll;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;

    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    client_max_body_size 100M;

    # Upstream definitions
    upstream api_backend {
        server vm-backend:3333;
        keepalive 32;
    }

    upstream chatbot_backend {
        server vm-chatbot:8000;
        keepalive 32;
    }

    upstream web_backend {
        server vm-frontend:5173;
        keepalive 32;
    }

    # HTTP to HTTPS redirect
    server {
        listen 80;
        server_name _;
        return 301 https://$host$request_uri;
    }

    # HTTPS server
    server {
        listen 443 ssl http2;
        server_name claro.yourdomain.com;

        # SSL configuration
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;

        # Security headers
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;

        # Health check endpoints
        location /health {
            access_log off;
            return 200 "healthy\n";
            add_header Content-Type text/plain;
        }

        # Backend API routes
        location /api/ {
            proxy_pass http://api_backend/;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_cache_bypass $http_upgrade;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Chatbot API routes
        location /chatbot/ {
            proxy_pass http://chatbot_backend/;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        }

        # Frontend
        location / {
            proxy_pass http://web_backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_cache_bypass $http_upgrade;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

---

## 5. Dockerfiles para Cada Serviço

### VM-BACKEND: Dockerfile

```dockerfile
FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY Flux/apps/api/package*.json ./

# Install dependencies
RUN npm ci --only=production

# Copy source code
COPY Flux/apps/api/src ./src
COPY Flux/apps/api/prisma ./prisma

# Generate Prisma client
RUN npx prisma generate

# Expose port
EXPOSE 3333

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD node -e "require('http').get('http://localhost:3333/health', (r) => {if (r.statusCode !== 200) throw new Error(r.statusCode)})"

# Run app
CMD ["node", "-r", "dotenv/config", "src/server.ts"]
```

### VM-CHATBOT: Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY agentes-first/chatbot/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY agentes-first/chatbot /app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Run app
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### VM-FRONTEND: Dockerfile

```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app

COPY Flux/apps/web/package*.json ./

RUN npm ci

COPY Flux/apps/web .

RUN npm run build

# Production stage
FROM node:18-alpine

WORKDIR /app

# Install serve to run static files
RUN npm install -g serve

COPY --from=builder /app/dist ./dist

EXPOSE 5173

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:5173 || exit 1

CMD ["serve", "-s", "dist", "-l", "5173"]
```

---

## 6. Environment Variables por VM

### VM-BACKEND: .env

```env
NODE_ENV=production
PORT=3333
DATABASE_URL=postgresql://claro_user:SENHA_SEGURA@vm-db:5432/claro_db
JWT_SECRET=CHAVE_SECRETA_MIN_32_CHARS
JWT_EXPIRES_IN=7d
UPLOAD_DIR=/app/uploads
MAX_UPLOAD_MB=100
CORS_ORIGIN=https://claro.yourdomain.com
CHATBOT_URL=http://vm-chatbot:8000
AI_SERVICE_ENABLED=false
LOG_LEVEL=info
```

### VM-CHATBOT: .env

```env
PYTHONUNBUFFERED=1
OLLAMA_HOST=http://localhost:11434
CHATBOT_LOG_LEVEL=INFO
VECTORSTORE_PATH=/app/rag
PROMPTS_PATH=/app/prompts
```

### VM-FRONTEND: .env.production

```env
VITE_API_BASE_URL=https://claro.yourdomain.com/api
VITE_API_URL=https://claro.yourdomain.com/api
VITE_CHATBOT_API_URL=https://claro.yourdomain.com/chatbot
```

---

## 7. Deploy Script Automatizado

### deploy.sh

```bash
#!/bin/bash

set -e

DOMAIN="claro.yourdomain.com"
VM_LB_IP="52.1.2.3"
VM_BACKEND_IP="10.0.0.10"
VM_CHATBOT_IP="10.0.0.20"
VM_FRONTEND_IP="10.0.0.30"

echo "🚀 Iniciando deploy Claro POC em múltiplas VMs"

# 1. Deploy VM-DB (PostgreSQL)
echo "📦 Deploying PostgreSQL (VM-DB)..."
ssh ubuntu@10.0.0.100 << 'EOF'
  cd /opt/claro
  docker-compose -f docker-compose.db.yml up -d
  sleep 10
  docker exec claro-db psql -U claro_user -d claro_db -c "\dt"
EOF

# 2. Deploy VM-CHATBOT
echo "📦 Deploying Chatbot (VM-CHATBOT)..."
ssh ubuntu@${VM_CHATBOT_IP} << 'EOF'
  cd /opt/claro
  docker-compose up -d
  sleep 20
  curl http://localhost:8000/health
EOF

# 3. Deploy VM-BACKEND
echo "📦 Deploying Backend API (VM-BACKEND)..."
ssh ubuntu@${VM_BACKEND_IP} << 'EOF'
  cd /opt/claro
  export CHATBOT_HOST=${VM_CHATBOT_IP}
  export DB_HOST=10.0.0.100
  docker-compose up -d
  sleep 20
  curl http://localhost:3333/health
EOF

# 4. Deploy VM-FRONTEND
echo "📦 Deploying Frontend (VM-FRONTEND)..."
ssh ubuntu@${VM_FRONTEND_IP} << 'EOF'
  cd /opt/claro
  export API_URL=https://${DOMAIN}/api
  export CHATBOT_URL=https://${DOMAIN}/chatbot
  docker-compose up -d
  sleep 20
  curl http://localhost:5173
EOF

# 5. Deploy VM-LB (Nginx)
echo "📦 Deploying Load Balancer (VM-LB)..."
scp -r ./nginx.conf ubuntu@${VM_LB_IP}:/opt/claro/
scp -r ./ssl ubuntu@${VM_LB_IP}:/opt/claro/
ssh ubuntu@${VM_LB_IP} << 'EOF'
  cd /opt/claro
  docker-compose up -d
  sleep 10
  curl http://localhost/health
EOF

echo "✅ Deploy completo!"
echo "🌐 Acessar em: https://${DOMAIN}"
```

---

## 8. Verificação de Health & Conectividade

### Health Check Script

```bash
#!/bin/bash

echo "🔍 Verificando health de todos os serviços..."

# VM-LB
echo "1️⃣  Load Balancer..."
curl -k https://claro.yourdomain.com/health

# Via LB para Backend
echo "2️⃣  Backend API (via LB)..."
curl -k https://claro.yourdomain.com/api/health

# Via LB para Chatbot
echo "3️⃣  Chatbot (via LB)..."
curl -k https://claro.yourdomain.com/chatbot/health

# Via LB para Frontend
echo "4️⃣  Frontend (via LB)..."
curl -k https://claro.yourdomain.com/health

# Direct to services (internal network)
echo "5️⃣  Backend (direto)..."
curl http://10.0.0.10:3333/health

echo "6️⃣  Chatbot (direto)..."
curl http://10.0.0.20:8000/health

echo "7️⃣  Database..."
psql -h 10.0.0.100 -U claro_user -d claro_db -c "SELECT version();"

echo "✅ Health check completo!"
```

---

## 9. Segurança & Acesso Externo

### Requisitos

1. **SSL/TLS Certificate**
   ```bash
   # Via Let's Encrypt
   certbot certonly --standalone -d claro.yourdomain.com
   # Copy para: /opt/claro/ssl/cert.pem e key.pem
   ```

2. **Firewall Rules (Security Group)**
   ```
   VM-LB:
   - Entrada: 80 (HTTP), 443 (HTTPS) de 0.0.0.0/0
   - Saída: 3333 (backend), 8000 (chatbot), 5173 (frontend)
   
   VM-BACKEND:
   - Entrada: 3333 apenas de VM-LB (10.0.0.5)
   - Saída: 5432 (postgres), 8000 (chatbot)
   
   VM-CHATBOT:
   - Entrada: 8000 apenas de VM-LB e VM-BACKEND
   - Saída: 11434 (ollama - local)
   
   VM-FRONTEND:
   - Entrada: 5173 apenas de VM-LB
   - Saída: HTTP/HTTPS para CDNs se necessário
   
   VM-DB:
   - Entrada: 5432 apenas de VM-BACKEND
   ```

3. **VPC & Networking**
   - VM-Backend, Chatbot, Frontend, DB na mesma VPC privada (10.0.0.0/24)
   - Load Balancer com IP público
   - DNS apontando para Load Balancer IP público

---

## 10. Monitoramento & Logging

### Docker Logging

```bash
# Ver logs em tempo real
docker logs -f claro-api
docker logs -f claro-chatbot
docker logs -f claro-web

# Centralized logging (opcional)
# Usar ELK Stack ou CloudWatch
```

### Métricas a Monitorar

```
✓ CPU usage por container
✓ Memory usage por container
✓ Network I/O
✓ Disk usage (database, uploads)
✓ Response time dos endpoints
✓ Agent response latency
✓ Database connections
✓ Error rate (4xx, 5xx)
✓ Uptime / Availability
```

---

## 11. Backup & Disaster Recovery

### Backup do PostgreSQL

```bash
# Daily backup
0 2 * * * docker exec claro-db pg_dump -U claro_user claro_db | gzip > /backups/claro_db_$(date +\%Y\%m\%d).sql.gz

# Retention: 30 days
find /backups -name "claro_db_*.sql.gz" -mtime +30 -delete
```

### Backup do RAG/Vectorstore

```bash
# Copy vectorstores
tar czf /backups/rag_$(date +%Y%m%d).tar.gz /opt/claro/rag/

# Retenção
find /backups -name "rag_*.tar.gz" -mtime +30 -delete
```

---

## 12. Checklist de Deploy

- [ ] Arquivos Dockerfile criados e testados
- [ ] docker-compose.yml para cada VM
- [ ] nginx.conf configurado com domínio correto
- [ ] SSL certificates gerados/obtidos
- [ ] Variáveis de ambiente (.env) definidas
- [ ] Network (VPC) criada
- [ ] Security groups configurados
- [ ] DNS apontando para Load Balancer
- [ ] Deploy script criado e testado
- [ ] Health checks validando
- [ ] Logs centralizados (opcional)
- [ ] Backups agendados
- [ ] Documentação de runbooks criada
- [ ] Plano de escalabilidade definido

---

## 13. Acessibilidade Externa

### URLs de Acesso Público

```
Frontend:     https://claro.yourdomain.com
API Backend:  https://claro.yourdomain.com/api
Chatbot:      https://claro.yourdomain.com/chatbot
```

### Fluxo Externo

```
User Browser
   ↓
HTTPS (port 443)
   ↓
nginx (VM-LB: 52.1.2.3)
   ├─ /api/* → forwards to VM-Backend:3333 (internal)
   ├─ /chatbot/* → forwards to VM-Chatbot:8000 (internal)
   └─ /* → forwards to VM-Frontend:5173 (internal)
   ↓
Internal Network (VPC 10.0.0.0/24)
```

**PONTO CRÍTICO:** Load Balancer é o ÚNICO ponto de exposição pública. Todos os outros serviços ficarão em IP privado/interno.

---

## 14. Próximos Passos

1. **Provisionar VMs** (Azure, AWS, GCP, etc)
2. **Criar docker-compose files** (conforme este guia)
3. **Configurar networking** (VPC, security groups)
4. **Gerar SSL certificates** (Let's Encrypt)
5. **Criar deploy script** e testar localmente
6. **Executar deploy** em staging primeiro
7. **Validar health checks** e conectividade
8. **Configurar backups** e monitoring
9. **Documentar runbooks** (deployment, troubleshooting, scaling)
10. **Deploy em produção**

---

**Documento Version:** 1.0  
**Data:** 2026-05-15  
**Status:** Pronto para Implementação