import ast

class CodeChunker:
    def __init__(self, code, file_path):
        self.code = code
        self.file_path = file_path
        self.tree = ast.parse(code)
    def get_function_chunks(self):
        chunks = []

        for node in self.tree.body:  #only want to work on top level nodes
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

                source = ast.get_source_segment(self.code, node)

                chunks.append({
                    "content": source,
                    "metadata": {
                        "file_path": self.file_path,
                        "chunk_type": "function",
                        "name": node.name,
                        "class_name": None,
                        "start_line": node.lineno,
                        "end_line": node.end_lineno,
                        "language": "python"
                    }
                })

        return chunks 
    def get_class_method_chunks(self):
      chunks = []

      for node in self.tree.body:
         if isinstance(node, ast.ClassDef):

              for item in node.body:
                 if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):

                    source = ast.get_source_segment(self.code, item)

                    chunks.append({
                          "content": source,
                        "metadata": {
                             "file_path": self.file_path,
                           "chunk_type": "method",
                            "name": item.name,
                           "class_name": node.name,
                           "start_line": item.lineno,
                           "end_line": item.end_lineno,
                            "language": "python"
                        }
                   })

      return chunks

    def get_chunks(self): #is method se dono upar ke methods ka output merge mardenge
     chunks = []

     chunks.extend(self.get_function_chunks()) # a=[1,2,3] b=[4,5] a.extend(b) => a=[1,2,3,4,5]
     chunks.extend(self.get_class_method_chunks())

     return chunks