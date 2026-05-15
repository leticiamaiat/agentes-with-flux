import { apiRequest } from "./apiClient";
import { mockUsers } from "../mock/users";

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function sanitizeUser(user) {
  if (!user) return null;
  const safeUser = { ...user };
  delete safeUser.password;
  return safeUser;
}

export async function login(email, password) {
  try {
    return await apiRequest("/auth/login", {
      method: "POST",
      body: { email, password },
    });
  } catch {
    await delay(800);
    const found = mockUsers.find(
      (user) => user.email === email && user.password === password
    );

    if (!found) {
      return { success: false, error: "E-mail ou senha incorretos." };
    }

    return { success: true, user: sanitizeUser(found) };
  }
}

export async function register(name, email, password, extra = {}) {
  try {
    return await apiRequest("/auth/register", {
      method: "POST",
      body: { name, email, password, ...extra },
    });
  } catch {
    await delay(800);
    const exists = mockUsers.some((user) => user.email === email);

    if (exists) {
      return { success: false, error: "E-mail já cadastrado." };
    }

    const newUser = {
      id: String(mockUsers.length + 1),
      name,
      email,
      avatar: `https://api.dicebear.com/9.x/avataaars/svg?seed=${name}`,
      role: "user",
      bio: "",
      phone: extra.phone || "",
      company: extra.company || "Reframe Learning",
      createdAt: new Date().toISOString().split("T")[0],
    };

    mockUsers.push({ ...newUser, password });
    return { success: true, user: newUser };
  }
}

export async function forgotPassword(email) {
  try {
    return await apiRequest("/auth/forgot-password", {
      method: "POST",
      body: { email },
    });
  } catch {
    await delay(1000);
    return { success: true };
  }
}

export async function resetPassword(token, password) {
  try {
    return await apiRequest("/auth/reset-password", {
      method: "POST",
      body: { token, password },
    });
  } catch {
    await delay(800);
    return { success: true };
  }
}
