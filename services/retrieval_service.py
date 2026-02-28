from google.adk.tools.retrieval.vertex_ai_rag_retrieval import VertexAiRagRetrieval
from vertexai.preview import rag # <--- New Import
from app.config import settings

def get_rag_tool():
    return VertexAiRagRetrieval(
        name="document_knowledge_base",
        description="Search through uploaded PDF documents to find specific details and facts.",
        # FIX: Wrap the ID in a RagResource object inside a list
        rag_resources=[
            rag.RagResource(
                rag_corpus=settings.CORPUS_RESOURCE 
            )
        ],
        similarity_top_k=5
    )