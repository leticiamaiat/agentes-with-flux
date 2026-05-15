import type { AlertsQuery } from "./alerts.schemas.js";

const alerts = [
  {
    id: "alert-1",
    severity: "critical",
    title: "PDU abaixo da meta",
    description: "A Regional RJ está 36% abaixo da meta de PDU.",
    metricName: "PDU",
    period: "2025-06",
    read: false
  },
  {
    id: "alert-2",
    severity: "warning",
    title: "Queda em venda bruta",
    description: "Parceiro B apresentou queda relevante frente ao mês anterior.",
    metricName: "Venda Bruta",
    period: "2025-06",
    read: false
  }
];

export async function listAlerts(query: AlertsQuery) {
  return {
    items: alerts.filter((alert) => {
      const matchesPeriod = !query.period || alert.period === query.period;
      const matchesSeverity = !query.severity || alert.severity === query.severity;
      const matchesRead = query.read === undefined || alert.read === query.read;
      return matchesPeriod && matchesSeverity && matchesRead;
    })
  };
}
