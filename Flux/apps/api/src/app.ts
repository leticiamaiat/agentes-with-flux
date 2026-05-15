import Fastify from "fastify";
import { ZodError } from "zod";
import { env } from "./config/env.js";
import { registerCors } from "./plugins/cors.js";
import { registerPrisma } from "./plugins/prisma.js";
import { AppError } from "./shared/errors/AppError.js";
import { healthRoutes } from "./modules/health/health.routes.js";
import { authRoutes } from "./modules/auth/auth.routes.js";
import { usersRoutes } from "./modules/users/users.routes.js";
import { dashboardRoutes } from "./modules/dashboard/dashboard.routes.js";
import { alertsRoutes } from "./modules/alerts/alerts.routes.js";
import { historyRoutes } from "./modules/history/history.routes.js";
import { insightsRoutes } from "./modules/insights/insights.routes.js";
import { indicatorSourcesRoutes } from "./modules/indicator-sources/indicatorSources.routes.js";
import { agentRoutes } from "./modules/agent/agent.routes.js";

export async function buildApp() {
  const app = Fastify({
    logger: {
      level: env.NODE_ENV === "production" ? "info" : "debug"
    }
  });

  await registerCors(app);
  await registerPrisma(app);

  app.setErrorHandler((error, _request, reply) => {
    if (error instanceof ZodError) {
      return reply.status(400).send({
        error: "ValidationError",
        message: "Invalid request payload",
        issues: error.issues
      });
    }

    if (error instanceof AppError) {
      return reply.status(error.statusCode).send({
        error: error.code,
        message: error.message
      });
    }

    app.log.error(error);

    return reply.status(500).send({
      error: "INTERNAL_SERVER_ERROR",
      message: "Unexpected server error"
    });
  });

  await app.register(healthRoutes);
  await app.register(authRoutes, { prefix: "/auth" });
  await app.register(usersRoutes, { prefix: "/users" });
  await app.register(dashboardRoutes, { prefix: "/dashboard" });
  await app.register(alertsRoutes, { prefix: "/alerts" });
  await app.register(historyRoutes, { prefix: "/history" });
  await app.register(insightsRoutes, { prefix: "/insights" });
  await app.register(indicatorSourcesRoutes, { prefix: "/indicator-sources" });
  await app.register(agentRoutes, { prefix: "/agent" });

  return app;
}
