import { z } from "zod";

export const createSessionSchema = z.object({
  channel: z.enum(["PAP", "EMPRESAS", "DIAGNOSTICO"]),
  title: z.string().optional(),
});

export const sendMessageSchema = z.object({
  content: z.string().min(1),
  role: z.enum(["USER", "ASSISTANT", "SYSTEM"]).optional().default("USER"),
});

export const addFeedbackSchema = z.object({
  sessionId: z.string(),
  messageId: z.string().optional(),
  rating: z.enum(["LIKE", "DISLIKE"]),
  comment: z.string().optional(),
});

export const listSessionsQuerySchema = z.object({
  channel: z.enum(["PAP", "EMPRESAS", "DIAGNOSTICO"]).optional(),
  limit: z.coerce.number().int().min(1).max(100).default(50),
  offset: z.coerce.number().int().min(0).default(0),
});

export type CreateSessionInput = z.infer<typeof createSessionSchema>;
export type SendMessageInput = z.infer<typeof sendMessageSchema>;
export type AddFeedbackInput = z.infer<typeof addFeedbackSchema>;
export type ListSessionsQuery = z.infer<typeof listSessionsQuerySchema>;
