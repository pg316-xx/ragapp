-- 1. Enable the pgvector extension
create extension if not exists vector;

-- 2. Create the documents table with Multi-User support
create table if not exists documents (
  id bigserial primary key,
  user_id uuid references auth.users(id) on delete cascade, -- Link to Supabase Auth
  content text,
  embedding vector(384), -- Dimension 384 for bge-small-en-v1.5
  metadata jsonb,
  created_at timestamp with time zone default now()
);

-- 3. Create an index for faster search
create index on documents using hnsw (embedding vector_l2_ops);

-- 4. Create the Multi-User Retrieval Function (RPC)
create or replace function match_documents (
  query_embedding vector(384),
  match_threshold float,
  match_count int,
  p_user_id uuid -- Filter by user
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
  where documents.user_id = p_user_id -- Ensure user only sees their own data
  order by documents.embedding <-> query_embedding
  limit match_count;
$$;

-- 5. (Optional) Set up Row Level Security (RLS)
-- This ensures even if the API leaks, users can't see each other's data
alter table documents enable row level security;

create policy "Users can only see their own documents"
  on documents for select
  using (auth.uid() = user_id);

create policy "Users can only insert their own documents"
  on documents for insert
  with check (auth.uid() = user_id);
