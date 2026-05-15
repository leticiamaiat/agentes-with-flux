import type { FastifyReply, FastifyRequest } from "fastify";
import { historyQuerySchema } from "./history.schemas.js";
import * as historyService from "./history.service.js";

export async function list(request: FastifyRequest, reply: FastifyReply) {
  const query = historyQuerySchema.parse(request.query);
  return reply.send(await historyService.listHistory(query));
}
