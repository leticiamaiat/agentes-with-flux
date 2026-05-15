import { z } from "zod";

export const alertsQuerySchema = z.object({
  period: z.string().optional(),
  severity: z.enum(["info", "warning", "critical"]).optional(),
  read: z.coerce.boolean().optional()
});

export type AlertsQuery = z.infer<typeof alertsQuerySchema>;
