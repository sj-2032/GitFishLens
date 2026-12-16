import httpx
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.services.github_service import GitHubService
from app.analyzers.codebase_analyzer import CodebaseAnalyzer


app = FastAPI(title="RepoMind API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

github_service = GitHubService()


def parse_github_url(url: str):

    url = url.strip()

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ["http", "https"]:
        return None

    if parsed_url.netloc not in ["github.com", "www.github.com"]:
        return None

    parts = parsed_url.path.strip("/").split("/")

    if len(parts) != 2:
        return None

    owner, repo = parts

    if repo.endswith(".git"):
        repo = repo[:-4]

    if not owner or not repo:
        return None

    return {
        "owner": owner,
        "repo": repo
    }

def handle_github_error(error: Exception):

    if isinstance(error, httpx.HTTPStatusError):

        status = error.response.status_code

        if status == 404:
            raise HTTPException(
                status_code=404,
                detail="Repository or requested resource not found"
            )

        if status == 403:
            raise HTTPException(
                status_code=403,
                detail="GitHub API rate limit exceeded or access denied"
            )

        raise HTTPException(
            status_code=502,
            detail="GitHub API request failed"
        )

    if isinstance(error, httpx.TimeoutException):
        raise HTTPException(
            status_code=504,
            detail="GitHub API request timed out"
        )

    if isinstance(error, httpx.RequestError):
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to GitHub"
        )

    if isinstance(error, ValueError):
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    raise HTTPException(
        status_code=500,
        detail="Internal server error"
    )


@app.get("/")
def home():

    return {
        "message": "RepoMind API is running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.get("/hello")
def hello():

    return {
        "message": "Hello from RepoMind API!"
    }


@app.get("/users/{user_id}")
def get_user(user_id: int):

    return {
        "user_id": user_id,
        "message": "User Found"
    }


@app.get("/search")
def search(keyword: str):

    return {
        "keyword": keyword,
        "message": "Search request received"
    }

@app.get("/repo_info")
async def repo_info(url: str):

    result = parse_github_url(url)

    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL"
        )

    owner = result["owner"]
    repo = result["repo"]

    try:

        data = await github_service.get_repository(
            owner,
            repo
        )

    except (httpx.HTTPError, ValueError) as error:
        handle_github_error(error)

    return {
        "name": data["name"],
        "full_name": data["full_name"],
        "description": data.get("description") or "No description provided",
        "html_url": data["html_url"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "language": data.get("language") or "Unknown",
        "default_branch": data["default_branch"],
        "created_at": data["created_at"],
        "updated_at": data["updated_at"]
    }


@app.get("/repo_tree")
async def repo_tree(url: str):

    result = parse_github_url(url)


    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL"
        )

    owner = result["owner"]
    repo = result["repo"]

    try:

        tree_data = await github_service.get_source_files(
            owner,
            repo
        )

        return tree_data

    except (httpx.HTTPError, ValueError) as error:
        handle_github_error(error)

@app.get("/repo_file")
async def repo_file(url: str, path: str):

    result = parse_github_url(url)

    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL"
        )

    owner = result["owner"]
    repo = result["repo"]

    try:
        file_data = await github_service.get_file_content(
            owner,
            repo,
            path
        )
        return file_data
    except (httpx.HTTPError, ValueError) as error:
        handle_github_error(error)

@app.get("/analyze_repo")
async def analyze_repo(url: str):

    result =parse_github_url(url)

    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL"
        )

    owner=result["owner"]
    repo=result["repo"]

    try:

        source_data=await github_service.get_source_files(owner, repo)

        python_files=[
            path for path in source_data["source_files"]
            if path.endswith(".py")
        ]

        files = {}

        for path in python_files:
            try:
                file_data = await github_service.get_file_content(
                    owner, repo, path
                )
            except ValueError:
                # Skip files that can't be decoded instead of failing the whole request
                continue

            files[path] = file_data["content"]
        analyzer = CodebaseAnalyzer(files)
        analysis = analyzer.analyze()

        return {
            "repository": source_data["repository"],
            "branch": source_data["branch"],
            "total_source_files": source_data["total_source_files"],
            "total_python_files": len(python_files),
            "analysis": analysis
        }

    except (httpx.HTTPError, ValueError) as error:
        handle_github_error(error)