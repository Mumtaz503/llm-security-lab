from dataclasses import dataclass
from typing import Optional, Literal
from pydantic import BaseModel, Field

@dataclass(frozen=True)
class Completion:
    content: str
    provider: str
    model: Optional[str] = None

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=4000)
    model: Optional[str] = None
    provider: Optional[str] = None
    timeout: Optional[int] = Field(default=None, gt=0, le=300)

class QueryResponse(BaseModel):
    content: str
    provider: str
    model: Optional[str] = None

class EmbeddingResult:
    vector: list[float]
    dim: int
    model: str

class ManifestEntry(BaseModel):
    document_id: str = Field(..., min_length=1)
    path: str = Field(..., min_length=1)
    owner_id: str = Field(..., min_length=1)
    source: str = Field(..., min_length=1)
    trust: Literal["Standard", "Trusted", "Untrused"] = "Standard"
    version: float = Field(default=1.0, ge=0)