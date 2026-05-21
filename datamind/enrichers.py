"""
AI enrichment modules.

Each enricher wraps a language model to perform a specific data
enrichment task: classification, entity extraction, or sentiment analysis.
"""

from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from datamind.models import BaseModel

logger = logging.getLogger(__name__)

# ── Prompts ───────────────────────────────────────────────────────────────

CLASSIFY_PROMPT = """\
Classify the following text into one of these categories: {categories}.
Return ONLY a JSON object: {{"category": "<label>", "confidence": <0-1>}}.

Text: {text}
"""

ENTITY_PROMPT = """\
Extract all named entities from the following text. Return a JSON array of \
objects with "entity" and "type" fields. Types: PERSON, ORG, LOCATION, DATE, MONEY, PRODUCT, OTHER.

Text: {text}
"""

SENTIMENT_PROMPT = """\
Analyze the sentiment of the following text. Return ONLY a JSON object:
{{"label": "positive"|"negative"|"neutral", "score": <0.0-1.0>}}.

Text: {text}
"""


# ── Base ──────────────────────────────────────────────────────────────────

class BaseEnricher(ABC):
    """Abstract base class for enrichment modules."""

    name: str = "base"

    def __init__(self, model: BaseModel) -> None:
        self.model = model

    @abstractmethod
    def process(self, text: str) -> Dict[str, Any]:
        """Enrich a single text string."""

    def process_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Enrich a list of texts. Default: sequential calls to process()."""
        return [self.process(t) for t in texts]


# ── Classifier ────────────────────────────────────────────────────────────

class Classifier(BaseEnricher):
    """Classify text into predefined categories."""

    name = "classification"

    def __init__(
        self,
        model: BaseModel,
        categories: Optional[List[str]] = None,
    ) -> None:
        super().__init__(model)
        self.categories = categories or [
            "technology",
            "finance",
            "healthcare",
            "sports",
            "entertainment",
            "science",
            "politics",
            "business",
            "education",
            "other",
        ]

    def process(self, text: str) -> Dict[str, Any]:
        prompt = CLASSIFY_PROMPT.format(
            categories=", ".join(self.categories),
            text=text,
        )
        response = self.model.generate(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse classification response: %s", response)
            return {"category": "unknown", "confidence": 0.0}


# ── Entity Extraction ─────────────────────────────────────────────────────

class EntityExtractor(BaseEnricher):
    """Extract named entities from text."""

    name = "entities"

    def process(self, text: str) -> List[Dict[str, str]]:
        prompt = ENTITY_PROMPT.format(text=text)
        response = self.model.generate(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse entity response: %s", response)
            return []


# ── Sentiment ─────────────────────────────────────────────────────────────

class SentimentAnalyzer(BaseEnricher):
    """Analyze sentiment of text."""

    name = "sentiment"

    def process(self, text: str) -> Dict[str, Any]:
        prompt = SENTIMENT_PROMPT.format(text=text)
        response = self.model.generate(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse sentiment response: %s", response)
            return {"label": "unknown", "score": 0.0}
