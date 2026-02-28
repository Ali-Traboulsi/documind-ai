from fastapi import APIRouter, UploadFile, File, HTTPException
from services.storage_service import process_file_upload
from services.agent_service import generate_source_guide
from models.response_models import UploadResponse, UploadDetails

router = APIRouter()

@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    # 1. Simple validation
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    try:
        # 2. Upload the file to the Vertex RAG Corpus
        result = process_file_upload(file.file, file.filename)
        
        try:
            # Try to get the AI briefing
            source_guide = await generate_source_guide(file.filename)
        except Exception as e:
            # If quota is hit, don't crash the whole upload!
            source_guide = "AI Briefing is temporarily unavailable (Quota reached), but your file is ready to chat!"        
        # 4. Return both the upload status AND the AI's summary/questions
        return {
            "status": "success",
            "upload_details": result,
            "source_guide": source_guide
        }
        
    except Exception as e:
        # If anything fails, we give a descriptive error
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")