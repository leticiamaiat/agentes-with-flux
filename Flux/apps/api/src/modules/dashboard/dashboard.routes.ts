import type { FastifyInstance } from "fastify";
import * as dashboardController from "./dashboard.controller.js";

export async function dashboardRoutes(app: FastifyInstance) {
  app.get("/summary", dashboardController.summary);
  app.get("/timeseries", dashboardController.timeseries);
  app.get("/rankings", dashboardController.rankings);
  app.get("/filters", dashboardController.filters);
}
