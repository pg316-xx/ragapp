import os
from supabase import create_client

class Config:
    def __init__(self):
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_KEY")

        if not self.supabase_url or not self.supabase_key:
            print("⚠️ Missing Supabase config")


        self.supabase = create_client(
            self.supabase_url,
            self.supabase_key
        )

if not supabase_url or not supabase_key:
    print("CRITICAL: SUPABASE_URL or SUPABASE_KEY is missing from environment variables.")
    # We set it to None and handle it when used, or create a mock
    supabase = None
else:
    # Single global client instance
    supabase: Client = create_client(supabase_url, supabase_key)

