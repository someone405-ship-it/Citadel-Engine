# Upgrade from LUMA OPS 4.4 to LUMA CASTLE 5.2.0

1. Back up your existing PostgreSQL database and create a workspace backup from the app.
2. Keep the existing Render service and database; do not create a second production service by accident.
3. Deploy the latest LUMA CASTLE 5.2.0 source from the release ZIP.
4. Before deploying production, configure `TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY`, and `TURNSTILE_EXPECTED_HOSTNAME` for the exact public hostname. Production refuses to start without all three values.
5. Keep `TRUST_CLOUDFLARE_PROXY=false` until every inbound path is routed through Cloudflare and direct-origin bypass has been addressed.
6. Existing cookie names are intentionally versioned; sign in again after upgrade. Workspace rows are preserved.
7. Open Security Center, validate challenge status and inspect recent events.
8. Create a fresh backup and test restore in a separate staging environment.

The migration adds only new tables through SQLAlchemy metadata creation (`rate_limit_buckets`, `security_events`); it does not rewrite existing chat, model, task, note or owner rows. Run the tests before production rollout.
