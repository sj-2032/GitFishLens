from code_analyzer import CodeAnalyzer



def test_code_analyzer():

    code = """
import pandas as pd

def calculate():
    def validate():
        pass

class Calculator:
    def add(self, a, b):
        return a + b
"""

    analyzer = CodeAnalyzer(code)

    functions = analyzer.get_functions()
    classes = analyzer.get_classes()
    imports = analyzer.get_imports()
    sources = analyzer.get_function_source()
    hierarchy = analyzer.get_hierarchy()

    assert len(functions) == 3
    assert len(classes) == 1
    assert len(imports) == 1
    assert len(sources) == 3
    assert len(hierarchy) == 4

    print("All CodeAnalyzer tests passed!")


if __name__ == "__main__":
    test_code_analyzer()