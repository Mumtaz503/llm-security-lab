import hashlib
import math


class Embedder:

    def __init__(self, name: str = "hash-embedder", dim: int = 384):
        self.name = name
        self.dim = dim
        
# class SentenceTransformerEmbedder(Embedder):
#     def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
#         self.model = SentenceTransformer(model_name)
#         # Ask the model itself what its fixed dimension is!
#         dim = self.model.get_sentence_embedding_dimension()
#         super().__init__(name=model_name, dim=dim)
#   ^-- this is how we set our dim for real AI models
#
# `dim` (dimension) is the fixed length of the float vector produced for every text
# chunk, regardless of the input text's word or character count. In production, `dim`
# is dictated by the chosen embedding model's architecture (e.g., 384 for MiniLM,
# 1536 for OpenAI text-embedding-3-small) and must remain identical across both
# document indexing and query embedding so vectors can be compared directly. For
# MockEmbeddings, a small value like 8 or 16 is sufficient to keep tests fast.

    def embed(self, texts: list[str]) -> list[list[float]]:
        # ^-- texts comes from the chunking interface
        vectors: list[list[float]] = []

        for text in texts:
            # we are iterating in the range of dim and taking the 
            # digest value of the texts[text] and turning it into a float between -1.0 - 1.0
            digest = hashlib.sha256(text.encode()).digest()

            # We divide by 127.5 instead of 255 because we want the final range to 
            # span a total width of 2.0 
            # (-1.0 to +1.0), rather than 1.0 (0.0 to +1.0).
            raw_vec = [
                (digest[i % len(digest)] / 127.5) - 1.0 for i in range(self.dim)
            ]

            # Normalize vector to unit length
            # In RAG, we only care if two arrows point in the same direction
            norm = math.sqrt(sum(x * x for x in raw_vec)) or 1.0
            vectors.append([x / norm for x in raw_vec])

        return vectors
    
    def embed_one(self, text: str) -> list[float]:
        return self.embed([text])[0]
    

def cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        raise ValueError(f'Vectors must have the same dimension {len(a)} vs {len(b)}')
    
    dot = sum(x * y for x, y in zip(a, b))

    return dot / (math.sqrt(sum(x**2 for x in a)) * math.sqrt(sum(y**2 for y in b)))
