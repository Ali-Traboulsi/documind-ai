import os
import vertexai
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    PROJECT_ID: str = os.getenv("PROJECT_ID")
    LOCATION: str = os.getenv("LOCATION")
    CORPUS_RESOURCE: str = os.getenv("CORPUS_RESOURCE_NAME")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "gemini-2.5-flash")
    SESSION_SERVICE_URI: str = os.getenv("SESSION_SERVICE_URI")

settings = Settings()

# Initialize Vertex AI once, as early as possible — before any tool or agent is created.
# This must happen here so that VertexAiRagRetrieval (created at import time in
# retrieval_service.py) has a valid project/location context.
vertexai.init(project=settings.PROJECT_ID, location=settings.LOCATION)