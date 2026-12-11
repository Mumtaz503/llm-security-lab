import hashlib

def embed(text: str, dim: int = 8) -> list[list[float]]:
    hash_bytes = hashlib.sha256(text.encode()).digest()

    embedding = []

    for i in range(dim):
        byte_value = hash_bytes[i % len(hash_bytes)]

        normalized_value = (byte_value / 127.5) - 1.0
        embedding.append(normalized_value)

    return embedding
