import type { FastifyInstance } from "fastify";
import * as alertsController from "./alerts.controller.js";

export async function alertsRoutes(app: FastifyInstance) {
  app.get("/", alertsController.list);
}
