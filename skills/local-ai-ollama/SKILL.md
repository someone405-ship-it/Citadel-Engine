---
id: "local-ai-ollama"
name: "Local AI and Ollama Engineering"
category: "Scripting"
tagline: "Configure Ollama and local OpenAI-compatible inference, select quantized models sensibly, and troubleshoot local model services."
description: "Use when connecting local AI models, Ollama, llama.cpp, local model APIs, model discovery, local chat, offline inference, hardware-aware model selection, or API-compatible local endpoints."
keywords: "local AI, Ollama, llama.cpp, GGUF, local model, offline, localhost, 11434, OpenAI compatible, quantization, Q4, RAM, VRAM, CPU inference, model list, chat completions"
enabled: true
mode: always
builtin: false
---
# Local AI and Ollama engineering

## Connection standards

- The default local Ollama OpenAI-compatible base URL is `http://localhost:11434/v1`; the local Ollama API root is `http://localhost:11434/api`.
- Use `/v1/models` for OpenAI-compatible discovery and `/api/tags` as the Ollama-specific fallback. Use `/v1/chat/completions` only with models listed by that server or a model ID the user has installed.
- A local Ollama server does not need a cloud API key. Never send local prompts to a remote endpoint as an automatic fallback without the user's explicit choice.
- Report connection, model discovery, generation, and tool-call capabilities as separate states. A healthy `/api/tags` endpoint does not prove a model can perform tool calls or accept images.

## Hardware-aware selection

- Inspect available system RAM, VRAM, CPU/GPU backend, and storage before recommending a model. Quantized model file size is not equal to total runtime memory; KV cache and context length add memory pressure.
- For an 8 GB low-power system, prefer `qwen2.5-coder:1.5b` (about 986 MB at Q4_K_M) as a practical coding starter, or `qwen2.5-coder:0.5b` for a lighter fallback. `qwen3:0.6b` is another small general-purpose option. These model file sizes are not the total runtime-memory requirement; context/KV cache and the operating system also need RAM. Avoid 7B+ defaults on 8 GB systems. Larger 3B/7B options should be explicitly selected only after checking free RAM and expected context length.
- Keep one local model loaded at a time on constrained hardware. Use shorter context, smaller batch sizes, and CPU offload only where the runtime supports them.
- Explain latency tradeoffs honestly. A small local model is useful for short edits, summaries, and offline assistance but may be less reliable for complex multi-step Roblox engineering than a stronger hosted model.

## Troubleshooting sequence

1. Check whether the app is listening on `127.0.0.1:11434` and whether `ollama list` returns installed models.
2. Test `GET /api/tags` and `GET /v1/models` independently.
3. Send a one-message `/v1/chat/completions` request with a short output limit.
4. If the endpoint is healthy but the model fails, check the exact model tag, whether it has been pulled, model load memory, and Ollama logs.
5. Do not silently change the user's configured endpoint, delete models, or pull multi-gigabyte weights. Explain the download size and ask before large or destructive actions.

## Privacy and reliability

- Local inference keeps prompt processing on the user's own machine only when the selected endpoint is actually local. Do not call a cloud gateway local.
- Never expose local server ports publicly by default. Keep bind addresses on localhost unless the user deliberately configures trusted LAN access.
- Do not log prompts or authorization headers in diagnostics.
