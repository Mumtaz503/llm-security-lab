import math
import hashlib
from .base import Embedder

class MockEmbeddings(Embedder):
    def __init__(self, name: str = "mock-embedder", dim: int = 8):
        if dim <= 0:
            raise ValueError("Invalid Dim value")
        
        super().__init__(name=name, dim=dim)
    
    def vec(self, text: str) -> list[float]:
        encoded = text.encode("utf-8")

        out: list[float] = []
        counter = 0

        while len(out) < self.dim:
            block = hashlib.sha256(encoded + counter.to_bytes(4, 'big')).digest()
            
            for byte in block:
                if len(out) >= self.dim: break
                out.append((byte / 127.5) - 1.0)
            
            counter += 1
        norm = sum(x*x for x in out) ** 0.5 or 1.0
        return [x / norm for x in out]
    
    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self.vec(t) for t in texts]
