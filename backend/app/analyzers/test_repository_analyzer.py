
import os
import tempfile

from repository_analyzer import RepositoryAnalyzer


def test_repository_analyzer():

    with tempfile.TemporaryDirectory() as repo:

        os.makedirs(os.path.join(repo, "backend", "routes"))
        os.makedirs(os.path.join(repo, "frontend"))

        files = [
            "README.md",
            "requirements.txt",
            "backend/main.py",
            "backend/database.py",
            "backend/routes/users.py",
            "frontend/App.jsx",
            "frontend/style.css"
        ]

        for file in files:
            path = os.path.join(repo, file)

            with open(path, "w", encoding="utf-8") as f:
                f.write("# test")

        analyzer = RepositoryAnalyzer(repo)
        result = analyzer.analyze()

        assert result["total_files"] == 7
        assert result["total_directories"] == 3

        assert result["file_types"][".py"] == 3
        assert result["file_types"][".jsx"] == 1
        assert result["file_types"][".css"] == 1

        assert len(result["directory_tree"]) == 4

        print("All tests passed!")


if __name__ == "__main__":
    test_repository_analyzer()

    # // ISKO TEST KRNE KE LIYE BANAYA HAI REPOANALYSER KO
