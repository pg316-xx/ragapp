import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEndpointEmbeddings
from supabase import create_client, Client
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# Load environment variables
load_dotenv()

class UniversalRAGModel:
    """
    A context-grounded RAG model wrapper using Supabase Vector Store.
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
            timeout=None,
            max_retries=2,
            api_key=os.getenv("GROQ_API_KEY")
        )
        
        # Professional grounding prompt
        self.prompt = PromptTemplate.from_template("""
You are a helpful and precise assistant. Answer the question based ONLY on the provided context.

If the answer is not contained in the context, say: "I don't have enough information in the context to answer that."

Context:
{context}

Question:
{question}

Instructions:
1. Provide a direct, comprehensive answer.
2. Maintain a professional tone.
3. Structure your response clearly using bullet points if helpful.

Answer:
""")
        
        # RAG pipeline chain
        # Note: We use a custom function for context since we're using RPC
        self.chain = (
            {"context": self.retrieve_context, "question": RunnablePassthrough()}
            | self.prompt | self.llm | StrOutputParser()
        )

    def retrieve_context(self, question: str):
        """Custom retrieval using Supabase RPC."""
        print(f"Searching for context in Supabase...")
        query_embedding = self.embeddings.embed_query(question)
        
        # Call the 'match_documents' RPC function
        # This matches the user's logic: ORDER BY embedding <-> query_vector LIMIT 3
        # Note: we use 'match_documents' which you must create in your Supabase SQL Editor
        try:
            response = self.supabase.rpc(
                "match_documents",
                {
                    "query_embedding": query_embedding,
                    "match_threshold": 0.0, # Adjust as needed
                    "match_count": 3
                }
            ).execute()
            
            docs = response.data
            return "\n\n".join(d["content"] for d in docs)
        except Exception as e:
            print(f"Warning: Retrieval failed: {e}")
            return ""

    def query(self, question):
        """Perform a context-grounded query."""
        try:
            return self.chain.invoke(question)
        except Exception as e:
            return f"An error occurred during the query: {e}"

if __name__ == "__main__":
    # Quick test
    import sys
    if len(sys.argv) > 1:
        model = UniversalRAGModel()
        print("-" * 50)
        print(f"User Query: {sys.argv[1]}")
        print(model.query(sys.argv[1]))
        print("-" * 50)
