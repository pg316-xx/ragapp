import os
import nltk
import traceback
import time
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_huggingface import HuggingFaceEndpointEmbeddings
from supabase import create_client, Client
from nltk.tokenize import sent_tokenize
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Load environment variables
load_dotenv()

class SupabaseIngestor:
    """
    A reusable class for ingesting documents into Supabase Vector Store.
    """
    def __init__(self, embedding_model="BAAI/bge-small-en-v1.5"):
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_KEY")
        self.hf_token = os.getenv("HUGGINGFACEHUB_API_TOKEN")
        
        if not self.supabase_url or not self.supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY not found in environment variables.")
        if not self.hf_token:
            raise ValueError("HUGGINGFACEHUB_API_TOKEN not found in environment variables.")
            
        print(f"Initializing Official HF Endpoint Embeddings with {embedding_model}...")
        self.embeddings = HuggingFaceEndpointEmbeddings(
            model=embedding_model,
            huggingfacehub_api_token=self.hf_token,
        )
        
        # Initialize Supabase
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        
        # Ensure NLTK data is ready
        self._setup_nltk()

    def _setup_nltk(self):
        """Download required NLTK data."""
        try:
            nltk.download('punkt', quiet=True)
            nltk.download('punkt_tab', quiet=True)
        except Exception as e:
            print(f"NLTK Download Warning: {e}")

    def load_document(self, file_path):
        """Load various document formats."""
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            loader = PyPDFLoader(file_path)
        elif ext == ".txt":
            loader = TextLoader(file_path)
        elif ext == ".docx":
            loader = Docx2txtLoader(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
        return loader.load()

    def semantic_chunking(self, text, threshold=0.75):
        """Break text into semantically related chunks."""
        sentences = sent_tokenize(text)
        if not sentences:
            return []
            
        print(f"Generating sentence embeddings for {len(sentences)} sentences...")
        try:
            sentence_embeddings = self.embeddings.embed_documents(sentences)
        except Exception as e:
            print(f"Error during embedding generation: {e}")
            raise e
            
        if not sentence_embeddings or len(sentence_embeddings) == 0:
            print("Warning: Received empty embeddings from API.")
            return [" ".join(sentences)] # Fallback to single chunk

        print(f"Processing {len(sentence_embeddings)} embeddings...")
        
        chunks = []
        current_chunk = [sentences[0]]
        
        try:
            for i in range(1, len(sentences)):
                # Ensure we have embeddings for both sentences
                if i >= len(sentence_embeddings):
                    print(f"Warning: Missing embedding for sentence {i}. Stopping chunking here.")
                    break
                    
                similarity = cosine_similarity([sentence_embeddings[i-1]], [sentence_embeddings[i]])[0][0]
                if similarity >= threshold:
                    current_chunk.append(sentences[i])
                else:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = [sentences[i]]
        except Exception as e:
            print(f"Error during similarity calculation: {e}")
            traceback.print_exc()
            raise e
                
        chunks.append(" ".join(current_chunk))
        return chunks

    def ingest_file(self, file_path):
        """Processes and uploads a file to Supabase."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        print(f"Loading '{file_path}'...")
        docs = self.load_document(file_path)
        full_text = "\n".join([d.page_content for d in docs])
        
        print(f"Creating semantic chunks for '{os.path.basename(file_path)}'...")
        chunks = self.semantic_chunking(full_text)
        
        if not chunks:
            print("No chunks created. Skipping upload.")
            return

        print(f"Generating embeddings for {len(chunks)} chunks...")
        embeddings = self.embeddings.embed_documents(chunks)
        
        print(f"Uploading {len(chunks)} chunks to Supabase...")
        data = []
        for content, embedding in zip(chunks, embeddings):
            # Ensure embedding is a list of floats
            if hasattr(embedding, "tolist"):
                embedding = embedding.tolist()
            
            data.append({
                "content": content,
                "embedding": embedding,
                "metadata": {"source": os.path.basename(file_path)}
            })
        
        if data:
            print(f"Sample data record (first chunk):")
            print(f"- Content preview: {data[0]['content'][:50]}...")
            print(f"- Embedding type: {type(data[0]['embedding'])}")
            if isinstance(data[0]['embedding'], list):
                print(f"- Embedding length: {len(data[0]['embedding'])}")
                if len(data[0]['embedding']) > 0:
                    print(f"- First 3 values: {data[0]['embedding'][:3]}")
        
        try:
            # Batch insert to Supabase
            print("Executing Supabase insert...")
            response = self.supabase.table("documents").insert(data).execute()
            print(f"Successfully ingested '{file_path}' into Supabase 'documents' table.")
        except Exception as e:
            print(f"Supabase Insert Error: {e}")
            # If it's a JSON adapter error, it might be the embedding format
            if "JSON adapter error" in str(e):
                print("Hint: This might be due to the 'embedding' column type. Ensure 'pgvector' is enabled and the column is type 'vector'.")
            traceback.print_exc()
            raise e

if __name__ == "__main__":
    import sys
    # Direct usage test
    if len(sys.argv) > 1:
        path = sys.argv[1]
        try:
            ingestor = SupabaseIngestor()
            ingestor.ingest_file(path)
        except Exception as e:
            print(f"\nCaught Top-Level Error: {e}")
            traceback.print_exc()
    else:
        print("Usage: python ingestor.py <file_path>")
