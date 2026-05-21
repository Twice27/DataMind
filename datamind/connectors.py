"""
Data source connectors.

Provides a unified interface for loading data from CSV files,
JSON files, and REST APIs into pandas DataFrames.
"""

from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import requests

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """Abstract base for data connectors."""

    @abstractmethod
    def load(self) -> pd.DataFrame:
        """Load data into a DataFrame."""

    @abstractmethod
    def save(self, data: pd.DataFrame) -> None:
        """Persist a DataFrame."""


class CSVConnector(BaseConnector):
    """Read/write CSV files."""

    def __init__(
        self,
        path: str,
        encoding: str = "utf-8",
        delimiter: str = ",",
        read_kwargs: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.path = Path(path)
        self.encoding = encoding
        self.delimiter = delimiter
        self.read_kwargs = read_kwargs or {}

    def load(self) -> pd.DataFrame:
        logger.info("Loading CSV: %s", self.path)
        df = pd.read_csv(
            self.path,
            encoding=self.encoding,
            sep=self.delimiter,
            **self.read_kwargs,
        )
        logger.info("Loaded %d rows, %d columns", len(df), len(df.columns))
        return df

    def save(self, data: pd.DataFrame) -> None:
        logger.info("Saving CSV: %s", self.path)
        data.to_csv(self.path, index=False, encoding=self.encoding)


class JSONConnector(BaseConnector):
    """Read/write JSON or JSONL files."""

    def __init__(
        self,
        path: str,
        orient: str = "records",
        lines: bool = False,
    ) -> None:
        self.path = Path(path)
        self.orient = orient
        self.lines = lines

    def load(self) -> pd.DataFrame:
        logger.info("Loading JSON: %s", self.path)
        if self.lines:
            df = pd.read_json(self.path, lines=True)
        else:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            df = pd.DataFrame(data)
        logger.info("Loaded %d rows, %d columns", len(df), len(df.columns))
        return df

    def save(self, data: pd.DataFrame) -> None:
        logger.info("Saving JSON: %s", self.path)
        data.to_json(self.path, orient=self.orient, lines=self.lines)


class APIConnector(BaseConnector):
    """Fetch data from a REST API endpoint."""

    def __init__(
        self,
        url: str,
        method: str = "GET",
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        json_key: Optional[str] = None,
        timeout: float = 30.0,
    ) -> None:
        self.url = url
        self.method = method.upper()
        self.headers = headers or {}
        self.params = params or {}
        self.json_key = json_key
        self.timeout = timeout

    def load(self) -> pd.DataFrame:
        logger.info("Fetching API: %s %s", self.method, self.url)
        resp = requests.request(
            self.method,
            self.url,
            headers=self.headers,
            params=self.params,
            timeout=self.timeout,
        )
        resp.raise_for_status()
        payload = resp.json()

        if self.json_key:
            payload = payload[self.json_key]

        df = pd.DataFrame(payload)
        logger.info("Loaded %d rows from API", len(df))
        return df

    def save(self, data: pd.DataFrame) -> None:
        logger.info("POSTing %d records to %s", len(data), self.url)
        records = data.to_dict(orient="records")
        resp = requests.post(
            self.url,
            headers={**self.headers, "Content-Type": "application/json"},
            json=records,
            timeout=self.timeout,
        )
        resp.raise_for_status()
