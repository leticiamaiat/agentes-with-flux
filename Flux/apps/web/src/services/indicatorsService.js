import { apiRequest } from "./apiClient";
import { getPostById, mockPosts } from "../mock/posts";

export async function getIndicators() {
  try {
    return await apiRequest("/indicators");
  } catch {
    return mockPosts;
  }
}

export async function getIndicatorById(id) {
  try {
    return await apiRequest(`/indicators/${id}`);
  } catch {
    return getPostById(id);
  }
}
