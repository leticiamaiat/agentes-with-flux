import type {
  ExplainKpiInput,
  InsightSummaryInput,
  RecommendActionsInput
} from "./insights.schemas.js";

export async function summarize(_input: InsightSummaryInput) {
  return {
    executiveSummary:
      "O período selecionado apresenta queda de performance em PDU e atingimento abaixo do esperado.",
    mainFindings: [
      "PDU abaixo da meta.",
      "Queda relevante frente ao período anterior."
    ],
    recommendedActions: [
      "Verificar HC ativo.",
      "Comparar performance por parceiro.",
      "Avaliar necessidade de diagnóstico."
    ],
    shouldStartDiagnostic: true
  };
}

export async function explainKpi(input: ExplainKpiInput) {
  return {
    metricName: input.metricName,
    explanation:
      "Este KPI está sendo comparado contra a meta cadastrada e o desempenho histórico do período.",
    possibleDrivers: [
      "Variação de produtividade por parceiro.",
      "Mudança no mix de canais.",
      "Volume menor de vendedores ativos."
    ]
  };
}

export async function recommendActions(_input: RecommendActionsInput) {
  return {
    actions: [
      "Priorizar parceiros com atingimento abaixo de 80%.",
      "Revisar agências com baixa conversão.",
      "Criar recorte por regional antes de iniciar diagnóstico."
    ],
    shouldStartDiagnostic: true
  };
}
