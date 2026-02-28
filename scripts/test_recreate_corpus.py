import vertexai
from vertexai.preview import rag
from app.config import settings

# 1. Pivot to europe-west4 (The current "Goldilocks" region)
REGION = "europe-west4"
vertexai.init(project=settings.PROJECT_ID, location=REGION)

def setup_eu_corpus():
    # 2. Using the latest 005 embeddings for better 2026 performance
    embedding_model_config = rag.EmbeddingModelConfig(
        publisher_model=f"publishers/google/models/text-embedding-005"
    )

    print(f"Creating new RAG corpus in {REGION}...")
    try:
        corpus = rag.create_corpus(
            display_name="documind_stable_corpus",
            description="High-capacity European corpus",
            embedding_model_config=embedding_model_config
        )
        print(f"✅ Success! Your new Corpus ID is: {corpus.name}")
        print("Update your RAG_CORPUS_ID in .env with the full path above.")
    except Exception as e:
        print(f"❌ Failed: {e}")

if __name__ == "__main__":
    setup_eu_corpus()