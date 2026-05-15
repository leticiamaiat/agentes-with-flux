import type { DashboardQuery } from "./dashboard.schemas.js";

export async function getSummary(query: DashboardQuery) {
  return {
    period: query.period ?? "2025-06",
    cards: [
      {
        key: "gross_sales",
        label: "Venda Bruta",
        value: 1234,
        variation: 12.5,
        status: "positive"
      },
      {
        key: "pdu",
        label: "PDU",
        value: 4.8,
        variation: -3.2,
        status: "warning"
      },
      {
        key: "net_sales",
        label: "Venda Líquida",
        value: 986,
        variation: 8.1,
        status: "positive"
      },
      {
        key: "churn_risk",
        label: "Risco Operacional",
        value: 18,
        variation: 4.6,
        status: "critical"
      }
    ]
  };
}

export async function getTimeseries(query: DashboardQuery) {
  return {
    metricName: query.metricName ?? "PDU",
    items: [
      { period: "2025-03", value: 4.1 },
      { period: "2025-04", value: 4.4 },
      { period: "2025-05", value: 4.6 },
      { period: "2025-06", value: 3.8 }
    ]
  };
}

export async function getRankings(query: DashboardQuery) {
  return {
    dimension: "partner",
    metricName: query.metricName ?? "PDU",
    items: [
      {
        name: "Parceiro A",
        value: 5.1,
        target: 5,
        achievementRate: 102
      },
      {
        name: "Parceiro B",
        value: 3.2,
        target: 5,
        achievementRate: 64
      },
      {
        name: "Parceiro C",
        value: 4.7,
        target: 5,
        achievementRate: 94
      }
    ]
  };
}

export async function getFilters() {
  return {
    periods: ["2025-03", "2025-04", "2025-05", "2025-06"],
    regionals: ["RJ", "SP", "MG", "NE"],
    partners: ["Parceiro A", "Parceiro B", "Parceiro C"],
    agencies: ["Agência Centro", "Agência Norte", "Agência Sul"],
    products: ["Claro Fibra", "Claro TV", "Claro Móvel"],
    metrics: ["PDU", "Venda Bruta", "Venda Líquida", "Atingimento"]
  };
}
