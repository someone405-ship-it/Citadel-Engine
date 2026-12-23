# LUMA CASTLE 5.2.0 — Private Cloud Intelligence Citadel

LUMA CASTLE is a private, single-owner cloud AI workspace. The browser application and FastAPI backend are deployed together; model inference runs remotely through authenticated Hugging Face Gradio Spaces. It combines the LUMA operations console, persistent workspace tools, multi-model routing and an owner-focused security center.

## What changed in 5.2

- **Castle identity:** refreshed LUMA CASTLE product branding, lockup, favicon and release metadata.
- **Security Center:** new private dashboard for abuse metrics, redacted security events, bot checks, rate limits, session policy and deployment posture.
- **Production-mandatory Cloudflare Turnstile:** production startup refuses to run unless the site key, secret key and exact expected hostname are configured. Login, first-run owner setup and recovery are verified by server-side Siteverify; the action must be exactly `auth` and the hostname must match.
- **Honeypot screening:** hidden form traps reject unsophisticated automated authentication submissions.
- **Shared database rate limits:** atomic fixed-window counters stored in PostgreSQL/SQLite instead of per-process-only memory. Auth and costly inference/draft routes are throttled across workers and restarts.
- **Security event telemetry:** failed sign-ins, challenge failures, honeypot trips, and rate-limit blocks are recorded with HMAC-keyed client fingerprints rather than raw IP addresses. Event history is pruned after 90 days.
- **Shorter session policy:** default 12-hour absolute cookie/session lifetime, configurable up to 14 days; password changes, recovery and session revocation still invalidate prior owner sessions.
- **Trusted edge IP support:** optional `CF-Connecting-IP` support, enabled only when the owner explicitly confirms requests are routed through Cloudflare. Arbitrary `X-Forwarded-For` values are never trusted.
- **Streaming request-size guard:** API request bodies are capped at 5 MB even when the client omits `Content-Length` or uses chunked transfer; restore keeps a 30 MB cap.
- **Updated Terms / Privacy Notice:** describes optional challenge processing and redacted security telemetry.
- **Security Center incident tools:** filter security events by category and export the filtered, redacted event set as JSON. Password-change verification is throttled at five attempts per 15 minutes.
- **Private indexing posture:** `X-Robots-Tag` and page metadata request no indexing or archiving.
- **Production/deployment docs:** Turnstile, Cloudflare edge protection and session settings are included in environment examples and the Render Blueprint; see `cloudflare/WAF_RULES.md` for starter rules.

## Main capabilities

### Operations dashboard
- Screenshot-inspired responsive command-console layout with diagnostics, workload bars, system health, neural-globe workspace, agent status, suggested actions, references and analytics.
- Cloud model selector and automatic failover.
- Reduced-motion setting and visibility-aware neural animation.

### AI, conversations and memory
- Multiple registered remote model endpoints.
- Per-endpoint health tests, latency history and routing status.
- Persistent conversations with search, pinning, rename, delete and Markdown export.
- Temperature, output-token and automatic-failover controls.
- Workspace notes, search, create/edit/delete and opt-in memory context.

### Skills, playbooks and plugins
- Create, edit, enable/disable and AI-draft reusable instruction skills.
- Playbooks for incident triage, architecture review, weekly operations, research and implementation planning.
- Built-in calculator, date/time and workspace note tools.
- AI plugin manifests remain disabled review-only drafts. The app does not execute arbitrary model-authored code.

### Backup, recovery and reports
- Full workspace backup envelope with SHA-256 corruption detection.
- Restore preview, merge or explicitly confirmed replace, transactional rollback.
- Audit history and inference telemetry; token volume is explicitly estimated from text length, not provider-reported usage.

### Owner identity and protection
- First-run owner registration with one-time setup key and accepted Terms version; subsequent public sign-up is disabled.
- PBKDF2-HMAC-SHA256 password hashing with per-password salt and 14+ character policy; login uses a dummy hash verification for unknown owner emails to reduce account-enumeration timing differences.
- HttpOnly, SameSite=Lax, Secure-in-production signed cookie; password changes/recovery revoke old sessions.
- Cloudflare Turnstile server-side validation (mandatory in production, including a separate recovery modal challenge), honeypot screening, persistent database throttles and streamed API body caps.
- Same-origin checks on state-changing API calls, CSP, HSTS in production, frame denial, nosniff, referrer and permissions policies.
- Security Center showing redacted defense events and operational counters.

## Architecture

