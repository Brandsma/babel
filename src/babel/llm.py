"""Minimal chat client for a local Ollama server.

Uses the native /api/chat endpoint rather than the OpenAI-compatible
one because only the native API accepts num_ctx; the OpenAI layer
runs at the server default (4096 tokens), which truncates long
episodes. Standard library only, so experiments run without
installing any packages.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request


class ChatClient:
    """Chat with one model behind an Ollama server."""

    def __init__(
        self,
        base_url: str,
        model: str,
        num_ctx: int = 16384,
        temperature: float = 0.7,
        timeout: float = 300.0,
        retries: int = 3,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.num_ctx = num_ctx
        self.temperature = temperature
        self.timeout = timeout
        self.retries = retries

    def chat(self, messages: list[dict], max_tokens: int = 250) -> str:
        """Send a message list, return the assistant reply text."""
        body = json.dumps(
            {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "num_ctx": self.num_ctx,
                    "num_predict": max_tokens,
                    "temperature": self.temperature,
                },
            }
        ).encode()
        request = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=body,
            headers={"Content-Type": "application/json"},
        )
        last_error: Exception | None = None
        for attempt in range(self.retries):
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = json.load(response)
                return payload["message"]["content"].strip()
            except (urllib.error.URLError, TimeoutError, KeyError) as error:
                last_error = error
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"Ollama request failed after {self.retries} attempts: {last_error}")
