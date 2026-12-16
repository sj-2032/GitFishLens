
import os
from collections import Counter


class RepositoryAnalyzer:

    def __init__(self, repo_path):
        self.repo_path = repo_path

    def analyze(self):

        if not os.path.isdir(self.repo_path):
            raise ValueError("Invalid repository path")

        total_files = 0
        total_directories = 0
        extensions = Counter()
        directory_tree = []

        for root, dirs, files in os.walk(self.repo_path):

            # Ignore common unnecessary directories
            dirs[:] = [
                d for d in dirs
                if d not in {
                    ".git", "node_modules", "__pycache__",
                    ".venv", "venv"
                }
            ]


            relative_path = os.path.relpath(
                root, self.repo_path
            )

            directory_tree.append({
                "directory": relative_path,
                "files": files,
                "subdirectories": dirs
            })

            total_directories += len(dirs)

            for file in files:
                total_files += 1

                _, extension = os.path.splitext(file)

                if extension:
                    extensions[extension.lower()] += 1
                else:
                    extensions["no_extension"] += 1

        return {
            "total_files": total_files,
            "total_directories": total_directories,
            "file_types": dict(extensions),
            "directory_tree": directory_tree
        }

