import type { FastifyInstance } from "fastify";
import * as indicatorSourcesController from "./indicatorSources.controller.js";

export async function indicatorSourcesRoutes(app: FastifyInstance) {
  app.get("/", indicatorSourcesController.list);
  app.get("/:id", indicatorSourcesController.getById);
}
