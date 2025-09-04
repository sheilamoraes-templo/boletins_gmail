#!/usr/bin/env python3
"""
OpenRouterAIService — analyze_json helper
----------------------------------------
A small wrapper around OpenRouter's chat completions API that:
- Enforces JSON-mode prompting ("only return valid JSON")
- Retries on transient errors
- Optionally validates against a JSON Schema (if `jsonschema` is installed)

Env vars required:
  OPENROUTER_API_KEY   -> your key
  OPENROUTER_MODEL     -> e.g. "openai/gpt-4o-mini-2024-07-18" or another JSON-capable model
Optional:
  OPENROUTER_BASE_URL  -> defaults to https://openrouter.ai/api/v1
  OPENROUTER_REFERER   -> set your site/app URL if you have one (OpenRouter guideline)
  OPENROUTER_APP_TITLE -> name of your app (OpenRouter guideline)
"""
from __future__ import annotations

import os
import json
import time
import random
from typing import Any, Dict, Optional

import requests

try:
    import jsonschema  # type: ignore
except Exception:  # pragma: no cover
    jsonschema = None

JSON_SYSTEM = (
    "You are an analyzer that returns ONLY valid JSON, without text outside the JSON. "
    "If you're not sure, return your best effort within the schema."
)

class AIService:
    """Serviço de IA usando OpenRouter."""
    
    def __init__(self, model: Optional[str] = None, *, api_key: Optional[str] = None, base_url: Optional[str] = None) -> None:
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        self.model = model or os.environ.get("OPENROUTER_MODEL", "")
        self.base_url = base_url or os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
        if not self.api_key:
            raise RuntimeError("OPENROUTER_API_KEY not defined")
        if not self.model:
            raise RuntimeError("OPENROUTER_MODEL not defined")

        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        })
        # OpenRouter guidelines (optional but recommended)
        referer = os.environ.get("OPENROUTER_REFERER")
        app_title = os.environ.get("OPENROUTER_APP_TITLE")
        if referer:
            self.session.headers["HTTP-Referer"] = referer
        if app_title:
            self.session.headers["X-Title"] = app_title

    def _post_chat(self, messages: list[dict[str, str]], **kwargs) -> dict:
        url = f"{self.base_url}/chat/completions"
        payload = {"model": self.model, "messages": messages}
        payload.update(kwargs)
        resp = self.session.post(url, data=json.dumps(payload), timeout=60)
        resp.raise_for_status()
        return resp.json()

    def _extract_json(self, content: str) -> dict:
        # Try to parse pure JSON; if stray text appears, attempt to locate the first {...}
        try:
            return json.loads(content)
        except Exception:
            # crude fallback: find first '{' and last '}'
            start = content.find('{')
            end = content.rfind('}')
            if start != -1 and end != -1 and end > start:
                return json.loads(content[start:end+1])
            raise

    def _maybe_validate(self, data: dict, schema: dict) -> None:
        if jsonschema is None:
            return
        try:
            jsonschema.validate(data, schema)  # type: ignore
        except Exception as e:
            raise ValueError(f"JSON outside schema: {e}")

    def analyze_json(self, prompt: str, schema: dict, *, max_retries: int = 3) -> dict:
        backoff = 1.0
        for attempt in range(1, max_retries + 1):
            try:
                messages = [
                    {"role": "system", "content": JSON_SYSTEM},
                    {"role": "user", "content": (
                        "Follow this JSON Schema strictly and return ONLY valid JSON (no markdown):\n\n"
                        + json.dumps(schema, ensure_ascii=False)
                        + "\n\nInput:\n" + prompt
                    )},
                ]
                res = self._post_chat(messages, temperature=0.1)
                content = res.get("choices", [{}])[0].get("message", {}).get("content", "")
                data = self._extract_json(content)
                self._maybe_validate(data, schema)
                return data
            except Exception as e:
                if attempt == max_retries:
                    raise
                time.sleep(backoff + random.random() * 0.5)
                backoff *= 2
        raise RuntimeError("Unexpected failure in analyze_json")


# Alias para compatibilidade
OpenRouterAIService = AIService
