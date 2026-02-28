import vertexai
from vertexai.preview import rag
from dotenv import load_dotenv
import os

load_dotenv()

try:
    vertexai.init(project="documind-ai-488707", location="europe-central2")
    # This call actually hits the Google API
    corpora = list(rag.list_corpora())
    print(f"✅ Connection Successful! Found {len(corpora)} corpora.")
except Exception as e:
    print(f"❌ Connection Failed: {e}")