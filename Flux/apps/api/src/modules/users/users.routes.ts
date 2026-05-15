import type { FastifyInstance } from "fastify";
import { getMockUsers } from "./users.service.js";

export async function usersRoutes(app: FastifyInstance) {
  app.get("/", async () => getMockUsers());

  app.get("/me", async () => ({
    user: {
      id: "user-1",
      name: "Usuário Claro Indicadores",
      email: "admin@claro.local",
      role: "ADMIN"
    }
  }));
}
