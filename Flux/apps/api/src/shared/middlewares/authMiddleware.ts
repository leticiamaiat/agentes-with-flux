import type { FastifyRequest, FastifyReply } from "fastify";
import { AppError } from "../errors/AppError.js";

declare module "fastify" {
  interface FastifyRequest {
    user: {
      id: string;
    };
  }
}

export async function authMiddleware(request: FastifyRequest, reply: FastifyReply) {
  const userId = request.headers["x-user-id"] as string;

  if (!userId) {
    throw new AppError("Unauthorized", 401, "UNAUTHORIZED");
  }

  request.user = { id: userId };
}
