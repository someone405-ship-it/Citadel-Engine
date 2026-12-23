# LUMA CASTLE 5.2 — Product plan and implementation record

## Product direction

Build a complete private AI citadel for one owner: an operational dashboard, remote model router, durable workspace tools and a security center with real layered bot/abuse controls. Preserve the existing single-owner data model rather than implying multi-tenant SaaS support.

## Prioritized plan

### P0 — Security and account protection
- Server-verified Turnstile on login, first-run owner setup and recovery.
- Strict challenge binding: successful Siteverify result, exact `auth` action and non-empty hostname; production requires the configured expected hostname.
- Honeypot screening and atomic database-backed throttles for authentication and expensive generation routes.
- HMAC-keyed client fingerprints in security telemetry; never persist raw IP addresses.
- Cross-origin write protection, CSP, HSTS, request-size guard, HttpOnly/SameSite session cookie and session-version revocation.
- 90-day security-event retention and private Security Center APIs.
- Operator runbook for Cloudflare WAF / edge rate-limit configuration.

### P1 — Operations and owner experience
- Screenshot-inspired responsive dashboard with operational rails, agent status, model routing, diagnostics and analytics.
- Persistent conversations, export/search/pinning, models, skills, prompts/playbooks, plugins, notes, tasks, reports and workspace backups.
- Security event filter and JSON export for incident review.
- Clear setup flow and release/upgrade documentation.

### P2 — Production readiness
- PostgreSQL for cloud persistence; local SQLite only for development.
- Authenticated private Hugging Face model workers and server-side secrets.
- Test coverage for auth, challenge validation, throttling, privacy redaction, workspace features and deployment config.
- Staging verification and documented rollback steps.

## Implemented in 5.2.0

| Area | Change | Evidence |
|---|---|---|
| Bot challenge | Require exact `auth` action and a non-empty hostname; require expected hostname in production | Strict positive/negative Siteverify tests |
| Privacy | Use HMAC-based subject fingerprints and send the configured client IP to Siteverify only as optional validation metadata | Fingerprint key-change test; redaction test |
| Log lifecycle | Prune security events older than 90 days during shared limiter cleanup | Retention cleanup in DB-backed limiter |
| Security Center | Filter events by category; export currently filtered, redacted events as JSON | UI route and endpoint regression tests |
| Browser posture | Add `X-Robots-Tag: noindex, nofollow, noarchive` | Header regression test |
| Edge guidance | Add a Cloudflare WAF / rate-limit runbook with conservative starter rules and bypass caveats | `cloudflare/WAF_RULES.md` |
| Bot defense | Require server-verified Turnstile and exact hostname in production; rate-limit password change attempts | Startup config and regression tests |
| Request limits | Enforce actual streamed request body size, including chunked requests without a declared length | ASGI middleware regression test |
| Regression | Test auth throttles before Siteverify, password-change throttles, chunked body caps, privacy redaction, strict challenge semantics and workspace features | 39 passing tests |

## Explicit scope limits

- LUMA CASTLE remains a single-owner private workspace, not a multi-user hosted SaaS product.
- Turnstile and Cloudflare WAF require configuration in the owner's external accounts; production now refuses to start without Turnstile secrets and hostname.
- No email sender, WebAuthn/passkey or TOTP MFA is included.
- No automatic IP banning or heuristic behavior detector is enabled; false-positive lockouts would be harmful without a recovery/appeal workflow.
- No claim is made that application code can stop volumetric DDoS.
- No independent penetration test has been performed.
- Real Hugging Face inference and live Cloudflare challenge require the owner's credentials and are not covered by offline mocks.
