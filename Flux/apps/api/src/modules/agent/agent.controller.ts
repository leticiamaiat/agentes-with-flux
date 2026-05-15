import type { FastifyReply, FastifyRequest } from "fastify";
import {
  createSessionSchema,
  sendMessageSchema,
  addFeedbackSchema,
  listSessionsQuerySchema,
} from "./agent.schemas.js";
import * as agentService from "./agent.service.js";

export async function createSession(request: FastifyRequest, reply: FastifyReply) {
  const data = createSessionSchema.parse(request.body);
  const session = await agentService.createSession(request.server.prisma, request.user.id, data);
  return reply.status(201).send(session);
}

export async function listSessions(request: FastifyRequest, reply: FastifyReply) {
  const query = listSessionsQuerySchema.parse(request.query);
  const result = await agentService.listSessions(request.server.prisma, request.user.id, query);
  return reply.send(result);
}

export async function getSession(request: FastifyRequest, reply: FastifyReply) {
  const { sessionId } = request.params as { sessionId: string };
  const session = await agentService.getSession(request.server.prisma, request.user.id, sessionId);
  return reply.send(session);
}

export async function sendMessage(request: FastifyRequest, reply: FastifyReply) {
  const { sessionId } = request.params as { sessionId: string };
  const data = sendMessageSchema.parse(request.body);
  const result = await agentService.sendMessage(
    request.server.prisma,
    request.user.id,
    sessionId,
    data
  );
  return reply.status(201).send(result);
}

export async function addFeedback(request: FastifyRequest, reply: FastifyReply) {
  const data = addFeedbackSchema.parse(request.body);
  const feedback = await agentService.addFeedback(request.server.prisma, request.user.id, data);
  return reply.status(201).send(feedback);
}

export async function closeSession(request: FastifyRequest, reply: FastifyReply) {
  const { sessionId } = request.params as { sessionId: string };
  const session = await agentService.closeSession(request.server.prisma, request.user.id, sessionId);
  return reply.send(session);
}
