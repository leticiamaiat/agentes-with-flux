import { AppError } from "../../shared/errors/AppError.js";
import type { IndicatorSourcesQuery } from "./indicatorSources.schemas.js";

const indicatorSources = [
  {
    id: "source-1",
    filename: "produtividade-pap-massivos-jun25.xlsb",
    originalName: "Produtividade PAP Massivos v1 - Fechamento - Jun25.xlsb",
    sourceType: "PRODUTIVIDADE_PAP_MASSIVOS",
    period: "2025-06",
    status: "PROCESSED",
    uploadedById: "user-1",
    rowsImported: 1842,
    errorsCount: 3,
    createdAt: "2025-06-30T18:20:00.000Z",
    processedAt: "2025-06-30T18:22:00.000Z"
  },
  {
    id: "source-2",
    filename: "pap-premium-jun25.xlsx",
    originalName: "PAP Premium - Jun25.xlsx",
    sourceType: "PAP_PREMIUM",
    period: "2025-06",
    status: "PENDING",
    uploadedById: "user-1",
    rowsImported: 0,
    errorsCount: 0,
    createdAt: "2025-06-30T19:10:00.000Z",
    processedAt: null
  }
];

export async function listIndicatorSources(query: IndicatorSourcesQuery) {
  return {
    items: indicatorSources.filter((source) => {
      const matchesStatus = !query.status || source.status === query.status;
      const matchesType = !query.sourceType || source.sourceType === query.sourceType;
      const matchesPeriod = !query.period || source.period === query.period;
      return matchesStatus && matchesType && matchesPeriod;
    })
  };
}

export async function getIndicatorSourceById(id: string) {
  const source = indicatorSources.find((item) => item.id === id);

  if (!source) {
    throw new AppError("Indicator source not found", 404, "INDICATOR_SOURCE_NOT_FOUND");
  }

  return source;
}
