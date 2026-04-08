import sys
import os
from rag_model import UniversalRAGModel

def main():
    print("Welcome to the Supabase-driven RAG Assistant!")
    print("Initializing model...")
    
    try:
        # Load the RAG model
        rag_model = UniversalRAGModel()
    except Exception as e:
        print(f"Error: {e}")
        print("-" * 50)
        print("Tip 1: Make sure you've run 'python ingest.py <your_file>' first to upload documents to Supabase.")
        print("Tip 2: Double-check your SUPABASE_URL and SUPABASE_KEY in the .env file.")
        print("-" * 50)
        sys.exit(1)

    print("\nModel is ready. Type your question (or 'quit' to exit):")
    
    while True:
        try:
            user_input = input("\n>> ").strip()
            if not user_input or user_input.lower() in ("quit", "exit"):
                print("Goodbye!")
                break
                
            print("\nSearching in Supabase and generating answer...")
            response = rag_model.query(user_input)
            print("-" * 50)
            print(response)
            print("-" * 50)
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
