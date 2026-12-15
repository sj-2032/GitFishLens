import ast

class CodeAnalyzer:
    def __init__(self, code):
        self.code = code
        self.tree = ast.parse(code)

    def get_functions(self):
     functions = []

     for node in ast.walk(self.tree):
         if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            function_info = {
                "name": node.name,
                "parameters": [arg.arg for arg in node.args.args],
                "start_line": node.lineno,
                "end_line": node.end_lineno
            }

            functions.append(function_info)

     return functions

    def get_classes(self):
        classes = []

        for node in self.tree.body:
            if isinstance(node, ast.ClassDef):
                methods = []

                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        methods.append(item.name)

                class_info = {
                    "name": node.name,
                    "methods": methods,
                    "start_line": node.lineno,
                    "end_line": node.end_lineno
                }

                classes.append(class_info)

        return classes

    def get_imports(self):
        imports = []

        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for item in node.names:
                    imports.append({
                        "module": item.name,
                        "alias": item.asname,
                        "type": "import"
                    })

            elif isinstance(node, ast.ImportFrom):
                for item in node.names:
                    imports.append({
                        "module": node.module,
                        "name": item.name,
                        "alias": item.asname,
                        "type": "from_import"
                    })

        return imports

    def get_function_source(self):
        functions = []

        for node in self.tree.body:
            if isinstance(node, ast.FunctionDef):
                source = ast.get_source_segment(self.code, node)

                functions.append({
                    "name": node.name,
                    "source_code": source
                })

        return functions

    def get_hierarchy(self):
        result = []

        def traverse(node, parent=None):
            current_parent = parent

            if isinstance(node, ast.FunctionDef):
                result.append({
                    "name": node.name,
                    "parent": parent
                })
                current_parent = node.name

            elif isinstance(node, ast.ClassDef):
                current_parent = node.name

            for child in ast.iter_child_nodes(node):
                traverse(child, current_parent)

        traverse(self.tree)

        return result


code = """
import pandas as pd
from sklearn import linear_regression as lr
def calculate():
    def validate():
        pass

    def process():
        pass

class Calculator:
    def add(self, a, b):
        return a + b
"""

analyzer = CodeAnalyzer(code)



print("FUNCTIONS:")
print(analyzer.get_functions())

print("\\nCLASSES:")
print(analyzer.get_classes())

print("\\nIMPORTS:")
print(analyzer.get_imports())

print("\\nFUNCTION SOURCE CODE:")
print(analyzer.get_function_source())

print("\\nFUNCTION HIERARCHY:")
print(analyzer.get_hierarchy())
