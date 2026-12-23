# Upgrade LUMA OPS 4.3 → 4.4.0

This release does not add or alter database tables. Existing PostgreSQL and owner-account records remain compatible.

1. Keep the current Render environment variables unchanged.
2. Before deploying, use your existing v4.3 Settings → Export JSON feature as an additional archive. v4.3 and older raw exports are retained as a fallback archive; v4.4's one-click restore expects the new versioned backup envelope.
3. Replace the GitHub repository contents with the files in the `luma-ops-v4.4` folder, or upload the release ZIP contents into the existing private repository. Do not upload `.env` files or database files.
4. Commit to the production branch and allow Render to deploy. No `DATABASE_URL`, `OWNER_SETUP_KEY`, `APP_SECRET_KEY` or Hugging Face credential changes are needed.
5. Open `/api/health` and confirm `version` reports `4.4.0`. Sign in and verify chats, models and tasks remain present.
6. Open Settings → Backup & recovery and create a fresh v4.4 backup. Store it privately.
7. Optional: use Reports to select 24h, 7d, 30d or all time. Token totals are rough character-based estimates, not provider billing records.

The Hugging Face worker code and model Space configuration are unchanged in 4.4; existing worker Spaces can remain deployed.
