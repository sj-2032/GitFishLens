import { apiClient } from "./apiClient";

export async function checkHealth({ signal } = {}) {
  const { data } = await apiClient.get("/health", { signal });
  return data;
}
