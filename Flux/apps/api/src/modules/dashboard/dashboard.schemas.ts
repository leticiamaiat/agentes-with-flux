import { z } from "zod";

export const dashboardQuerySchema = z.object({
  period: z.string().optional(),
  regional: z.string().optional(),
  partner: z.string().optional(),
  metricName: z.string().optional()
});

export type DashboardQuery = z.infer<typeof dashboardQuerySchema>;
