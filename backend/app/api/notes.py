from fastapi import APIRouter, Depends, HTTPException
from ..database.supabase import supabase
from ..core.auth import get_current_user

router = APIRouter(prefix="/notes", tags=["Notes"])

@router.get("/")
async def get_user_notes(user_id: str = Depends(get_current_user)):
    """
    Retrieves all unique source files uploaded by the user.
    """
    try:
        # Fetch metadata for all documents belonging to the user
        response = supabase.table("documents").select("metadata").eq("user_id", user_id).execute()
        
        # Extract unique sources from metadata
        all_metadata = response.data
        sources = set()
        for doc in all_metadata:
            if 'source' in doc['metadata']:
                sources.add(doc['metadata']['source'])
        
        return {
            "user_id": user_id,
            "total_files": len(sources),
            "files": list(sources)
        }
    except Exception as e:
        print(f"Notes Fetch Error: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve notes")