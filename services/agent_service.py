# ---------------------------------------------------------------------------
# agent_service.py — Step 6: Production-Grade Clean
#
# Single source of truth: all agent logic lives in agents/documind/agent.py.
# This module re-exports the public interface so the API layer stays decoupled
# from the internal agent package structure.
# ---------------------------------------------------------------------------
from agents.documind.agent import run_chat_query, generate_source_guide  # noqa: F401

__all__ = ["run_chat_query", "generate_source_guide"]