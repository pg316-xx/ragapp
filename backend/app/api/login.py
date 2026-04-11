from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..database.supabase import supabase

router = APIRouter(prefix="/auth", tags=["Authentication"])

class AuthData(BaseModel):
    email: str
    password: str

@router.post("/login")
async def login(data: AuthData):
    """Log in a user and return a Supabase session (containing the JWT)."""
    try:
        response = supabase.auth.sign_in_with_password({
            "email": data.email, 
            "password": data.password
        })
        return {
            "access_token": response.session.access_token,
            "user": response.user
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/signup")
async def signup(data: AuthData):
    """Create a new user account."""
    try:
        response = supabase.auth.sign_up({
            "email": data.email, 
            "password": data.password
        })
        return {"message": "Signup successful. Please verify your email.", "user": response.user}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))