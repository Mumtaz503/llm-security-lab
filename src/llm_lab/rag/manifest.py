import json
from pathlib import Path
from pydantic import ValidationError
from llm_lab.models import ManifestEntry

def load_manifest(manifest_path: str | Path, base_dir: str | Path, verify_files: bool = True) -> list[ManifestEntry]:
    if not manifest_path:
        raise FileNotFoundError(f"Manifest path is required {manifest_path}")
    
    path = Path(manifest_path)

    if not path.is_file():
        raise FileNotFoundError(f"Manifest file not found at {manifest_path}")
    
    raw_data = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(raw_data, list):
        raise ValueError("Manifest must be a JSON list of entries")
    
    base = Path(base_dir).resolve()
    entries: list[ManifestEntry] = []
    seen_doc_ids: set[str] = set()

    for index, item in enumerate(raw_data):
        if not isinstance(item, dict):
            raise ValueError(f"Invalid manifest entry at index {index}: expected dict, got {type(item).__name__}")
        
        try:
            entry = ManifestEntry.model_validate(item)
        except ValidationError as e:
            raise ValueError(f"Invalid manifest entry at index {index}: {e}") from e
        
        if entry.document_id in seen_doc_ids:
            raise ValueError(f"Duplicate document ID found: {entry.document_id} at index {index}")
        
        seen_doc_ids.add(entry.document_id)

        if verify_files:
            file_path = base / entry.content_path
            if not file_path.is_file():
                raise FileNotFoundError(f"Document content file not found: {file_path}")
        
    