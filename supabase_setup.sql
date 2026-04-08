# Supabase Vector Store Setup

To complete the migration from Pinecone to Supabase, you must run the following SQL in your Supabase SQL Editor. This will enable the vector extension, create the table properly, and add the necessary function for semantic search.

### 1. Initialize Vector Extension and Table

```sql
-- 1. Enable the pgvector extension to work with embeddings
create extension if not exists vector;

-- 2. Create the documents table (matches your provided schema)
create table documents (
  id bigserial primary key,
  content text,
  embedding vector(384), -- Dimension 384 for sentence-transformers/all-MiniLM-L6-v2
  metadata jsonb
);

-- 3. (Optional) Create an HNSW index for faster search (highly recommended for larger datasets)
create index on documents using hnsw (embedding vector_l2_ops);
```

### 2. Create the Retrieval Function (RPC)

For the Python code to perform vector searches efficiently via the Supabase API, you need a database function. This wrapper implements your precise retrieval logic (`ORDER BY embedding <-> query_vector LIMIT 3`).

```sql
create or replace function match_documents (
  query_embedding vector(384),
  match_threshold float,
  match_count int
)
returns table (
  id bigint,
  content text,
  metadata jsonb
)
language sql stable
as $$
  select
    documents.id,
    documents.content,
    documents.metadata
  from documents
  -- Order by Euclidean distance as requested
  order by documents.embedding <-> query_embedding
  limit match_count;
$$;
```

> [!IMPORTANT]
> The current Python implementation in `rag_model.py` calls this `match_documents` function. Make sure to update your `.env` file with your `SUPABASE_URL` and `SUPABASE_KEY`.
