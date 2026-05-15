# Arquitetura

Flux é o monorepo da POC Claro Indicadores. A proposta é manter front e backend no mesmo repositório, com contratos simples entre as camadas e espaço para evoluir a ingestão de indicadores por planilhas.

## Apps

### apps/web

Front demonstrativo em React/Vite. Ele preserva a experiência visual atual e consome dados por uma camada `src/services`, com fallback mockado enquanto a API amadurece.

### apps/api

Backend POC em Node.js, TypeScript, Fastify, Prisma e PostgreSQL. Nesta fase, a API oferece contratos mockados para dashboard, alertas, histórico, fontes de indicadores e insights preparatórios.

## Fluxo previsto

1. O usuário acessa o front em `apps/web`.
2. O front chama a API em `apps/api`.
3. A API valida entradas com Zod e expõe contratos estáveis para a POC.
4. O Prisma já está preparado para persistir usuários, fontes, métricas, erros de importação, alertas e histórico.

## Próximas etapas

- Implementar upload de `.xlsx` e `.xlsb`.
- Implementar parser e mappers reais.
- Persistir dashboard real a partir das métricas importadas.
- Gerar alertas com base nas metas e indicadores.
- Integrar insights com IA quando o contrato estiver estável.
- Avaliar integração com fluxo de Diagnóstico depois da base de indicadores estar confiável.
