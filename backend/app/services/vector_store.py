
import faiss
import numpy as np


class VectorStore:

    def __init__(self, embedding_service, dimension=384):
        self.embedding_service = embedding_service
        self.index = faiss.IndexFlatIP(dimension)
        self.chunks = []

    def add_chunks(self, chunks):

        if not chunks:
            return

        embeddings = []

        for chunk in chunks:
            embedding = self.embedding_service.generate_embedding(
                chunk["content"]
            )
            embeddings.append(embedding)

        vectors = np.array(embeddings, dtype="float32")

        # Normalize vectors for cosine similarity
        faiss.normalize_L2(vectors)

        # Store vectors in FAISS
        self.index.add(vectors)

        # Store original chunks separately
        self.chunks.extend(chunks)

    def search(self, query, top_k=5):

        if self.index.ntotal == 0:
            return []

        query_embedding = self.embedding_service.generate_embedding(query)

        query_vector = np.array(
            [query_embedding],
            dtype="float32"
        )

        faiss.normalize_L2(query_vector)

        k = min(top_k, self.index.ntotal)

        scores, indices = self.index.search(query_vector, k)

        results = []

        for score, idx in zip(scores[0], indices[0]):

            if idx == -1:
                continue

            results.append({
                "score": float(score),
                "content": self.chunks[idx]["content"],
                "metadata": self.chunks[idx]["metadata"]
            })

        return results
