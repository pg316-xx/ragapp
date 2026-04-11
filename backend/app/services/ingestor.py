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

    def _upload_to_bucket(self, file_path, user_id, bucket_name="files"):
        """Uploads the raw file to a user-specific folder in the bucket."""
        file_name = os.path.basename(file_path)
        # Store files as: files/{user_id}/{file_name}
        storage_path = f"{user_id}/{file_name}"
        
        try:
            with open(file_path, 'rb') as f:
                print(f"Uploading to bucket: {bucket_name}/{storage_path}...")
                self.supabase.storage.from_(bucket_name).upload(
                    path=storage_path,
                    file=f,
                    file_options={"upsert": "true"}
                )
                return f"{bucket_name}/{storage_path}"
        except Exception as e:
            print(f"Warning: Failed to upload file to bucket: {e}")
            return None

    def ingest_file(self, file_path, user_id):
        """Processes and uploads a file for a specific user."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        # 1. Upload to user-specific storage path
        storage_ref = self._upload_to_bucket(file_path, user_id)

        # 2. Extract text and chunk
        print(f"Loading '{file_path}'...")
        docs = self.load_document(file_path)
        full_text = "\n".join([d.page_content for d in docs])
        
        chunks = self.semantic_chunking(full_text)
        if not chunks:
            return

        # 3. Generate embeddings
        embeddings = self.embeddings.embed_documents(chunks)
        
        # 4. Prepare database records with user_id
        print(f"Uploading to 'documents' table for user: {user_id}...")
        data = []
        for content, embedding in zip(chunks, embeddings):
            if hasattr(embedding, "tolist"):
                embedding = embedding.tolist()
            
            data.append({
                "user_id": user_id, # Link to the user
                "content": content,
                "embedding": embedding,
                "metadata": {
                    "source": os.path.basename(file_path),
                    "storage_path": storage_ref 
                }
            })
        
        try:
            self.supabase.table("documents").insert(data).execute()
            print(f"Successfully ingested for user {user_id}!")
        except Exception as e:
            print(f"Supabase Insert Error: {e}")
            raise e

if __name__ == "__main__":
    import sys
    # Usage: python ingestor.py <file_path> <user_id>
    if len(sys.argv) > 1:
        path = sys.argv[1]
        user_id = sys.argv[2] if len(sys.argv) > 2 else "00000000-0000-0000-0000-000000000000"
        try:
            ingestor = SupabaseIngestor()
            ingestor.ingest_file(path, user_id)
        except Exception as e:
            print(f"\nCaught Top-Level Error: {e}")
    else:
        print("Usage: python ingestor.py <file_path> [user_id]")
