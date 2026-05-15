import { apiRequest } from "./apiClient";
import { dashboardData } from "../mock/dashboard";

export async function getDashboard() {
  try {
    return await apiRequest("/dashboard");
  } catch {
    return dashboardData;
  }
}
