from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AzureLLMConfig:
    provider: str
    endpoint: str
    api_key: str
    model_name: str
    api_version: str = "2024-12-01-preview"
    temperature: float = 0.1
    max_tokens: int = 2000

    @staticmethod
    def from_env() -> "AzureLLMConfig":
        provider = os.getenv("AZURE_LLM_PROVIDER", "anthropic_azure")
        endpoint = os.getenv(
            "AZURE_LLM_ENDPOINT",
            "https://ngs-rnd-oai-resource.services.ai.azure.com/anthropic",
        )
        model_name = os.getenv("AZURE_LLM_MODEL", "claude-opus-4-6")
        # supports both generic and service-specific key names
        api_key = (
            os.getenv("AZURE_LLM_API_KEY", "")
            or os.getenv("ANTHROPIC_AZURE_API_KEY", "")
            or os.getenv("AZURE_OPENAI_API_KEY", "")
        )
        return AzureLLMConfig(
            provider=provider,
            endpoint=endpoint,
            api_key=api_key,
            model_name=model_name,
            api_version=os.getenv("AZURE_LLM_API_VERSION", "2024-12-01-preview"),
            temperature=float(os.getenv("AZURE_LLM_TEMPERATURE", "0.1")),
            max_tokens=int(os.getenv("AZURE_LLM_MAX_TOKENS", "2000")),
        )

    def validate(self) -> None:
        missing = []
        if not self.endpoint:
            missing.append("AZURE_LLM_ENDPOINT")
        if not self.api_key:
            missing.append("AZURE_LLM_API_KEY/ANTHROPIC_AZURE_API_KEY")
        if not self.model_name:
            missing.append("AZURE_LLM_MODEL")
        if missing:
            raise ValueError(f"Missing required LLM settings: {', '.join(missing)}")
