import type { HistoryQuery } from "./history.schemas.js";

const historyItems = [
  {
    id: "history-1",
    type: "UPLOAD",
    title: "Planilha de indicadores importada",
    createdAt: "2025-06-30T18:20:00.000Z",
    metadata: {
      filename: "Produtividade PAP Massivos v1 - Fechamento - Jun25.xlsb"
    }
  },
  {
    id: "history-2",
    type: "DASHBOARD_VIEW",
    title: "Dashboard de indicadores consultado",
    createdAt: "2025-06-30T18:30:00.000Z",
    metadata: {
      period: "2025-06",
      regional: "RJ"
    }
  }
];

export async function listHistory(query: HistoryQuery) {
  const filtered = historyItems.filter((item) => !query.type || item.type === query.type);

  return {
    items: filtered.slice(0, query.limit)
  };
}
