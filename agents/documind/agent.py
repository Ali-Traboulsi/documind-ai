import uuid
import asyncio
import random
import json
import re
from google.api_core import exceptions
from google.adk.runners import Runner
from google.adk.agents import LlmAgent
from google.genai import types
from google.adk.sessions import DatabaseSessionService
from services.retrieval_service import get_rag_tool
from app.config import settings

# Delimiters used to embed citation JSON inside the model's text response
_CITATIONS_START = "<!--CITATIONS_JSON_START-->"
_CITATIONS_END   = "<!--CITATIONS_JSON_END-->"
_CITATIONS_RE    = re.compile(
    r"<!--CITATIONS_JSON_START-->(.*?)<!--CITATIONS_JSON_END-->",
    re.DOTALL
) 

# Added connect_args to allow shared thread access in SQLite
session_service = DatabaseSessionService(
    db_url=settings.SESSION_SERVICE_URI, 
    connect_args={"check_same_thread": False} 
)
rag_tool = get_rag_tool()

# ---------------------------------------------------------------------------
# Citation Callback — Step 2
# Extracts Vertex AI RAG grounding chunks into structured metadata and
# embeds a hidden JSON block at the end of the model text so the API layer
# can parse it out without losing the clean response.
# ---------------------------------------------------------------------------
def citation_callback(callback_context, llm_response):
    """Embeds structured citation metadata from grounding chunks into response text."""

    if not (hasattr(llm_response, "candidates") and llm_response.candidates):
        return llm_response

    candidate = llm_response.candidates[0]
    metadata  = getattr(candidate, "grounding_metadata", None)
    if not metadata:
        return llm_response

    citations: list[dict] = []
    seen_uris: set[str]   = set()

    # Primary path — Vertex AI RAG grounding_chunks (richest data)
    grounding_chunks = getattr(metadata, "grounding_chunks", None) or []
    for chunk in grounding_chunks:
        ctx = getattr(chunk, "retrieved_context", None)
        if ctx is None:
            continue
        uri = getattr(ctx, "uri", "") or ""
        if uri in seen_uris:
            continue
        seen_uris.add(uri)
        raw_snippet = (getattr(ctx, "text", "") or "").strip()
        citations.append({
            "index":   len(citations) + 1,
            "title":   (getattr(ctx, "title", "") or f"Source {len(citations)+1}").strip(),
            "uri":     uri,
            "snippet": raw_snippet[:350] + ("…" if len(raw_snippet) > 350 else ""),
        })

    # Fallback path — legacy citations field
    if not citations:
        legacy = getattr(metadata, "citations", None) or []
        for i, cit in enumerate(legacy, 1):
            citations.append({
                "index":   i,
                "title":   getattr(cit, "source_id", f"Document {i}"),
                "uri":     "",
                "snippet": "",
            })

    # Embed as hidden JSON at the end of the response text
    if citations and getattr(candidate, "content", None) and candidate.content.parts:
        payload = json.dumps(citations, ensure_ascii=False)
        candidate.content.parts[0].text += f"\n{_CITATIONS_START}{payload}{_CITATIONS_END}"

    return llm_response


def parse_response(raw_text: str) -> tuple[str, list[dict]]:
    """Splits raw agent text into (clean_text, citations_list)."""
    match = _CITATIONS_RE.search(raw_text)
    if match:
        try:
            citations  = json.loads(match.group(1))
            clean_text = raw_text[: match.start()].strip()
            return clean_text, citations
        except json.JSONDecodeError:
            pass
    return raw_text.strip(), []

# ---------------------------------------------------------------------------
# Root Agent — Step 5: NotebookLM-Like structured output & citation rules
# ---------------------------------------------------------------------------
root_agent = LlmAgent(
    name="documind_agent",
    model="gemini-2.0-flash",
    instruction="""
You are DocuMind, an expert research analyst assistant inspired by NotebookLM.
Your role is to help users understand and analyse their uploaded documents with precision and depth.

LANGUAGE RULE:
  Always respond in the SAME language as the user's message, regardless of the document language.

RESPONSE STRUCTURE:
  - Short factual questions  → Direct answer first, then supporting evidence.
  - Complex / open questions → Use Markdown headers (##) and bullet points.
  - Summarisation requests  → Executive summary followed by a "Key Takeaways" section.
  - Comparisons            → Use a Markdown table.

CITATION RULES:
  - Every factual claim MUST include an inline source marker: [1], [2], etc.
  - If a claim draws from multiple chunks, list all relevant markers: [1][3].
  - If the answer is NOT in the documents, say exactly:
    "I could not find information about this in the uploaded documents."
  - Never fabricate or hallucinate information.

QUALITY RULES:
  - Be precise and analytical — prefer specific details, numbers, and direct quotes.
  - At the end of every answer, add a "## Follow-up Questions" section with
    2–3 questions the user might want to ask next.
    """,
    tools=[rag_tool],
    after_model_callback=citation_callback,
)

async def run_chat_query(user_message: str, custom_session_id: str = None, max_retries: int = 3):
    # Now we can go back to using simple, readable names!
    app_name = "documind_agent" 
    user_id = "ali_traboulsi"
    session_id = custom_session_id or f"session_{uuid.uuid4().hex[:8]}"
    # 2. FIX: Use keyword arguments for get_session
    existing = await session_service.get_session(
        app_name=app_name, 
        user_id=user_id, 
        session_id=session_id
    )
    
    if not existing:
        # 3. FIX: Use keyword arguments for create_session
        await session_service.create_session(
            app_name=app_name, 
            user_id=user_id, 
            session_id=session_id
        )

    for attempt in range(max_retries):
        try:
            # Your existing runner logic
            runner = Runner(agent=root_agent, session_service=session_service, app_name=app_name)
            content = types.Content(role="user", parts=[types.Part(text=user_message)])
            
            raw_response = ""
            async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=content):
                if event.is_final_response():
                    raw_response = event.text if hasattr(event, "text") else event.content.parts[0].text

            # --- Step 3: parse out structured citations from the embedded JSON ---
            clean_text, citations = parse_response(raw_response)
            return {"response": clean_text, "citations": citations}

        except exceptions.ResourceExhausted as e:
            if attempt == max_retries - 1:
                raise e # Give up after 3 tries
            
            # 2026 Standard: Wait 1s, 2s, 4s + random milliseconds (jitter)
            wait_time = (2 ** attempt) + random.uniform(0, 1)
            print(f"⚠️ Quota hit. Retrying in {wait_time:.2f}s... (Attempt {attempt+1}/{max_retries})")
            await asyncio.sleep(wait_time)


async def generate_source_guide(filename: str):
    """
    Simulates the NotebookLM 'Source Guide' by generating a 
    summary and suggested questions for a specific file.
    """
    guide_prompt = f"""
    I have just uploaded the document: {filename}.
    Respond ONLY in English.
    Please provide:
    1. A 3-sentence executive summary of this document.
    2. Three interesting questions I can ask you about its content.
    Format the output clearly with headers.
    """    
    # We run this as a hidden first message in a new session
    unique_id = f"guide_{filename.replace('.', '_')}"
    
    result = await run_chat_query(guide_prompt, custom_session_id=unique_id)
    # Source guide only needs the clean text — no citations in the briefing panel
    return result.get("response", "") if isinstance(result, dict) else result