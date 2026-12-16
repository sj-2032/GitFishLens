import os
import httpx
import base64
from urllib.parse import quote


class GitHubService:

    def __init__(self):
        self.base_url = "https://api.github.com"
        self.timeout = 15
        self.headers = {"Accept": "application/vnd.github+json"}

        # A token raises GitHub's limit from 60 to 5000 requests per hour
        token = os.getenv("GITHUB_TOKEN")
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    async def get_repository(self, owner: str, repo: str):
        """
        Fetch repository metadata from GitHub.
        """

        url = f"{self.base_url}/repos/{owner}/{repo}"

        async with httpx.AsyncClient(timeout=self.timeout, headers=self.headers, follow_redirects=True) as client:
            response = await client.get(url)

        response.raise_for_status()

        return response.json()

    async def get_repository_tree(self, owner: str, repo: str):
        """
        Fetch the complete recursive repository tree.
        """

        repo_data = await self.get_repository(owner, repo)

        branch = repo_data["default_branch"]

        branch_url = (
            f"{self.base_url}/repos/{owner}/{repo}/branches/{branch}"
        )

        async with httpx.AsyncClient(timeout=self.timeout, headers=self.headers, follow_redirects=True) as client:
            branch_response = await client.get(branch_url)

        branch_response.raise_for_status()

        branch_data = branch_response.json()

        # Step 3: Extract tree SHA
        tree_sha = branch_data["commit"]["commit"]["tree"]["sha"]

        # Step 4: Fetch recursive tree
        tree_url = (
            f"{self.base_url}/repos/{owner}/{repo}/git/trees/{tree_sha}"
        )

        async with httpx.AsyncClient(timeout=self.timeout, headers=self.headers, follow_redirects=True) as client:
            tree_response = await client.get(
                tree_url,
                params={"recursive": "1"}
            )

        tree_response.raise_for_status()

        return {
            "repository": repo_data["full_name"],
            "branch": branch,
            **tree_response.json()
        }

    async def get_file_content(self, owner: str, repo: str, path: str):
        """
        Fetch and decode an individual file from a GitHub repository.
        """

        # Without "ref", GitHub uses the default branch, so no extra
        # metadata request is needed for every file
        encoded_path = quote(path, safe="/")

        file_url = (
            f"{self.base_url}/repos/{owner}/{repo}"
            f"/contents/{encoded_path}"
        )

        async with httpx.AsyncClient(timeout=self.timeout, headers=self.headers, follow_redirects=True) as client:
            response = await client.get(file_url)

        response.raise_for_status()

        file_data = response.json()

   
        if file_data.get("type") != "file":
            raise ValueError("The requested path is not a file")

        if file_data.get("encoding") != "base64" or file_data.get("content") is None:
            raise ValueError("File content unavailable through GitHub API")

        content = base64.b64decode(
            file_data["content"]
        ).decode("utf-8")

        return {
            "repository": f"{owner}/{repo}",
            "file_name": file_data["name"],
            "path": file_data["path"],
            "content": content
        }

    async def get_source_files(self, owner: str, repo: str):
        """
        Extract supported source files from the repository tree.
        """

        tree_data = await self.get_repository_tree(owner, repo)

        source_extensions = (
            ".py", ".js", ".jsx", ".ts", ".tsx",
            ".java", ".cpp", ".c", ".h", ".hpp",
            ".go", ".rs", ".php", ".rb"
        )

        ignored_dirs = {
            "node_modules",
            "venv",
            "__pycache__",
            ".git",
            "dist",
            "build"
        }

        source_files = []

        for item in tree_data["tree"]:

            if item["type"] != "blob":
                continue

            path = item["path"]

            if not path.endswith(source_extensions):
                continue

            parts = path.split("/")

            if any(folder in ignored_dirs for folder in parts[:-1]):
                continue

            source_files.append(path)

        return {
            "repository": tree_data["repository"],
            "branch": tree_data["branch"],
            "total_items": len(tree_data["tree"]),
            "total_source_files": len(source_files),
            "truncated": tree_data["truncated"],
            "source_files": source_files,
            "tree": tree_data["tree"]
        }
    async def get_all_source_contents(self, owner: str, repo: str):

        source_data = await self.get_source_files(owner, repo)

        files = {}

        for path in source_data["source_files"]:

            # Only fetch Python files for our current analyzer
            if not path.endswith(".py"):
                continue

            try:
                file_data = await self.get_file_content(
                    owner, repo, path
                )

                files[path] = file_data["content"]

            except ValueError:
                continue

        return {
            "repository": source_data["repository"],
            "branch": source_data["branch"],
            "files": files
        }