import vertexai
from vertexai import Client

# Initialize with your .env settings
client = vertexai.Client(project="documind-ai-488707", location="europe-central2")

# Create a "naked" agent engine (no code needed yet)
engine = client.agent_engines.create()

# This is your "Golden ID"
print(f"Your Reasoning Engine ID is: {engine.api_resource.name.split('/')[-1]}")