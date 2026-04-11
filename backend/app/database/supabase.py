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
