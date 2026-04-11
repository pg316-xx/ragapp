import os
import sys

# Add the current directory to path so we can import rag_model when running as script
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from rag_model import UniversalRAGModel
except ImportError:
    from .rag_model import UniversalRAGModel

class RAGQueryService:
    """
    Service class to handle RAG queries.
    This can be easily imported and used in FastAPI routes.
    """
    def __init__(self):
        print("Initializing RAG Query Service...")
        self.rag = UniversalRAGModel()

    def answer_question(self, question: str, user_id: str):
        """
        Higher-level method to answer a question for a specific user.
        """
        if not question.strip():
            return "Please provide a valid question."
        
        return self.rag.query(question, user_id)

    def get_history(self):
        """Retrieve current session chat history."""
        return self.rag.history

    def reset_session(self):
        """Reset the conversation history."""
        self.rag.history = []
        return "History cleared."

# --- CLI Implementation for Testing ---
def main():
    print("=== RAG Service Verification CLI ===")
    try:
        service = RAGQueryService()
    except Exception as e:
        print(f"FAILED TO INITIALIZE: {e}")
        return

    print("\nService Ready! Type your question (or 'exit' to quit):")
    test_user = "00000000-0000-0000-0000-000000000000"
    while True:
        try:
            user_input = input("\nUser: ").strip()
            if user_input.lower() in ('exit', 'quit'):
                break
            
            if not user_input:
                continue

            print(f"\nAI is thinking (for user {test_user})...")
            answer = service.answer_question(user_input, test_user)
            print(f"\nAI Response:\n{'-'*20}\n{answer}\n{'-'*20}")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
