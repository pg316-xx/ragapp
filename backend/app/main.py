from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

print("--- BACKEND STARTING UP ---")
try:
    from .api import login, uplode, chatbot, notes
    print("✅ API Routers imported successfully")
except Exception as e:
    print(f"❌ Error importing API routers: {e}")
    raise e

app = FastAPI(
    title="Multi-User RAG Backend",
    description="Isolated user sessions with Supabase, PDF Ingestion, and Groq RAG",
    version="1.0.0"
)

# Enable CORS for frontend integration
# For production, set ALLOWED_ORIGINS in Render (e.g. https://your-app.vercel.app)
origins_str = os.getenv("ALLOWED_ORIGINS", "*")
origins = [o.strip() for o in origins_str.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(login.router)
app.include_router(uplode.router)
app.include_router(chatbot.router)
app.include_router(notes.router)

@app.get("/")
async def root():
    return {
        "status": "online",
        "message": "Welcome to the Multi-User RAG API",
        "docs": "/docs"
    }
