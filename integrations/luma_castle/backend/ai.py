from __future__ import annotations

import os
import re
from functools import lru_cache
from typing import Any

from gradio_client import Client


@lru_cache(maxsize=16)
def _client(space_id: str, token: str, username: str, password: str):
    """Cache Gradio clients by endpoint and authentication material.

    The Hugging Face token authenticates access to private Spaces; Gradio basic
    auth protects a public Space's inference endpoint from casual GPU abuse.
    """
    auth = (username, password) if username and password else None
    return Client(space_id, token=token or None, auth=auth, verbose=False)


def _credentials() -> tuple[str, str, str]:
    return (
        os.getenv("HF_TOKEN", "").strip(),
        os.getenv("HF_SPACE_USERNAME", "").strip(),
        os.getenv("HF_SPACE_PASSWORD", "").strip(),
    )


def configured_models() -> list[dict[str, str]]:
    """Return models configured through environment variables."""
    definitions = [
        ("qwen-general", "Qwen General", "General chat, explanations and writing", "HF_SPACE_QWEN"),
        ("qwen-coder", "Qwen Coder", "Programming, debugging and code review", "HF_SPACE_CODER"),
        ("gemma", "Gemma", "General-purpose assistant", "HF_SPACE_GEMMA"),
        ("llama", "Llama", "General-purpose open-weight model", "HF_SPACE_LLAMA"),
        ("deepseek", "DeepSeek", "Reasoning and coding model", "HF_SPACE_DEEPSEEK"),
    ]
    output = []
    for key, name, description, env_key in definitions:
        space_id = os.getenv(env_key, "").strip()
        if space_id:
            output.append({"id": key, "name": name, "description": description, "space_id": space_id, "provider": "huggingface_space"})
    return output


def call_space(space_id: str, message: str, history: list[dict[str, str]], system_prompt: str,
               temperature: float = 0.7, max_new_tokens: int = 512) -> str:
    """Call a Gradio Space that exposes api_name='/chat'."""
    token, username, password = _credentials()
    client = _client(space_id, token, username, password)
    result: Any = client.predict(
        message,
        history,
        system_prompt,
        float(temperature),
        int(max_new_tokens),
        api_name="/chat",
    )
    # The companion Space returns its updated chatbot history. Accept either
    # that format or a direct text return so small endpoint variations are safe.
    if isinstance(result, str):
        return result.strip()
    if isinstance(result, (tuple, list)):
        for part in reversed(result):
            if isinstance(part, str) and part.strip():
                return part.strip()
        for part in result:
            if isinstance(part, list) and part:
                last = part[-1]
                if isinstance(last, dict) and last.get("role") == "assistant":
                    return str(last.get("content", "")).strip()
                if isinstance(last, (tuple, list)) and len(last) > 1:
                    return str(last[1]).strip()
    return str(result).strip()


def extract_json(text: str) -> dict:
    """Parse strict JSON or recover the first JSON object from model output."""
    import json
    try:
        value = json.loads(text)
        if isinstance(value, dict):
            return value
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise ValueError("The model did not return a JSON object.")
    value = json.loads(match.group(0))
    if not isinstance(value, dict):
        raise ValueError("The model returned an invalid object.")
    return value


def inspect_space(space_id: str) -> dict[str, Any]:
    """Inspect a Hugging Face Gradio Space without exposing credentials."""
    token, username, password = _credentials()
    client = _client(space_id, token, username, password)
    api_info = client.view_api(print_info=False)
    named = {}
    if isinstance(api_info, dict):
        named = api_info.get("named_endpoints") or {}
    elif hasattr(api_info, "named_endpoints"):
        named = getattr(api_info, "named_endpoints") or {}
    endpoint_names = list(named.keys()) if isinstance(named, dict) else []
    return {
        "chat_endpoint": "/chat" in endpoint_names,
        "endpoints": endpoint_names[:40],
        "space_id": space_id,
    }
