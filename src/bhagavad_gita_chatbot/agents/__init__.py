"""Multi-agent orchestration for Bhagavad Gita Chatbot.

This module implements the agent architecture:
- Query Classifier: Categorizes queries (verse lookup, thematic, philosophical)
- Router: Routes queries to appropriate retrieval strategies
- Retrieval Agent: Fetches relevant verses and commentaries
- Synthesis Agent: Generates coherent responses
- Validator Agent: Ensures faithfulness to source texts
"""

from bhagavad_gita_chatbot.agents.classifier import QueryClassifier
from bhagavad_gita_chatbot.agents.models import QueryClassification
from bhagavad_gita_chatbot.agents.retrieval import RetrievalAgent

__all__ = ["QueryClassifier", "QueryClassification", "RetrievalAgent"]
