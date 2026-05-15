import type { FastifyReply, FastifyRequest } from "fastify";
import { dashboardQuerySchema } from "./dashboard.schemas.js";
import * as dashboardService from "./dashboard.service.js";

export async function summary(request: FastifyRequest, reply: FastifyReply) {
  const query = dashboardQuerySchema.parse(request.query);
  return reply.send(await dashboardService.getSummary(query));
}

export async function timeseries(request: FastifyRequest, reply: FastifyReply) {
  const query = dashboardQuerySchema.parse(request.query);
  return reply.send(await dashboardService.getTimeseries(query));
}

export async function rankings(request: FastifyRequest, reply: FastifyReply) {
  const query = dashboardQuerySchema.parse(request.query);
  return reply.send(await dashboardService.getRankings(query));
}

export async function filters(_request: FastifyRequest, reply: FastifyReply) {
  return reply.send(await dashboardService.getFilters());
}
