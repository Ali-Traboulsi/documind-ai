import os
import shutil
from pathlib import Path
import vertexai
from vertexai.preview import rag
from app.config import settings

# Initialize Vertex AI
vertexai.init(project=settings.PROJECT_ID, location=settings.LOCATION)

UPLOAD_DIR = Path("temp_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

def process_file_upload(file_object, filename: str):
    """Saves file locally, then uploads it directly into the Vertex RAG Corpus."""
    local_path = UPLOAD_DIR / filename
    
    # 1. Save locally using streaming to handle large PDFs
    with local_path.open("wb") as buffer:
        shutil.copyfileobj(file_object, buffer)
    
    try:
        # 2. Upload the local file directly to the Corpus
        rag_file = rag.upload_file(
            corpus_name=settings.CORPUS_RESOURCE,
            path=str(local_path.absolute()),
            display_name=filename,
            transformation_config=rag.TransformationConfig(
                chunking_config=rag.ChunkingConfig(
                    chunk_size=1024,
                    chunk_overlap=200
                )
            )
        )
        
        # rag.upload_file returns a RagFile object instead of an import response
        return {
            "status": "success",
            "file_resource_name": rag_file.name, 
            "filename": filename
        }
    finally:
        # 3. Cleanup: Remove the local file gracefully
        if local_path.exists():
            try:
                os.remove(local_path)
            except PermissionError:
                # Windows workaround: The SDK might still hold the file handle briefly.
                # We log it instead of failing the whole upload process.
                print(f"Warning: Could not delete {local_path} immediately due to Windows file lock.")