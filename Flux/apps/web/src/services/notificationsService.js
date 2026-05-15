import { apiRequest } from "./apiClient";
import { mockNotifications } from "../mock/notifications";

export function getInitialNotifications() {
  return [...mockNotifications];
}

export async function getNotifications() {
  try {
    return await apiRequest("/notifications");
  } catch {
    return getInitialNotifications();
  }
}
