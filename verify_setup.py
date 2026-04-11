import sys
import os
import time

# Add backend/app to path
sys.path.append(os.path.join(os.getcwd(), "backend", "app"))
sys.path.append(os.path.join(os.getcwd(), "backend", "app", "services"))

try:
    from services.ingestor import SupabaseIngestor
    from services.query import RAGQueryService
except ImportError:
    # Fallback for different run contexts
    from backend.app.services.ingestor import SupabaseIngestor
    from backend.app.services.query import RAGQueryService

def verify():
    test_file = "test_verify.txt"
    test_user_id = "00000000-0000-0000-0000-000000000000" # Dummy UUID for testing
    print(f"--- STARTING MULTI-USER SYSTEM VERIFICATION ---\n")

    # 1. Test Ingestion
    print(f"STEP 1: Testing Ingestion for User {test_user_id}...")
    try:
        ingestor = SupabaseIngestor()
        ingestor.ingest_file(test_file, test_user_id)
        print("✅ Ingestion successful!\n")
    except Exception as e:
        print(f"❌ Ingestion FAILED: {e}")
        return

    # 2. Test Retrieval & LLM
    print("STEP 2: Testing RAG Query Service...")
    try:
        query_service = RAGQueryService()
        question = "What is the secret code word?"
        print(f"Question: {question}")
        
        answer = query_service.answer_question(question, test_user_id)
        print(f"\nAI Answer: {answer}")
        
        if "ANTIGRAVITY-2026" in answer and "Blueberries" in answer:
            print("\n✅ RAG Retrieval successful! The model correctly identified the context.")
        else:
            print("\n⚠️ RAG Retrieval partial. Check if the model has access to the most recent data.")
            
    except Exception as e:
        print(f"❌ Query Service FAILED: {e}")
        return

    print(f"\n--- VERIFICATION COMPLETE ---")

if __name__ == "__main__":
    verify()
