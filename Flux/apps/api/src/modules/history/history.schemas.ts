import { z } from "zod";

export const historyQuerySchema = z.object({
  type: z.string().optional(),
  limit: z.coerce.number().int().positive().max(100).default(20)
});

export type HistoryQuery = z.infer<typeof historyQuerySchema>;
