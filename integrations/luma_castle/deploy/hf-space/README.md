---
title: LUMA CASTLE Model Worker
emoji: 🜁
colorFrom: gray
colorTo: purple
sdk: gradio
sdk_version: 5.49.1
python_version: 3.10.13
app_file: app.py
pinned: false
---

# LUMA CASTLE Model Worker

A Gradio API worker designed for Hugging Face ZeroGPU. Set the Space hardware to ZeroGPU and add the `MODEL_ID` Space variable, for example `Qwen/Qwen2.5-1.5B-Instruct`.

The API endpoint `/chat` accepts a message, prior message history, system prompt, temperature and max-new-token limit. The LUMA CASTLE backend calls it using `gradio_client`.

Use a model repository you have permission to access. Review its model card and license. Never put Hugging Face tokens in this Space's public source code; use Space secrets only when needed.

## Required Space secrets

Before starting the Space, add these values under **Settings → Variables and secrets**:

**Variables**
- `MODEL_ID`: the public model repository ID to load, for example `Qwen/Qwen2.5-1.5B-Instruct`.

**Secrets**
- `WORKER_USERNAME`: a private service username (for example `luma-service`).
- `WORKER_PASSWORD`: a randomly generated password of at least 20 characters.
- `HF_TOKEN`: optional, only when the model repository itself is private or gated.

The Gradio app uses HTTP basic authentication. Add the same `WORKER_USERNAME` and `WORKER_PASSWORD` to the Render service as `HF_SPACE_USERNAME` and `HF_SPACE_PASSWORD`. Do not put these values in source files or commit them.
