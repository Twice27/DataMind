# 🧠 DataMind

**AI-Powered Data Enrichment Engine**

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/Twice27/DataMind.svg)](https://github.com/Twice27/DataMind/stargazers)
[![GitHub Issues](https://img.shields.io/github/issues/Twice27/DataMind.svg)](https://github.com/Twice27/DataMind/issues)

---

DataMind is an AI-powered Extract-Transform-Load (ETL) pipeline that enriches raw data using state-of-the-art language models. It leverages **DeepSeek** and **MiMo** models for intelligent data classification, entity extraction, and sentiment analysis — turning messy datasets into structured, actionable insights.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      DataMind Engine                    │
│                                                         │
│  ┌──────────┐   ┌──────────────┐   ┌──────────────┐    │
│  │ Extract   │──▶│  Transform   │──▶│    Load      │    │
│  │           │   │              │   │              │    │
│  │ • CSV     │   │ • Classify   │   │ • CSV        │    │
│  │ • JSON    │   │ • Extract    │   │ • JSON       │    │
│  │ • API     │   │ • Sentiment  │   │ • Database   │    │
│  └──────────┘   └──────┬───────┘   └──────────────┘    │
│                         │                               │
│                  ┌──────▼───────┐                       │
│                  │  AI Models   │                       │
│                  │              │                       │
│                  │ • DeepSeek   │                       │
│                  │ • MiMo       │                       │
│                  └──────────────┘                       │
└─────────────────────────────────────────────────────────┘
```

## ✨ Features

- **Multi-source connectors** — Ingest data from CSV, JSON, and REST APIs
- **AI Classification** — Automatically categorize records using DeepSeek/MiMo
- **Entity Extraction** — Pull structured entities (people, orgs, locations, dates) from unstructured text
- **Sentiment Analysis** — Score text sentiment with fine-grained labels
- **Batch processing** — Efficient pipeline for large datasets with configurable batch size
- **Model-agnostic** — Swap between DeepSeek and MiMo models via config
- **Extensible** — Add custom enrichers by implementing a simple interface

## 🚀 Quick Start

### Installation

```bash
pip install git+https://github.com/Twice27/DataMind.git
```

Or install from source:

```bash
git clone https://github.com/Twice27/DataMind.git
cd DataMind
pip install -e .
```

### Basic Usage

```python
from datamind.pipeline import EnrichmentPipeline
from datamind.connectors import CSVConnector
from datamind.models import DeepSeekModel

# Initialize model
model = DeepSeekModel(api_key="your-api-key")

# Build pipeline
pipeline = EnrichmentPipeline(model=model)

# Load data
connector = CSVConnector("data/customers.csv")
df = connector.load()

# Enrich
enriched = pipeline.enrich(
    df,
    text_column="description",
    enrichments=["classify", "entities", "sentiment"]
)

print(enriched.head())
```

### CLI Usage

```bash
# Enrich a CSV file
datamind enrich input.csv --output enriched.csv --enrichments classify,sentiment

# Use MiMo model
datamind enrich data.json --model mimo --api-key $MIMO_API_KEY
```

## 📖 Module Overview

| Module | Purpose |
|---|---|
| `datamind.pipeline` | Core ETL orchestration and enrichment flow |
| `datamind.enrichers` | Enrichment strategies: classification, entity extraction, sentiment |
| `datamind.models` | Model wrappers for DeepSeek and MiMo APIs |
| `datamind.connectors` | Data source/sink connectors (CSV, JSON, API) |

## 🔧 Configuration

```python
from datamind.models import DeepSeekModel, MiMoModel

# DeepSeek (default)
model = DeepSeekModel(
    api_key="sk-...",
    model_name="deepseek-chat",
    temperature=0.1,
    max_tokens=512
)

# MiMo
model = MiMoModel(
    api_key="sk-...",
    model_name="mimo-7b-instruct",
    temperature=0.0
)
```

## 📊 Example Output

| text | classification | entities | sentiment |
|---|---|---|---|
| "Great product, fast shipping" | product_review | ["product", "shipping"] | positive (0.94) |
| "Acme Corp raised $50M" | finance_news | ["Acme Corp", "$50M"] | positive (0.78) |

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) or open an issue.

## 📜 License

MIT License — see [LICENSE](LICENSE).

## 🙏 Acknowledgments

Built on [DeepSeek](https://deepseek.com) and [MiMo](https://github.com/XiaomiMiMo/MiMo) models.
