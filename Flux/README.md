# Flux

Monorepo da POC Flux/Claro Indicadores.

## Apps

- `apps/web`: front demonstrativo React/Vite do Claro Indicadores.
- `apps/api`: backend POC Node.js/TypeScript/Fastify/Prisma/PostgreSQL.

## Pré-requisitos

- Node.js `20.19.0` ou superior
- npm
- Docker, opcional para PostgreSQL/API via Compose

## Instalação

Instale as dependências a partir da raiz:

```bash
npm install
```

## Desenvolvimento

Front:

```bash
npm run dev:web
```

API:

```bash
npm run dev:api
```

## Build

```bash
npm run build:web
npm run build:api
```

## Lint

```bash
npm run lint:web
npm run lint:api
```

## Prisma

```bash
npm run prisma:generate
npm run prisma:migrate
npm run prisma:studio
```

## Docker Compose

O Compose da raiz sobe Postgres e API. O front ainda não é dockerizado nesta etapa.

```bash
docker compose up --build
```

Serviços:

- API: `http://localhost:3333`
- Postgres: `localhost:5432`

## Variáveis de ambiente

Cada app mantém seu próprio `.env.example`:

- `apps/web/.env.example`
- `apps/api/.env.example`

Crie `.env` local dentro do app correspondente quando necessário. Arquivos `.env` reais são ignorados pelo Git.

## Documentação

- `docs/arquitetura.md`
- `docs/contratos-api.md`
