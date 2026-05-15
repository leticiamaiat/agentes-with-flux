import type { FastifyInstance } from "fastify";
import * as agentController from "./agent.controller.js";
import { authMiddleware } from "../../shared/middlewares/authMiddleware.js";

export async function agentRoutes(app: FastifyInstance) {
  app.addHook("preHandler", authMiddleware);

  app.post("/sessions", agentController.createSession);
  app.get("/sessions", agentController.listSessions);
  app.get("/sessions/:sessionId", agentController.getSession);
  app.post("/sessions/:sessionId/messages", agentController.sendMessage);
  app.post("/sessions/:sessionId/close", agentController.closeSession);
  app.post("/feedback", agentController.addFeedback);
}
