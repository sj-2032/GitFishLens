import { apiClient } from "./apiClient";

export async function getRepoInfo(url, { signal } = {}) {
  const { data } = await apiClient.get("/repo_info", {
    params: { url },
    signal,
  });
  return data;
}

export async function getRepoTree(url, { signal } = {}) {
  const { data } = await apiClient.get("/repo_tree", {
    params: { url },
    signal,
  });
  return data;
}

export async function getRepoFile(url, path, { signal } = {}) {
  const { data } = await apiClient.get("/repo_file", {
    params: { url, path },
    signal,
  });
  return data;
}
