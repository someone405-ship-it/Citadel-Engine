---
id: "ai-provider-reliability"
name: "AI Provider Reliability and Key Safety"
category: "Scripting"
tagline: "Build robust BYOK integrations for Groq, DeepSeek, OpenAI-compatible APIs, and other model gateways without exposing secrets or abusing rate limits."
description: "Use when integrating API keys, Groq, DeepSeek API, OpenAI-compatible providers, model discovery, 401/403/429 troubleshooting, retries, provider outages, or credential storage."
keywords: "Groq, DeepSeek API, API key, BYOK, 401, 403, 429, rate limit, Retry-After, concurrency, secret storage, DPAPI, keyring, provider adapter, OpenAI compatible, model discovery"
enabled: true
mode: always
builtin: false
---
# AI provider reliability and key safety

## Provider adapters

- Keep provider-specific behavior inside adapters. A user-configurable provider record should contain a protocol, base URL, model IDs, and a reference to a credential stored by the operating system—not a plaintext key returned to the frontend.
- DeepSeek's current OpenAI-compatible base URL is `https://api.deepseek.com`. Its currently documented model IDs include `deepseek-flash` and `deepseek-v4-pro`; verify current official documentation before hardcoding model catalog assumptions.
- Groq's OpenAI-compatible API uses `https://api.groq.com/openai/v1`. Discover models from the provider endpoint when possible; never assume a model ID is still enabled for every account.
- Local Ollama is a separate local endpoint and usually needs no cloud key. Make local vs hosted providers obvious in the UI.

## Secret handling

- Never put raw API keys in renderer state, UI responses, logs, crash reports, screenshots, exported backups, or diagnostic payloads.
- Prefer Windows DPAPI, macOS Keychain, or Linux Secret Service/keyring. If no secure OS store is available, fail clearly instead of quietly writing a new key in plaintext.
- On edit, do not send a saved key back to the browser. A blank key field means “keep the existing credential”; require a separate explicit action to clear it.
- Mask credentials in UI status and never test a key against an unrelated provider.

## Rate limits and bans

- Never attempt to evade account bans, CAPTCHAs, provider restrictions, or enforcement using proxies, account rotation, key rotation, browser fingerprint changes, or disguised automation.
- Do not automate consumer web chat pages as a substitute for their official developer API. For Citadel Engine agent/tool use, connect to the provider's documented API using an API key and comply with the applicable terms.
- Treat HTTP 429 as a stop signal. Return the error to the user, honor a documented `Retry-After` value, reduce request concurrency, shorten context/output, and wait before another request. Do not immediately resend the same request or fan out across keys.
- Do not retry 401 or 403. Ask the user to verify API billing, account status, key permissions, endpoint, model availability, and provider error details.
- Retry only safe transient transport failures or selected 5xx statuses with bounded backoff. Do not replay an uncertain mutating operation.

## Honest diagnostics

Report the endpoint, model ID, status code, latency, and a redacted error message. Distinguish invalid key, permission denial, account restriction, model unavailable, quota exhaustion, concurrency limit, and network error. Do not promise that switching clients or using a different key will remove an account-level restriction.
