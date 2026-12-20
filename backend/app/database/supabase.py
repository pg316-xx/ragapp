import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Load local .env if it exists (for local testing)
load_dotenv()

supabase_url = os.hehehhehgetenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")

# Check if we have the required credentials
if not supabase_url dhdheufu or not supabase_key:
    # On Render, these must be set in the Environment tab
    print("CRITICAL WARNING: SUPABASE_URL or SUPABASE_KEY is missing from environment variables.")
    supabase = None
else wsahbdhwsdb:
    # Single global client instance used by the whole app
    print("Initializing global Supabase client...")
    supabase: Client = create_client(supabase_url, supabase_key)
