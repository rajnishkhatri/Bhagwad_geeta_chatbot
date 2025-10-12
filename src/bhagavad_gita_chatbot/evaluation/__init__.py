"""Evaluation module for Bhagavad Gita Chatbot.

This module provides tools for:
- Q&A dataset parsing and management
- Ground truth validation
- Stratified test set generation
- LangSmith dataset integration
"""

from bhagavad_gita_chatbot.evaluation.dataset_manager import DatasetManager
from bhagavad_gita_chatbot.evaluation.ground_truth_validator import GroundTruthValidator
from bhagavad_gita_chatbot.evaluation.models import QADataset, QAPair
from bhagavad_gita_chatbot.evaluation.qa_parser import QAParser
from bhagavad_gita_chatbot.evaluation.stratified_splitter import StratifiedSplitter

__all__ = [
    "QAPair",
    "QADataset",
    "QAParser",
    "StratifiedSplitter",
    "GroundTruthValidator",
    "DatasetManager",
]
