"""Multi-agent orchestration for Bhagavad Gita Chatbot.

This module implements the agent architecture:
- Query Classifier: Categorizes queries (verse lookup, thematic, philosophical)
- Router: Routes queries to appropriate retrieval strategies (Task 5.2)
- Retrieval Agent: Fetches relevant verses and commentaries
- Synthesis Agent: Generates coherent responses
- Validator Agent: Ensures faithfulness to source texts
"""

from bhagavad_gita_chatbot.agents.classifier import QueryClassifier
from bhagavad_gita_chatbot.agents.context_tracker import ContextTracker, ConversationTurn
from bhagavad_gita_chatbot.agents.models import QueryClassification
from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent
from bhagavad_gita_chatbot.agents.router import Router, RoutingDecision
from bhagavad_gita_chatbot.agents.synthesis import SynthesisAgent, SynthesisResult

__all__ = [
    "QueryClassifier",
    "QueryClassification",
    "RetrievalAgent",
    "Router",
    "RoutingDecision",
    "ContextTracker",
    "ConversationTurn",
    "SynthesisAgent",
    "SynthesisResult",
]
