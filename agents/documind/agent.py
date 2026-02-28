import uuid
import asyncio
import random
from google.api_core import exceptions
from google.adk.runners import Runner
from google.adk.agents import LlmAgent
from google.genai import types
from google.adk.sessions import DatabaseSessionService
from services.retrieval_service import get_rag_tool
from app.config import settings 

# Added connect_args to allow shared thread access in SQLite
session_service = DatabaseSessionService(
    db_url=settings.SESSION_SERVICE_URI, 
    connect_args={"check_same_thread": False} 
)
rag_tool = get_rag_tool()

# Callback Logic
# ADK passes the response as a 'GenerateContentResponse' from google.genai.types
def citation_callback(callback_context, llm_response):
    """Appends source citations if grounding metadata is present."""
    
    # In 2026, the response object structure is nested under candidates
    if hasattr(llm_response, "candidates") and llm_response.candidates:
        candidate = llm_response.candidates[0]
        
        # Check for Vertex AI Grounding metadata
        if hasattr(candidate, "grounding_metadata"):
            metadata = candidate.grounding_metadata
            
            # If citations exist, append them to the text
            if hasattr(metadata, "citations") and metadata.citations:
                citation_text = "\n\nSources:"
                for i, cit in enumerate(metadata.citations, 1):
                    # In RAG scenarios, source_id is usually the filename
                    source = getattr(cit, 'source_id', 'Document')
                    citation_text += f"\n[{i}] {source}"
                
                # Append to the first part of the content
                candidate.content.parts[0].text += citation_text
                
    return llm_response

root_agent = LlmAgent(
    name="documind_agent",
    model="gemini-2.0-flash",
    # ADD THE LANGUAGE ANCHOR HERE
    instruction="""
    You are a professional assistant. Use the tool to answer questions.
    STRICT LANGUAGE RULE: Always respond in the SAME language used by the user in their latest message. 
    If the user asks in English, you must respond in English, regardless of the document's language.
    """,
    tools=[rag_tool],
    after_model_callback=citation_callback 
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
            
            final_response = ""
            async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=content):
                if event.is_final_response():
                    final_response = event.text if hasattr(event, 'text') else event.content.parts[0].text
            return final_response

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
    
    return await run_chat_query(guide_prompt, custom_session_id=unique_id)