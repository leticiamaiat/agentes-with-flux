import type { FastifyReply, FastifyRequest } from "fastify";
import {
  explainKpiSchema,
  insightSummarySchema,
  recommendActionsSchema
} from "./insights.schemas.js";
import * as insightsService from "./insights.service.js";

export async function summary(request: FastifyRequest, reply: FastifyReply) {
  const input = insightSummarySchema.parse(request.body);
  return reply.send(await insightsService.summarize(input));
}

export async function explainKpi(request: FastifyRequest, reply: FastifyReply) {
  const input = explainKpiSchema.parse(request.body);
  return reply.send(await insightsService.explainKpi(input));
}

export async function recommendActions(request: FastifyRequest, reply: FastifyReply) {
  const input = recommendActionsSchema.parse(request.body);
  return reply.send(await insightsService.recommendActions(input));
}
