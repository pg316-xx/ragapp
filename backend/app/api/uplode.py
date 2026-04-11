import shutil
import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from ..services.ingestor import SupabaseIngestor
from ..core.auth import get_current_user

router = APIRouter(prefix="/files", tags=["Files"])

@router.post("/upload")
async def upload_file(file: UploadFile = File(...), user_id: str = Depends(get_current_user)):
    """
    Handle user file uploads, ingest them into the DB for RAG, 
    and store the original in a Supabase bucket.
    """
    # Create temp directory if it doesn't exist
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, file.filename)

    try:
        # Save the uploaded file locally temporarily
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Initialize our ingestor
        ingestor = SupabaseIngestor()
        
        # Ingest for this specific user
        # This handles: Bucket Upload + DB Chunks + Embeddings
        ingestor.ingest_file(temp_path, user_id)

        return {
            "message": f"File '{file.filename}' processed successfully.",
            "user_id": user_id
        }

    except Exception as e:
        print(f"Upload Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # Always clean up the local temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)