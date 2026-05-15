import type { FastifyInstance } from "fastify";
import * as historyController from "./history.controller.js";

export async function historyRoutes(app: FastifyInstance) {
  app.get("/", historyController.list);
}
