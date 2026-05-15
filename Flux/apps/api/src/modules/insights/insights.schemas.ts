import { z } from "zod";

export const insightMetricSchema = z.object({
  name: z.string(),
  value: z.number(),
  target: z.number().optional(),
  variation: z.number().optional(),
  status: z.enum(["positive", "warning", "critical"]).optional()
});

export const insightSummarySchema = z.object({
  period: z.string(),
  filters: z.record(z.string(), z.string()).optional().default({}),
  metrics: z.array(insightMetricSchema).default([])
});

export const explainKpiSchema = z.object({
  period: z.string(),
  metricName: z.string(),
  filters: z.record(z.string(), z.string()).optional().default({})
});

export const recommendActionsSchema = z.object({
  period: z.string(),
  context: z.string().optional(),
  metrics: z.array(insightMetricSchema).default([])
});

export type InsightSummaryInput = z.infer<typeof insightSummarySchema>;
export type ExplainKpiInput = z.infer<typeof explainKpiSchema>;
export type RecommendActionsInput = z.infer<typeof recommendActionsSchema>;
