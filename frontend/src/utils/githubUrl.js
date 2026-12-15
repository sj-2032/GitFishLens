/**
 * Parses and validates a GitHub repository URL.
 * Mirrors backend/app/main.py `parse_github_url` rules.
 *
 * @param {string} rawUrl
 * @returns {{ owner: string, repo: string, normalizedUrl: string } | null}
 */
export function parseGitHubUrl(rawUrl) {
  if (!rawUrl || typeof rawUrl !== "string") return null;
  const trimmed = rawUrl.trim();
  if (!trimmed) return null;

  let parsed;
  try {
    parsed = new URL(trimmed);
  } catch {
    return null;
  }

  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    return null;
  }

  if (parsed.hostname !== "github.com" && parsed.hostname !== "www.github.com") {
    return null;
  }

  const parts = parsed.pathname.replace(/^\/+|\/+$/g, "").split("/");
  if (parts.length !== 2) return null;

  const owner = parts[0];
  let repo = parts[1];
  if (repo.endsWith(".git")) {
    repo = repo.slice(0, -4);
  }

  if (!owner || !repo) return null;

  return {
    owner,
    repo,
    normalizedUrl: `https://github.com/${owner}/${repo}`,
  };
}

export function buildGitHubUrl(owner, repo) {
  return `https://github.com/${owner}/${repo}`;
}