```text
Browser (LUMA CASTLE UI)
          |
          | same-origin HTTPS + signed owner session
          v
Render Web Service (FastAPI + static frontend)
          |                |                |
          |                |                +--> Cloudflare Turnstile Siteverify (required in production)
          |                +--> PostgreSQL (chats, skills, tasks, audit, rate limits)
          +--> Authenticated Gradio client
                         |
                         v
             Hugging Face model Spaces / GPU workers
```

LUMA CASTLE is a private single-owner workspace, not a multi-tenant SaaS. It is not a GPU host. Keep model worker credentials and provider tokens in server-side environment secrets.

## Local development — Windows

1. Extract the ZIP.
2. Double-click `run_local_windows.bat`.
3. The launcher creates `.venv`, installs `requirements.txt` and opens `http://127.0.0.1:8000`.
4. For first-run local account setup, copy `.env.example` to `.env`, add a long random `OWNER_SETUP_KEY`, and set `APP_SECRET_KEY` to a random value of at least 32 characters.
5. Keep `APP_ENV=development` and `COOKIE_SECURE=false` for local HTTP preview only.

Run automated tests:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

## Production deployment

See `SETUP_GUIDE.md`. Production requires PostgreSQL, a long `APP_SECRET_KEY`, `OWNER_SETUP_KEY` or legacy `APP_PASSWORD`, and authenticated model-worker credentials. Production will not start until a Cloudflare Turnstile widget is configured for the public hostname. Set `TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY` and `TURNSTILE_EXPECTED_HOSTNAME` in Render. Use Cloudflare WAF / rate limiting at the edge for public-facing custom domains.

### Environment variables

| Variable | Required | Purpose |
|---|---|---|
| `APP_ENV` | Production | Set to `production` |
| `APP_SECRET_KEY` | Yes | Random signing secret, 32+ characters |
| `OWNER_SETUP_KEY` | Recommended | One-time owner registration and recovery key, 32+ characters |
| `APP_PASSWORD` | Legacy only | Alternative single-password mode, 14+ characters |
| `DATABASE_URL` | Yes | External PostgreSQL URL in production |
| `HF_SPACE_USERNAME` | Yes | Gradio worker Basic Auth username |
| `HF_SPACE_PASSWORD` | Yes | Gradio worker password, 20+ characters |
| `HF_TOKEN` | Optional | Server-side read token for private Spaces |
| `TURNSTILE_SITE_KEY` | Required in production | Public Cloudflare widget key |
| `TURNSTILE_SECRET_KEY` | Required in production | Private key used only by the backend Siteverify call |
| `TURNSTILE_EXPECTED_HOSTNAME` | Required in production | Exact expected host, e.g. `castle.example` |
| `SESSION_MAX_AGE_SECONDS` | Optional | Defaults to 43200 (12 hours); clamped to 15 minutes–14 days |
| `TRUST_CLOUDFLARE_PROXY` | Optional | Set `true` only when all traffic arrives through Cloudflare; then use its verified `CF-Connecting-IP` header for rate limits |

## Important limitations

- This app is **single-owner**, not multi-tenant. Public user registration is disabled after first-run account creation.
- Turnstile is optional only for local development. Production startup requires site key, secret key and expected hostname; do not remove this gate on an internet-facing deployment.
- Application-level rate limiting cannot stop a volumetric DDoS by itself. Use Cloudflare WAF / managed DDoS mitigation and prevent direct-origin bypass where your host allows it.
- No email delivery provider is configured, so account recovery uses the server-side `OWNER_SETUP_KEY`; protect that secret like a master recovery credential.
- Render web services on the free tier can sleep, and free filesystems are ephemeral. Use PostgreSQL for durable workspace state and test backup restoration.
- Hugging Face ZeroGPU has eligibility, quota and queue limits; free inference is not unlimited or guaranteed always-on.
- Streaming tokens, multi-tenant organizations, external email verification, WebAuthn/passkeys and an independent penetration test are not included in this release.

## Project structure

```text
luma-castle-5.2/
├── backend/              # FastAPI API, models, auth, bot defense and telemetry
├── static/               # Responsive web application
├── deploy/hf-space/      # Hugging Face Gradio model worker
├── cloudflare/           # Edge WAF and rate-limit runbook
├── tests/                # Offline regression suite
├── render.yaml           # Render Blueprint
├── .env.example
├── BUILD_PLAN.md
├── UPGRADE_FROM_5.1.md
├── SECURITY.md
├── cloudflare/WAF_RULES.md
├── SETUP_GUIDE.md
├── UPGRADE_FROM_4.4.md
└── RELEASE_NOTES.md
```
