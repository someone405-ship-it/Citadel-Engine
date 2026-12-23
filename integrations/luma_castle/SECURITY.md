# LUMA CASTLE 5.2 — Security and deployment posture

## Scope

LUMA CASTLE is a private, single-owner workspace. It is not multi-tenant SaaS and has not undergone an independent penetration test. The security controls described here are implemented controls, not a guarantee of immunity from compromise or denial-of-service.

## Authentication

- Production startup refuses an unprotected deployment and requires a strong `APP_SECRET_KEY`, a valid owner access mode, PostgreSQL and Gradio worker credentials.
- First-run registration is restricted by `OWNER_SETUP_KEY`; after the first owner exists, public registration is disabled.
- Owner passwords are stored as PBKDF2-HMAC-SHA256 hashes with unique salts; current policy requires 14+ characters and a mix of at least three character classes. Unknown owner email attempts still perform a dummy password-hash verification to reduce timing-based account enumeration.
- Signed owner cookies are HttpOnly, SameSite=Lax and Secure in production.
- Absolute session lifetime defaults to 12 hours (`SESSION_MAX_AGE_SECONDS`); the server clamps the setting to 15 minutes–14 days.
- Password rotation/recovery increments `session_version` and invalidates earlier owner sessions.
- Owner recovery uses `OWNER_SETUP_KEY` because no outbound email service is configured. Anyone who obtains it can reset owner access; protect it like a master key.

## Bot and abuse resistance

1. **Cloudflare Turnstile (mandatory in production):** configure `TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY` and `TURNSTILE_EXPECTED_HOSTNAME`. The browser submits a token; the backend calls `https://challenges.cloudflare.com/turnstile/v0/siteverify` with a four-second timeout. Server-side validation is mandatory; the backend requires success, exact `auth` action and a non-empty hostname, then compares it to the configured hostname. Production refuses to start if Turnstile is enabled without an expected hostname. Expired, replayed and forged tokens are rejected by Siteverify.
2. **Honeypot:** authentication forms contain a hidden trap field. Non-empty submissions are rejected and a redacted security event is written.
3. **Persistent fixed-window throttles:** sign-in, registration, recovery and expensive model/draft requests use atomic PostgreSQL/SQLite upserts. Counters survive process restarts and are shared between application workers when using one database.
4. **Security event stream:** failed sign-ins, challenge failures, honeypot trips and rate-limit blocks are visible in the authenticated Security Center. Client identifiers are keyed hashes; raw IP addresses are not stored in `SecurityEvent`.
5. **Proxy IP trust is opt-in:** by default, the app uses the direct ASGI peer address and does not trust arbitrary `X-Forwarded-For`. Set `TRUST_CLOUDFLARE_PROXY=true` only when the app is exclusively reached through your Cloudflare proxy; then it uses a syntactically valid `CF-Connecting-IP` address.

Turnstile's client widget alone is not protection: the backend Siteverify step is what completes validation. Use a production widget restricted to your hostname and rotate the secret if it is exposed.

## Network / browser protection

- Same-origin checks reject cross-origin state-changing API requests.
- CSP limits script, frame and network origins; Cloudflare challenge origins are allowed only for Turnstile integration.
- HSTS is sent in production; frame denial, nosniff, referrer policy, permissions policy and cross-origin isolation headers are set.
- API responses are no-store.
- API request bodies are capped at 5 MB while streaming, including requests without `Content-Length` or using chunked transfer; restore has a separate 30 MB streaming ceiling. Declared lengths are rejected early. Edge/WAF limits should also be configured for volumetric traffic.
- No arbitrary model output or user-provided plugin code is evaluated by the backend.

## Edge / DDoS protection

Application-level checks cannot absorb a large distributed volumetric attack. For an internet-facing custom domain:

- Proxy the hostname through Cloudflare.
- Enable managed WAF / bot protections and create rate-limit rules for `/api/auth/*`, `/api/chat`, and model/skill/plugin/playbook generation routes.
- Configure a Turnstile widget restricted to the production hostname.
- If enabling `TRUST_CLOUDFLARE_PROXY`, route all inbound traffic through Cloudflare and avoid exposing a directly reachable origin path that bypasses it. Render's default `onrender.com` hostname may remain reachable unless you separately control or redirect access to it.
- Keep server-side rate limits enabled; edge rules are an additional layer, not a replacement.

## Credentials and model workers

- Store `APP_SECRET_KEY`, `OWNER_SETUP_KEY`, `DATABASE_URL`, Hugging Face tokens, worker username/password and Turnstile secret only in hosting-provider secret settings.
- Never expose provider credentials in browser JavaScript or public repositories.
- Use distinct owner and model-worker passwords. Use 20+ random characters for worker passwords.
- Prefer private Spaces if inference source must remain private. Public Spaces expose their source and may have public UI access.

## Data, logs and backups

- PostgreSQL is required for cloud persistence; local SQLite is for development only.
- The workspace backup includes business/workspace records and normal audit history but excludes owner credentials, session versions, API secrets and rate-limit state.
- Security events retain HMAC-redacted subjects, paths and concise event details for up to 90 days. They are operational telemetry, not a full WAF or forensic log.
- Backups use SHA-256 to detect accidental corruption; the checksum is not encryption or a digital signature.
- Store backups privately and test restore against a staging database.

- Password-change verification has a database-backed limit of five attempts per client per 15-minute window.

## Not included in this release

- Email verification or email-based password recovery.
- WebAuthn/passkeys or TOTP multi-factor authentication.
- Multi-tenant organizations, role-based access for multiple user accounts, or invitations.
- Redis-backed multi-region rate limiting (PostgreSQL counters are used here).
- A background anomaly detector or automated IP-ban system.
- An external independent security assessment / penetration test.

## Operational checklist

- [ ] `APP_ENV=production`
- [ ] External PostgreSQL configured
- [ ] Strong `APP_SECRET_KEY` and `OWNER_SETUP_KEY`
- [ ] Distinct 20+ character Hugging Face worker credentials configured in Render and every Space
- [ ] Cloudflare Turnstile site key, secret and exact hostname configured (mandatory in production)
- [ ] Cloudflare WAF / rate limiting enabled for custom domain using `cloudflare/WAF_RULES.md`
- [ ] HTTPS and correct custom-domain hostname verified
- [ ] Git repository private; no `.env`, DB, token or secret committed
- [ ] Backup and restore tested outside production
- [ ] Dependency updates and independent security review scheduled
