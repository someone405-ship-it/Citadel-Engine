# SPDX-License-Identifier: GPL-3.0-or-later
"""Allowlisted providers for Citadel Engine solo and dual-agent browser launch flow."""
CITADEL_PROVIDERS = {
    # Frontier chat (automatable)
    "claude": {"name": "Claude", "url": "https://claude.ai/new", "automatable": True, "tier": "frontier"},
    "chatgpt": {"name": "ChatGPT", "url": "https://chatgpt.com/", "automatable": True, "tier": "frontier"},
    "gemini": {"name": "Gemini", "url": "https://gemini.google.com/app", "automatable": True, "tier": "frontier"},
    "aistudio": {"name": "Google AI Studio", "url": "https://aistudio.google.com/prompts/new_chat", "automatable": True, "tier": "frontier"},
    "grok": {"name": "Grok", "url": "https://grok.com/", "automatable": True, "tier": "frontier"},
    "mistral": {"name": "Mistral Le Chat", "url": "https://chat.mistral.ai/", "automatable": True, "tier": "frontier"},
    "perplexity": {"name": "Perplexity", "url": "https://www.perplexity.ai/", "automatable": True, "tier": "frontier"},
    "copilot": {"name": "Microsoft Copilot", "url": "https://copilot.microsoft.com/", "automatable": True, "tier": "frontier"},
    # Strong open / regional
    "kimi": {"name": "Kimi", "url": "https://www.kimi.ai/", "automatable": True, "tier": "open"},
    "glm": {"name": "GLM / Zhipu", "url": "https://chat.z.ai/", "automatable": True, "tier": "open"},
    "qwen": {"name": "Qwen", "url": "https://chat.qwen.ai/", "automatable": True, "tier": "open"},
    "deepseek": {"name": "DeepSeek", "url": "https://chat.deepseek.com/", "automatable": True, "tier": "open"},
    "yi": {"name": "Yi / 01.AI", "url": "https://www.01.ai/", "automatable": False, "tier": "open"},
    "mimo": {"name": "Xiaomi MiMo", "url": "https://aistudio.xiaomimimo.com/", "automatable": True, "tier": "open"},
    # Aggregators / arena
    "openrouter": {"name": "OpenRouter", "url": "https://openrouter.ai/chat", "automatable": True, "tier": "aggregator"},
    "arena": {"name": "LMSYS Arena", "url": "https://arena.ai/text/direct", "automatable": True, "tier": "aggregator"},
    "poe": {"name": "Poe", "url": "https://poe.com/", "automatable": True, "tier": "aggregator"},
    "you": {"name": "You.com", "url": "https://you.com/", "automatable": True, "tier": "aggregator"},
    "huggingchat": {"name": "HuggingChat", "url": "https://huggingface.co/chat/", "automatable": True, "tier": "aggregator"},
    # Local / privacy
    "duckai": {"name": "Duck.ai", "url": "https://duck.ai/", "automatable": True, "tier": "privacy"},
    "ollama": {"name": "Ollama (local)", "url": "http://127.0.0.1:11434", "automatable": False, "tier": "local"},
    "lmstudio": {"name": "LM Studio (local)", "url": "http://127.0.0.1:1234", "automatable": False, "tier": "local"},
    # Manual / experimental
    "deepai": {"name": "DeepAI Chat", "url": "https://deepai.org/chat", "automatable": True, "tier": "experimental"},
    "freebuff": {"name": "Freebuff", "url": "https://freebuff.com/app", "automatable": False, "tier": "experimental"},
    "v0": {"name": "v0 (Vercel)", "url": "https://v0.dev/", "automatable": True, "tier": "experimental"},
    "cursor": {"name": "Cursor", "url": "https://cursor.com/", "automatable": False, "tier": "dev"},
    "windsurf": {"name": "Windsurf", "url": "https://windsurf.com/", "automatable": False, "tier": "dev"},
}
