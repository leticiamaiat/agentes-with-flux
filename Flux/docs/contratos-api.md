# Contratos da API

Base local padrão: `http://localhost:3333`

## Endpoints atuais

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

## GET /health

```json
{
  "status": "ok",
  "service": "claro-indicadores-api",
  "timestamp": "2026-05-11T12:00:00.000Z"
}
```

## GET /dashboard/summary

```json
{
  "period": "2025-06",
  "cards": [
    {
      "key": "gross_sales",
      "label": "Venda Bruta",
      "value": 1234,
      "variation": 12.5,
      "status": "positive"
    },
    {
      "key": "pdu",
      "label": "PDU",
      "value": 4.8,
      "variation": -3.2,
      "status": "warning"
    }
  ]
}
```

## GET /alerts

```json
{
  "items": [
    {
      "id": "alert-1",
      "severity": "critical",
      "title": "PDU abaixo da meta",
      "description": "A Regional RJ está 36% abaixo da meta de PDU.",
      "metricName": "PDU",
      "period": "2025-06",
      "read": false
    }
  ]
}
```

## GET /history

```json
{
  "items": [
    {
      "id": "history-1",
      "type": "UPLOAD",
      "title": "Planilha de indicadores importada",
      "createdAt": "2025-06-30T18:20:00.000Z",
      "metadata": {
        "filename": "Produtividade PAP Massivos v1 - Fechamento - Jun25.xlsb"
      }
    }
  ]
}
```

## POST /insights/summary

Request:

```json
{
  "period": "2025-06",
  "filters": {
    "regional": "RJ",
    "partner": "Parceiro X"
  },
  "metrics": [
    {
      "name": "PDU",
      "value": 3.2,
      "target": 5,
      "variation": -12.4,
      "status": "critical"
    }
  ]
}
```

Response:

```json
{
  "executiveSummary": "O período selecionado apresenta queda de performance em PDU e atingimento abaixo do esperado.",
  "mainFindings": [
    "PDU abaixo da meta.",
    "Queda relevante frente ao período anterior."
  ],
  "recommendedActions": [
    "Verificar HC ativo.",
    "Comparar performance por parceiro.",
    "Avaliar necessidade de diagnóstico."
  ],
  "shouldStartDiagnostic": true
}
```
