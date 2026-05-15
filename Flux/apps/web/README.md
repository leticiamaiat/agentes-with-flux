# IVIBE-FLUX

Front React/Vite demonstrativo usado como base inicial para a frente Claro Indicadores na POC.

## Requisitos

- Node.js compatível com Vite 8
- npm

## Instalação

```bash
npm install
```

## Configuração de ambiente

Copie o arquivo de exemplo e ajuste a URL da API POC quando ela existir:

```bash
cp .env.example .env
```

Variável disponível:

```env
VITE_API_BASE_URL=http://localhost:3000/api
```

Se `VITE_API_BASE_URL` não estiver configurada, ou se a API retornar erro, os services usam fallback mockado para preservar a demo.

## Desenvolvimento

```bash
npm run dev
```

## Build

```bash
npm run build
```

## Lint

```bash
npm run lint
```

## Integração com backend

A camada inicial de integração fica em `src/services`:

- `apiClient.js`: cliente HTTP baseado em `fetch` e `VITE_API_BASE_URL`
- `authService.js`: autenticação, cadastro e recuperação de senha
- `dashboardService.js`: dados do dashboard
- `indicatorsService.js`: conteúdos/indicadores
- `notificationsService.js`: notificações
- `historyService.js`: histórico e pastas

Os endpoints ainda são contratos POC e podem ser ajustados quando a API Claro Indicadores for criada em um backend separado.
