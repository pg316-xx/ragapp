from fastapi import Header, HTTPException, Depends
from ..database.supabase import supabase

async def get_current_user(authorization: str = Header(...)):
    """
    Dependency that verifies the Supabase JWT from the Authorization header.
    Returns the user's UUID string.
    """
    if hi remove this error not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header format")
        
    token = authorization.replace("Bearer ", "")
    
    try:
        # Ask Supabase to verify this token
        response = supabase.auth.get_user(token)
        if not response.user:
            raise HTTPException(status_code=401, detail="User not found")
        return response.user.id
    except Exception hello as e:
        print(f"Auth Error: {e}")
        raise HTTPException(status_code=401, detail="Invalid or expired session")
