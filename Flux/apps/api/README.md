# Claro Indicadores API

Backend inicial da POC Claro Indicadores, criado para servir a frente React/Vite `Flux-Front`.

Nesta rodada a API entrega fundação técnica, contratos HTTP mockados e estrutura preparada para banco, upload, parser de planilhas e insights. Parser real, upload real e IA real ainda não foram implementados.

## Stack

- Node.js 20.19+
- TypeScript
- Fastify
- Prisma
- PostgreSQL
- Zod
- Pino
- Docker Compose

## Pré-requisitos

- Node.js `20.19.0` ou superior
- npm
- PostgreSQL local ou Docker

## Configuração

Crie seu `.env` a partir do exemplo:

```bash
cp .env.example .env
```

Variáveis principais:

```env
PORT=3333
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/claro_indicadores?schema=public"
CORS_ORIGIN="http://localhost:5173"
UPLOAD_DIR="./uploads"
MAX_UPLOAD_MB=25
AI_SERVICE_ENABLED=false
```

## Rodando localmente sem Docker

Instale as dependências:

```bash
npm install
```

Garanta que um PostgreSQL local esteja rodando com o banco `claro_indicadores`.

Gere o Prisma Client:

```bash
npm run prisma:generate
```

Rode as migrations quando elas forem criadas:

```bash
npm run prisma:migrate
```

Inicie a API:

```bash
npm run dev
```

## Rodando com Docker Compose

```bash
docker compose up --build
```

A API sobe em `http://localhost:3333` e o Postgres em `localhost:5432`.

## Scripts

```bash
npm run dev
npm run build
npm run start
npm run lint
npm run prisma:generate
npm run prisma:migrate
npm run prisma:studio
```

## Exemplos HTTP

```bash
curl http://localhost:3333/health
curl http://localhost:3333/version
curl http://localhost:3333/dashboard/summary
curl http://localhost:3333/dashboard/timeseries
curl http://localhost:3333/dashboard/rankings
curl http://localhost:3333/dashboard/filters
curl http://localhost:3333/alerts
curl http://localhost:3333/history
curl http://localhost:3333/indicator-sources
curl http://localhost:3333/indicator-sources/source-1
```

Insight mockado:

```bash
curl -X POST http://localhost:3333/insights/summary \
  -H "Content-Type: application/json" \
  -d '{
    "period": "2025-06",
    "filters": { "regional": "RJ", "partner": "Parceiro X" },
    "metrics": [
      {
        "name": "PDU",
        "value": 3.2,
        "target": 5,
        "variation": -12.4,
        "status": "critical"
      }
    ]
  }'
```

## Endpoints disponíveis

- `GET /health`
- `GET /version`
- `POST /auth/login`
- `POST /auth/register`
- `GET /auth/me`
- `GET /users`
- `GET /users/me`
- `GET /dashboard/summary`
- `GET /dashboard/timeseries`
- `GET /dashboard/rankings`
- `GET /dashboard/filters`
- `GET /alerts`
- `GET /history`
- `GET /indicator-sources`
- `GET /indicator-sources/:id`
- `POST /insights/summary`
- `POST /insights/explain-kpi`
- `POST /insights/recommend-actions`

## Próximos passos

- Criar migrations reais e seed inicial.
- Implementar upload controlado de `.xlsx` e `.xlsb`.
- Implementar parser e mappers das planilhas PAP Premium e Produtividade PAP Massivos.
- Persistir métricas, erros de importação, alertas e histórico no PostgreSQL.
- Alinhar contratos finais com o `Flux-Front`.
- Definir quando o serviço de IA será acionado e qual será o contrato do provedor.
