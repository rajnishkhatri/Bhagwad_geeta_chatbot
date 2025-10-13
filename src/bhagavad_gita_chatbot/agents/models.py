"""Pydantic models for agent outputs and state management."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class QueryClassification(BaseModel):
    """Structured output for query classification.

    This model ensures type-safe classification results from both
    regex-based and LLM-based classifiers.
    """

    query_type: Literal["verse_lookup", "thematic", "philosophical"] = Field(..., description="Classified query type")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Classification confidence (0.0-1.0)")
    reasoning: str = Field(..., description="Explanation for classification decision")
    patterns_matched: list[str] = Field(
        default_factory=list, description="Regex patterns matched (empty for LLM classification)"
    )

    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        """Ensure confidence is within valid range."""
        if not 0.0 <= v <= 1.0:
            raise ValueError(f"Confidence must be between 0.0 and 1.0 (inclusive), got: {v}")
        return v

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query_type": "verse_lookup",
                "confidence": 0.95,
                "reasoning": "Query contains explicit chapter and verse reference pattern",
                "patterns_matched": ["chapter\\s+\\d+.*verse\\s+\\d+"],
            }
        }
    )
