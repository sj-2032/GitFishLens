from app.analyzers.codebase_analyzer import CodebaseAnalyzer


def test_valid_python_files():

    files = {
        "main.py": """
def hello():
    print("Hello")
""",
        "utils.py": """
class Helper:
    pass
"""
    }

    analyzer = CodebaseAnalyzer(files)
    result = analyzer.analyze()

    assert result["total_files_analyzed"] == 2
    assert result["total_errors"] == 0
    assert len(result["files"]) == 2
    assert len(result["errors"]) == 0


def test_invalid_python_file():

    files = {
        "main.py": "def hello(): pass",
        "utils.py": "class Helper: pass",
        "broken.py": "def hello("
    }

    analyzer = CodebaseAnalyzer(files)
    result = analyzer.analyze()

    assert result["total_files_analyzed"] == 2
    assert result["total_errors"] == 1

    assert len(result["files"]) == 2
    assert len(result["errors"]) == 1

    assert result["errors"][0]["file_path"] == "broken.py"
    assert result["errors"][0]["line"] == 1

def test_non_python_files_are_skipped():

    files = {
        "main.py": "def hello(): pass",
        "README.md": "# My project",
        "package.json": '{"name": "demo"}',
        "index.html": "<h1>Hello</h1>"
    }

    analyzer = CodebaseAnalyzer(files)
    result = analyzer.analyze()

    assert result["total_files_analyzed"] == 1
    assert result["total_errors"] == 0