import type { LoginInput, RegisterInput } from "./auth.schemas.js";

const demoUser = {
  id: "user-1",
  name: "Usuário Claro Indicadores",
  email: "admin@claro.local",
  role: "ADMIN",
  createdAt: "2025-06-01T10:00:00.000Z"
};

export async function login(input: LoginInput) {
  return {
    token: "mock-jwt-token",
    expiresIn: "1d",
    user: {
      ...demoUser,
      email: input.email
    }
  };
}

export async function register(input: RegisterInput) {
  return {
    token: "mock-jwt-token",
    expiresIn: "1d",
    user: {
      ...demoUser,
      id: "user-2",
      name: input.name,
      email: input.email,
      role: "USER"
    }
  };
}

export async function getCurrentUser() {
  return demoUser;
}
