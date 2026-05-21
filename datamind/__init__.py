"""
DataMind — AI-Powered Data Enrichment Engine

An ETL pipeline that enriches raw data using DeepSeek and MiMo
language models for classification, entity extraction, and sentiment analysis.
"""

__version__ = "0.1.0"
__author__ = "Twice27"

from datamind.pipeline import EnrichmentPipeline
from datamind.models import DeepSeekModel, MiMoModel
from datamind.connectors import CSVConnector, JSONConnector, APIConnector
from datamind.enrichers import Classifier, EntityExtractor, SentimentAnalyzer

__all__ = [
    "EnrichmentPipeline",
    "DeepSeekModel",
    "MiMoModel",
    "CSVConnector",
    "JSONConnector",
    "APIConnector",
    "Classifier",
    "EntityExtractor",
    "SentimentAnalyzer",
]
