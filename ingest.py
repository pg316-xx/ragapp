import sys
from ingestor import SupabaseIngestor

def main():
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("Enter the path to the file you want to ingest: ").strip()

    try:
        # Initialize the reusable class
        ingestor = SupabaseIngestor()
        
        # Perform ingestion
        ingestor.ingest_file(file_path)
        
        print("\nIngestion complete! You can now run query.py to ask questions.")
    except Exception as e:
        print(f"\nAn error occurred during ingestion: {e}")

if __name__ == "__main__":
    main()
