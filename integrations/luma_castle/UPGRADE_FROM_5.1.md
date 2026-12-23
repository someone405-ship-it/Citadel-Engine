# Upgrade LUMA CASTLE 5.1 → 5.2.0

1. Back up the current workspace from the Backup & Recovery view. Keep the export private.
2. Before deploying 5.2 in production, add these environment values in Render: `TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY`, and `TURNSTILE_EXPECTED_HOSTNAME` (hostname only, no scheme or path). Create the widget for the exact custom domain.
3. Upload the 5.2.0 source to the same private repository and deploy the existing Render service. Keep the same `DATABASE_URL`, `APP_SECRET_KEY`, `OWNER_SETUP_KEY`, Hugging Face worker credentials and model Space IDs.
4. No database migration is required. The existing rate-limit table is reused for password-change throttling.
5. Verify `/api/health` reports version `5.2.0`, complete first-run/login challenge, open Security Center, and check that Turnstile is reported as server-verified.
6. Run one chat completion, create a workspace backup, and test restore in a separate staging database.

Do not set `TRUST_CLOUDFLARE_PROXY=true` unless every incoming request is routed through Cloudflare and direct-origin bypass has been addressed. Keep your previous release artifact for rollback.
