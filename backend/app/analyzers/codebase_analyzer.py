
from .code_analyzer import CodeAnalyzer
from .code_chunker import CodeChunker


class CodebaseAnalyzer:

    def __init__(self, files):
        self.files = files

    def analyze(self):

        results = []
        errors = []
        all_chunks = []

        for file_path, code in self.files.items():

            # Only analyze Python files
            if not file_path.endswith(".py"):
                continue

            try:
                analyzer = CodeAnalyzer(code)

                #Generate chunks for this file
                chunker = CodeChunker(code, file_path)
                chunks = chunker.get_chunks()

                all_chunks.extend(chunks)

                file_result = {
                    "file_path": file_path,
                    "functions": analyzer.get_functions(),
                    "classes": analyzer.get_classes(),
                    "imports": analyzer.get_imports(),
                    "function_sources": analyzer.get_function_source(),
                    "hierarchy": analyzer.get_hierarchy()
                }

                results.append(file_result)

            except SyntaxError as e:
                errors.append({
                    "file_path": file_path,
                    "error": str(e),
                    "line": e.lineno
                })

        return {
            "total_files_analyzed": len(results),
            "total_errors": len(errors),
            "total_chunks": len(all_chunks),
            "files": results,
            "chunks": all_chunks,
            "errors": errors
        }
