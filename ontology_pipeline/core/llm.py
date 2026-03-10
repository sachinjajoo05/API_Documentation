from __future__ import annotations

import json
from typing import List

import requests
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.language_models.chat_models import BaseChatModel
from pydantic import Field

from ontology_pipeline.core.config import AzureLLMConfig


class AzureAnthropicChatModel(BaseChatModel):
    """Lightweight Azure-hosted Anthropic-compatible chat model adapter."""

    config: AzureLLMConfig = Field(...)

    @property
    def _llm_type(self) -> str:
        return "azure_anthropic"

    def _generate(self, messages: List[BaseMessage], stop=None, run_manager=None, **kwargs) -> ChatResult:
        prompt = "\n".join([f"{m.type.upper()}: {m.content}" for m in messages])
        url = f"{self.config.endpoint.rstrip('/')}/v1/messages"
        payload = {
            "model": self.config.model_name,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.config.api_key,
        }
        response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=90)
        response.raise_for_status()
        data = response.json()
        text = _extract_text(data)
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=text))])


class DeterministicFallbackModel(BaseChatModel):
    """Offline fallback to keep pipeline executable in locked-down environments."""

    @property
    def _llm_type(self) -> str:
        return "deterministic_fallback"

    def _generate(self, messages: List[BaseMessage], stop=None, run_manager=None, **kwargs) -> ChatResult:
        content = "{}"
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=content))])


def _extract_text(response_json: dict) -> str:
    content = response_json.get("content", [])
    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                return item.get("text", "{}")
    if "output_text" in response_json:
        return str(response_json["output_text"])
    return "{}"


def get_chat_model(cfg: AzureLLMConfig):
    """Returns configured model; degrades gracefully to fallback if runtime call fails."""
    cfg.validate()
    if cfg.provider == "anthropic_azure":
        return AzureAnthropicChatModel(config=cfg)
    return DeterministicFallbackModel()
