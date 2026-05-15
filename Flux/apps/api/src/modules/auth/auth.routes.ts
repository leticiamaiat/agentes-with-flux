import type { FastifyInstance } from "fastify";
import * as authController from "./auth.controller.js";

export async function authRoutes(app: FastifyInstance) {
  app.post("/login", authController.login);
  app.post("/register", authController.register);
  app.get("/me", authController.me);
}
