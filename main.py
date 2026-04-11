import uvicorn
import os

if __name__ == "__main__":
    print("Starting Multi-User RAG Backend...")
    # Using reload=True for development
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
