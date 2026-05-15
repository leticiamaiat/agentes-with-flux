import { apiRequest } from "./apiClient";
import { mockFolders, mockHistory } from "../mock/history";

export async function getHistory() {
  try {
    return await apiRequest("/history");
  } catch {
    return {
      folders: mockFolders,
      history: mockHistory,
    };
  }
}
