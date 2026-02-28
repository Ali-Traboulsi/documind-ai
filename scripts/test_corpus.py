import vertexai
from vertexai.preview import rag
from app.config import settings

vertexai.init(project=settings.PROJECT_ID, location=settings.LOCATION)

def check_corpus_status():
    try:
        # Fetch the specific corpus metadata
        corpus = rag.get_corpus(name=settings.CORPUS_RESOURCE)
        print(f"Corpus Name: {corpus.name}")
        print(f"Display Name: {corpus.display_name}")
        # The 'state' is what we are looking for
        # In some SDK versions, check corpus.state or corpus.status
        print(f"Current State: {getattr(corpus, 'state', 'Unknown')}")
    except Exception as e:
        print(f"Error fetching corpus: {e}")

if __name__ == "__main__":
    check_corpus_status()