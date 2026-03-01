from google.adk.tools.retrieval.vertex_ai_rag_retrieval import VertexAiRagRetrieval
from vertexai.preview import rag # <--- New Import
from app.config import settings

def get_rag_tool():
    return VertexAiRagRetrieval(
        name="document_knowledge_base",
        description=(
            "Search the uploaded documents to find relevant content. "
            "Use this for ANY user question — factual lookups, advice requests, "
            "summaries, comparisons, how-to guidance, and follow-up questions. "
            "Always search before answering, even if the question seems general. "
            "Extract the core topic or theme from the question and search for it."
        ),
        rag_resources=[
            rag.RagResource(
                rag_corpus=settings.CORPUS_RESOURCE
            )
        ],
        similarity_top_k=10
    )