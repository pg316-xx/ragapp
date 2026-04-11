import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEndpointEmbeddings
from supabase import create_client, Client
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage

# Load environment variables
load_dotenv()

class UniversalRAGModel:
    """
    A context-grounded RAG model wrapper with memory using Supabase Vector Store.
    """
    def __init__(self, model_name="llama-3.1-8b-instant"):
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_KEY")
        self.hf_token = os.getenv("HUGGINGFACEHUB_API_TOKEN")
        
        if not self.supabase_url or not self.supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY not found in environment variables.")
        if not self.hf_token:
            raise ValueError("HUGGINGFACEHUB_API_TOKEN not found in environment variables.")
            
        # Initialize hosted embeddings
        print(f"Initializing Official HF Endpoint Embeddings with BAAI/bge-small-en-v1.5...")
        self.embeddings = HuggingFaceEndpointEmbeddings(
            model="BAAI/bge-small-en-v1.5",
            huggingfacehub_api_token=self.hf_token,
        )
        
        # Initialize Supabase
        print(f"Connecting to Supabase...")
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        
        # Initialize Groq LLM
        print(f"Initializing LLM: {model_name}...")
        self.llm = ChatGroq(
            model=model_name,
            temperature=0,
            max_tokens=2048,
            api_key=os.getenv("GROQ_API_KEY")
        )
        
        # In-memory chat history
        self.history = []
        
        # Professional grounding prompt with history support
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful and precise assistant. Answer the question based ONLY on the provided context.
If the answer is not contained in the context, say: "I don't have enough information in the context to answer that."

Context:
{context}"""),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{question}"),
        ])
        
        # RAG pipeline chain
        self.chain = (
            {
                "context": lambda x: self.retrieve_context(x["question"], x["user_id"]),
                "chat_history": lambda x: x["chat_history"],
                "question": lambda x: x["question"]
            }
            | self.prompt 
            | self.llm 
            | StrOutputParser()
        )

    def retrieve_context(self, question: str, user_id: str):
        """Custom retrieval using Supabase RPC filtered by user_id."""
        print(f"Searching for context in Supabase for user {user_id}...")
        query_embedding = self.embeddings.embed_query(question)
        
        try:
            response = self.supabase.rpc(
                "match_documents",
                {
                    "query_embedding": query_embedding,
                    "match_threshold": 0.0,
                    "match_count": 3,
                    "p_user_id": user_id # Critical: isolation check
                }
            ).execute()
            
            docs = response.data
            return "\n\n".join(d["content"] for d in docs)
        except Exception as e:
            print(f"Warning: Retrieval failed: {e}")
            return ""

    def query(self, question: str, user_id: str):
        """Perform a context-grounded query for a specific user."""
        try:
            # Invoke chain with current history and user context
            response = self.chain.invoke({
                "question": question,
                "chat_history": self.history,
                "user_id": user_id
            })
            
            # Update history
            self.history.append(HumanMessage(content=question))
            self.history.append(AIMessage(content=response))
            
            # Keep history manageable (last 10 messages)
            if len(self.history) > 10:
                self.history = self.history[-10:]
                
            return response
        except Exception as e:
            return f"An error occurred during the query: {e}"

if __name__ == "__main__":
    import sys
    # Direct usage test
    if len(sys.argv) > 1:
        model = UniversalRAGModel()
        print("-" * 50)
        print(f"User Query: {sys.argv[1]}")
        print(model.query(sys.argv[1]))
        print("-" * 50)
    else:
        # Simple loop for manual testing
        model = UniversalRAGModel()
        while True:
            q = input("\nAsk something (or 'exit'): ")
            if q.lower() in ['exit', 'quit']: break
            print(f"\nAI: {model.query(q)}")
