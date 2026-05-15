import type { FastifyReply, FastifyRequest } from "fastify";
import {
  indicatorSourceIdSchema,
  indicatorSourcesQuerySchema
} from "./indicatorSources.schemas.js";
import * as indicatorSourcesService from "./indicatorSources.service.js";

export async function list(request: FastifyRequest, reply: FastifyReply) {
  const query = indicatorSourcesQuerySchema.parse(request.query);
  return reply.send(await indicatorSourcesService.listIndicatorSources(query));
}

export async function getById(request: FastifyRequest, reply: FastifyReply) {
  const { id } = indicatorSourceIdSchema.parse(request.params);
  return reply.send(await indicatorSourcesService.getIndicatorSourceById(id));
}
