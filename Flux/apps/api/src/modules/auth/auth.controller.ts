import type { FastifyReply, FastifyRequest } from "fastify";
import { loginSchema, registerSchema } from "./auth.schemas.js";
import * as authService from "./auth.service.js";

export async function login(request: FastifyRequest, reply: FastifyReply) {
  const input = loginSchema.parse(request.body);
  const result = await authService.login(input);
  return reply.send(result);
}

export async function register(request: FastifyRequest, reply: FastifyReply) {
  const input = registerSchema.parse(request.body);
  const result = await authService.register(input);
  return reply.status(201).send(result);
}

export async function me(_request: FastifyRequest, reply: FastifyReply) {
  const user = await authService.getCurrentUser();
  return reply.send({ user });
}
