import type { FastifyInstance } from "fastify";
import * as insightsController from "./insights.controller.js";

export async function insightsRoutes(app: FastifyInstance) {
  app.post("/summary", insightsController.summary);
  app.post("/explain-kpi", insightsController.explainKpi);
  app.post("/recommend-actions", insightsController.recommendActions);
}
