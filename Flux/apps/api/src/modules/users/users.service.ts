export async function getMockUsers() {
  return {
    items: [
      {
        id: "user-1",
        name: "Usuário Claro Indicadores",
        email: "admin@claro.local",
        role: "ADMIN",
        createdAt: "2025-06-01T10:00:00.000Z"
      }
    ]
  };
}
