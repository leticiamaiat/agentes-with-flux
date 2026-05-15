import type { FastifyInstance } from "fastify";

export async function healthRoutes(app: FastifyInstance) {
  app.get("/health", async () => ({
    status: "ok",
    service: "claro-indicadores-api",
    timestamp: new Date().toISOString()
  }));

  app.get("/version", async () => ({
    service: "claro-indicadores-api",
    version: "0.1.0"
  }));
}
