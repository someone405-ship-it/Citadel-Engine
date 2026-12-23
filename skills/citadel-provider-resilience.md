---
id: citadel-provider-resilience
name: "Provider Resilience and Safe Rate Limits"
category: "AI Engineering"
tagline: "Handle model provider limits without account evasion or duplicate requests."
enabled: true
mode: always
builtin: true
---
# Provider Resilience and Safe Rate Limits

## Safe behavior
Respect provider terms and documented rate limits. For consumer DeepSeek and Freebuff tabs, remain manual-only: no automatic submission, hidden retries, refresh loops, CAPTCHA bypass, proxy rotation or account/key rotation. Preserve manual human use.

## API calls
Use bounded concurrency, sensible request size limits, explicit timeouts and provider-specific retry policies. Honor `Retry-After`. Surface 429, 403, quota and authentication responses clearly. Do not automatically replay a request after an ambiguous timeout unless it is idempotent and the provider contract allows it. Avoid changing unrelated providers' behavior.

## Observability
Log provider ID, request category, latency, HTTP status and a redacted error code; never log API secrets or full sensitive prompts. Show the user whether the task can safely resume. Keep a single clear retry control when human decision is required.
