from api import routes_chat, routes_upload
from google.adk.cli.fast_api import get_fast_api_app
from app.config import settings
from ag_ui_adk import ADKAgent, add_adk_fastapi_endpoint
from agents.documind.agent import root_agent
from fastapi.middleware.cors import CORSMiddleware

# 1. Generate the ADK App first
# This creates a FastAPI instance pre-configured with the UI and Agent routes
app = get_fast_api_app(
    agents_dir="./agents",
    web=True,
    session_service_uri=settings.SESSION_SERVICE_URI
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agui_agent = ADKAgent(
    adk_agent=root_agent,
    app_name="documind_agent",
    user_id="user_default"
)

# 2. NOW include your custom routers into that app
app.include_router(routes_chat.router, prefix="/api/v1")
app.include_router(routes_upload.router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "Agentic RAG System Online"}

if __name__ == "__main__":
    import uvicorn
    # Changing to 127.0.0.1 makes the link clickable in your terminal
    uvicorn.run(app, host="127.0.0.1", port=8000)