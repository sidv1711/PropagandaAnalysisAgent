"""
Local LLM integration for the MVP using Ollama (http://localhost:11434).
Provides a minimal wrapper with graceful fallback.
"""

from __future__ import annotations

import requests
from typing import Optional


class OllamaLLM:
    def __init__(self, base_url: str = "http://localhost:11434", preferred_models: Optional[list[str]] = None):
        self.base_url = base_url.rstrip("/")
        self.preferred_models = preferred_models or [
            "llama3.1",  # prefer 3.1 if available
            "llama3",
        ]
        self.model: Optional[str] = None
        self.available: bool = False
        self._discover_model()

    def _discover_model(self) -> None:
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if resp.status_code != 200:
                return
            models = [m.get("name", "") for m in resp.json().get("models", [])]
            if not models:
                return
            # choose preferred if present, else first
            for pref in self.preferred_models:
                for m in models:
                    if pref in m:
                        self.model = m
                        self.available = True
                        return
            self.model = models[0]
            self.available = True
        except Exception:
            self.available = False

    def generate_explanation(self, claim_text, best_match) -> Optional[str]:
        if not self.available or not self.model:
            return None
        # Compose a concise, citation-style explanation using narrative metadata provided
        prompt = (
            "You are a fact-check assistant. Explain briefly why the claim is false, "
            "using the provided evidence and origin analysis. Use bullet points and keep it under 120 words.\n\n"
            f"Claim: {claim_text}\n"
            f"Detected narrative: {best_match.matched_narrative}\n"
            f"Evidence against: {best_match.evidence_against}\n"
            f"Origin analysis: {best_match.source_analysis}\n\n"
            "Answer:"
        )
        try:
            resp = requests.post(
                f"{self.base_url}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
                timeout=20,
            )
            if resp.status_code != 200:
                return None
            data = resp.json()
            text = data.get("response") or data.get("text")
            return text.strip() if text else None
        except Exception:
            return None


