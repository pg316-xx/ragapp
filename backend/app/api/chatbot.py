from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from ..services.query import RAGQueryService
from ..core.auth import get_current_user

router = APIRouter(prefix="/chat", tags=["Chatbot"])

class ChatRequest(BaseModel):
    message: str

@router.post("/")
async def chat(request: ChatRequest, user_id: str = Depends(get_current_user)):
    """
    RAG Chat endpoint. Answers questions based on the user's specific documents.
    """
    try:
        # We initialize the service
        # NOTE: Ideally we'd persist the query_service instance for memory, 
        # but for a stateless API, we'll initialize it per request 
        # or use a global dictionary to track sessions by user_id.
        query_service = RAGQueryService()
        
        # Get the answer (isolated by user_id)
        answer = query_service.answer_question(request.message, user_id)
        
        return {
            "answer": answer,
            "user_id": user_id
        }
    except Exception as e:
        print(f"Chat Error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate answer")