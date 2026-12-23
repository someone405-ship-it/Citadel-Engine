# LUMA CASTLE 5.2.0

## Bot and account protection
- Production startup now requires Cloudflare Turnstile site key, server secret and exact expected hostname. Siteverify requires success, `action=auth` and an exact hostname match.
- Password-change verification is throttled at five attempts per client per 15-minute window and produces redacted security telemetry when blocked.
- Authentication route throttles run before external Siteverify calls, reducing the ability to turn auth endpoints into a Siteverify request amplifier.

## Request handling
- Added streaming ASGI body caps for API requests: 5 MB generally and 30 MB for workspace restore. This also covers requests without `Content-Length` and chunked transfer, while declared sizes are still rejected early.
- Security Center now reports the production challenge requirement, password-change threshold and body-size controls.

## Compatibility
- No database schema migration is required for 5.2.0. The new password-change bucket uses the existing `rate_limit_buckets` table.
- Existing owner records and workspace data are preserved. Cookie/session format is unchanged from 5.1.
- Production deployment must add Turnstile site key, secret and exact hostname before upgrading.

## Verification
- 39 automated tests pass, including chunked request body rejection and password-change throttling.
- Python compile, JavaScript syntax, Render YAML, package integrity and local API smoke tests are run at release packaging.
- Real Turnstile, Cloudflare WAF and Hugging Face inference still require the owner's external accounts and credentials.
