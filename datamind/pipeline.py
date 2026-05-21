"""
Core ETL enrichment pipeline.

Orchestrates data extraction, AI-powered transformation, and loading
of enriched records.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence

import pandas as pd

from datamind.enrichers import (
    Classifier,
    EntityExtractor,
    SentimentAnalyzer,
    BaseEnricher,
)
from datamind.models import BaseModel

logger = logging.getLogger(__name__)


@dataclass
class PipelineConfig:
    """Configuration for the enrichment pipeline."""

    batch_size: int = 32
    enrichments: List[str] = field(default_factory=lambda: ["classify"])
    max_retries: int = 3
    retry_delay: float = 1.0
    text_column: str = "text"
    output_format: str = "dataframe"


class EnrichmentPipeline:
    """
    Main ETL pipeline for AI-powered data enrichment.

    Supports modular enrichment steps (classification, entity extraction,
    sentiment analysis) executed in sequence on batches of records.

    Usage::

        from datamind.pipeline import EnrichmentPipeline
        from datamind.models import DeepSeekModel
        from datamind.connectors import CSVConnector

        model = DeepSeekModel(api_key="sk-...")
        pipeline = EnrichmentPipeline(model=model)

        connector = CSVConnector("data.csv")
        df = connector.load()
        enriched = pipeline.enrich(df, text_column="text", enrichments=["classify", "sentiment"])
    """

    ENRICHER_MAP: Dict[str, type] = {
        "classify": Classifier,
        "entities": EntityExtractor,
        "sentiment": SentimentAnalyzer,
    }

    def __init__(
        self,
        model: BaseModel,
        config: Optional[PipelineConfig] = None,
    ) -> None:
        self.model = model
        self.config = config or PipelineConfig()
        self._enrichers: List[BaseEnricher] = []
        self._setup_enrichers()

    def _setup_enrichers(self) -> None:
        """Initialize enricher instances based on config."""
        self._enrichers = []
        for name in self.config.enrichments:
            enricher_cls = self.ENRICHER_MAP.get(name)
            if enricher_cls is None:
                raise ValueError(
                    f"Unknown enrichment '{name}'. "
                    f"Available: {list(self.ENRICHER_MAP)}"
                )
            self._enrichers.append(enricher_cls(model=self.model))

    def enrich(
        self,
        data: pd.DataFrame,
        text_column: Optional[str] = None,
        enrichments: Optional[List[str]] = None,
    ) -> pd.DataFrame:
        """
        Run the enrichment pipeline on a DataFrame.

        Args:
            data: Input DataFrame.
            text_column: Column containing text to enrich (default: config value).
            enrichments: Override enrichment steps for this run.

        Returns:
            Enriched DataFrame with new columns per enrichment step.
        """
        text_col = text_column or self.config.text_column
        enrichers = self._enrichers

        if enrichments is not None:
            enrichers = []
            for name in enrichments:
                cls = self.ENRICHER_MAP.get(name)
                if cls is None:
                    raise ValueError(f"Unknown enrichment '{name}'")
                enrichers.append(cls(model=self.model))

        if text_col not in data.columns:
            raise KeyError(f"Column '{text_col}' not found in data")

        result = data.copy()
        total = len(result)

        for enricher in enrichers:
            logger.info("Running enrichment: %s on %d records", enricher.name, total)
            enriched_values = []

            for start in range(0, total, self.config.batch_size):
                batch = result[text_col].iloc[start : start + self.config.batch_size]
                batch_results = self._process_batch(batch, enricher)
                enriched_values.extend(batch_results)

            result[enricher.name] = enriched_values

        logger.info("Pipeline complete. %d records enriched.", total)
        return result

    def _process_batch(
        self, batch: pd.Series, enricher: BaseEnricher
    ) -> List[Any]:
        """Process a single batch through one enricher with retries."""
        for attempt in range(1, self.config.max_retries + 1):
            try:
                return enricher.process_batch(batch.tolist())
            except Exception as exc:
                logger.warning(
                    "Batch failed (attempt %d/%d): %s",
                    attempt,
                    self.config.max_retries,
                    exc,
                )
                if attempt == self.config.max_retries:
                    logger.error("Max retries reached. Filling with None.")
                    return [None] * len(batch)

        return [None] * len(batch)

    def add_custom_enricher(self, enricher: BaseEnricher) -> None:
        """Register a custom enricher to the pipeline."""
        self._enrichers.append(enricher)

    def describe(self) -> Dict[str, Any]:
        """Return pipeline configuration summary."""
        return {
            "model": type(self.model).__name__,
            "batch_size": self.config.batch_size,
            "enrichments": [e.name for e in self._enrichers],
            "max_retries": self.config.max_retries,
        }
