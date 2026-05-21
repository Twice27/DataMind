#!/usr/bin/env python3
"""
Example: Enrich a CSV file with AI classification and sentiment analysis.

Usage:
    export DEEPSEEK_API_KEY="sk-..."
    python examples/enrich_csv.py
"""

import logging
import os
import sys

# Add parent dir to path so datamind is importable without install
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datamind.pipeline import EnrichmentPipeline, PipelineConfig
from datamind.models import DeepSeekModel
from datamind.connectors import CSVConnector

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main() -> None:
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        print("Error: Set DEEPSEEK_API_KEY environment variable.")
        sys.exit(1)

    # ── Model ─────────────────────────────────────────────────────────
    model = DeepSeekModel(api_key=api_key, temperature=0.1)

    # ── Pipeline ──────────────────────────────────────────────────────
    config = PipelineConfig(
        batch_size=16,
        enrichments=["classify", "sentiment"],
        text_column="text",
    )
    pipeline = EnrichmentPipeline(model=model, config=config)

    # ── Load data ─────────────────────────────────────────────────────
    # Create sample data if no CSV exists
    sample_path = "sample_data.csv"
    if not os.path.exists(sample_path):
        import pandas as pd

        df = pd.DataFrame(
            {
                "text": [
                    "Apple announced a new iPhone model today.",
                    "The patient recovered well after surgery.",
                    "Team wins championship in overtime thriller.",
                    "Stock market rallies on strong earnings reports.",
                ]
            }
        )
        df.to_csv(sample_path, index=False)
        print(f"Created sample file: {sample_path}")

    connector = CSVConnector(sample_path)
    df = connector.load()

    # ── Enrich ────────────────────────────────────────────────────────
    enriched = pipeline.enrich(df)

    # ── Output ────────────────────────────────────────────────────────
    print("\n--- Enriched Data ---")
    print(enriched.to_string(index=False))

    # Save
    output_path = "enriched_output.csv"
    connector_out = CSVConnector(output_path)
    connector_out.save(enriched)
    print(f"\nSaved to {output_path}")


if __name__ == "__main__":
    main()
