import { z } from "zod";

export const indicatorSourceIdSchema = z.object({
  id: z.string().min(1)
});

export const indicatorSourcesQuerySchema = z.object({
  status: z
    .enum(["PENDING", "PROCESSING", "PROCESSED", "FAILED"])
    .optional(),
  sourceType: z
    .enum(["PAP_PREMIUM", "PRODUTIVIDADE_PAP_MASSIVOS", "UNKNOWN"])
    .optional(),
  period: z.string().optional()
});

export type IndicatorSourcesQuery = z.infer<typeof indicatorSourcesQuerySchema>;
