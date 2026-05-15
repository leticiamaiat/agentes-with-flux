import type { FastifyReply, FastifyRequest } from "fastify";
import { alertsQuerySchema } from "./alerts.schemas.js";
import * as alertsService from "./alerts.service.js";

export async function list(request: FastifyRequest, reply: FastifyReply) {
  const query = alertsQuerySchema.parse(request.query);
  return reply.send(await alertsService.listAlerts(query));
}
