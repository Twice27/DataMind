"""
Model wrappers for DeepSeek and MiMo language model APIs.

Provides a unified interface for sending prompts and receiving completions
from different LLM backends.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import requests

logger = logging.getLogger(__name__)


class BaseModel(ABC):
    """Abstract base class for language model integrations."""

    def __init__(
        self,
        api_key: str,
        temperature: float = 0.1,
        max_tokens: int = 512,
        timeout: float = 60.0,
    ) -> None:
        self.api_key = api_key
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

    @abstractmethod
    def generate(self, prompt: str, **kwargs: Any) -> str:
        """Generate a text completion from a prompt."""

    def _post(self, url: str, payload: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """Send an HTTP POST request and return parsed JSON."""
        resp = requests.post(
            url, json=payload, headers=headers, timeout=self.timeout
        )
        resp.raise_for_status()
        return resp.json()


class DeepSeekModel(BaseModel):
    """
    DeepSeek API integration.

    Uses the OpenAI-compatible chat completions endpoint.
    """

    BASE_URL = "https://api.deepseek.com/v1/chat/completions"

    def __init__(
        self,
        api_key: str,
        model_name: str = "deepseek-chat",
        temperature: float = 0.1,
        max_tokens: int = 512,
        timeout: float = 60.0,
    ) -> None:
        super().__init__(api_key, temperature, max_tokens, timeout)
        self.model_name = model_name

    def generate(self, prompt: str, **kwargs: Any) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": kwargs.get("model_name", self.model_name),
            "messages": [{"role": "user", "content": prompt}],
            "temperature": kwargs.get("temperature", self.temperature),
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
        }
        data = self._post(self.BASE_URL, payload, headers)
        return data["choices"][0]["message"]["content"].strip()


class MiMoModel(BaseModel):
    """
    Xiaomi MiMo model integration.

    Uses an OpenAI-compatible API endpoint for MiMo inference.
    """

    DEFAULT_BASE_URL = "https://api.xiaomi.com/v1/chat/completions"

    def __init__(
        self,
        api_key: str,
        model_name: str = "mimo-7b-instruct",
        base_url: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 512,
        timeout: float = 60.0,
    ) -> None:
        super().__init__(api_key, temperature, max_tokens, timeout)
        self.model_name = model_name
        self.base_url = base_url or self.DEFAULT_BASE_URL

    def generate(self, prompt: str, **kwargs: Any) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": kwargs.get("model_name", self.model_name),
            "messages": [{"role": "user", "content": prompt}],
            "temperature": kwargs.get("temperature", self.temperature),
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
        }
        data = self._post(self.base_url, payload, headers)
        return data["choices"][0]["message"]["content"].strip()
