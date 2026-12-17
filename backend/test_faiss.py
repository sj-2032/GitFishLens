import faiss
import numpy as np

vectors = np.array([
    [0.12, 0.45, 0.78],
    [0.91, 0.22, 0.31],
    [0.15, 0.49, 0.73]
], dtype="float32")

index = faiss.IndexFlatL2(3)

index.add(vectors)

query = np.array([
    [0.13, 0.46, 0.77]
], dtype="float32")

distances, indices = index.search(query, 2)

print("Distances:", distances)
print("Indices:", indices)