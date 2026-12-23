# LUMA CASTLE 5.2 — exact deployment and first-run guide

This guide assumes Render hosts the FastAPI web service and PostgreSQL stores the workspace. Hugging Face hosts the GPU model workers. You do not need to run an AI model on your laptop.

## 1. Prepare accounts

Create or use:
- GitHub account and a **private** repository for this project.
- Render account for the website/backend.
- A PostgreSQL provider (for example Neon) for persistent chat and settings data.
- Hugging Face account for each model Space.
- Cloudflare account (recommended for Turnstile and edge WAF).

## 2. Upload the project to GitHub

1. Download and extract `luma-castle-5.2.0.zip`.
2. Open GitHub Desktop → **File → Add local repository** and choose the extracted project folder. If it is not already a repository, create one in that folder.
3. Publish it to GitHub as a **private** repository.
4. Confirm `.env`, `.venv`, database files and secret files are not included. `.gitignore` excludes local state and secrets.

## 3. Create PostgreSQL

1. Create a PostgreSQL project with your database provider.
2. Copy its connection string.
3. Use a TLS-enabled connection string. The backend accepts standard `postgresql://` or `postgres://` and normalizes it to psycopg.
4. Keep this value private; do not put it in JavaScript or commit it to Git.

## 4. Create Hugging Face workers

1. Open Hugging Face → **New Space**.
2. Select Gradio and the GPU type available to your account (ZeroGPU where eligible).
3. Upload the contents of `deploy/hf-space/`.
4. In Space Settings → Variables and Secrets, set `MODEL_ID` to the exact model repository, such as a small Qwen instruct model for a first test.
5. Set Space Secrets `WORKER_USERNAME` and `WORKER_PASSWORD`. Use a separate username and at least 20 random password characters.
6. Repeat for each model you want to register.
7. If using private Spaces or gated model downloads, configure a read-scoped Hugging Face token as a Space secret. Never put this in frontend code.

## 5. Create / configure the Render service

1. In Render, choose **New → Blueprint** and connect the private GitHub repository. Render reads `render.yaml`.
2. Keep the existing service name if upgrading from 4.4; do not create a duplicate production service accidentally.
3. Create a Cloudflare Turnstile widget for your exact production hostname and collect the site key and secret before the first deployment (see Step 6). Fill in the required environment variables in Render → Environment:

| Variable | Value |
|---|---|
| `APP_ENV` | `production` |
| `APP_SECRET_KEY` | Random secret, at least 32 characters (Render Blueprint may generate one) |
| `OWNER_SETUP_KEY` | Random recovery/bootstrap key, at least 32 characters |
| `COOKIE_SECURE` | `true` |
| `DATABASE_URL` | PostgreSQL connection string |
| `HF_SPACE_USERNAME` | Same worker username used in each Space |
| `HF_SPACE_PASSWORD` | Same worker password used in each Space |
| `HF_SPACE_QWEN` | `username/space-name` for the first Qwen Space |
| `HF_SPACE_GEMMA` / others | Add only for Spaces you deployed |
| `HF_TOKEN` | Optional backend token if the Space itself is private |
| `TURNSTILE_SITE_KEY` | Required public Turnstile site key |
| `TURNSTILE_SECRET_KEY` | Required private Siteverify secret |
| `TURNSTILE_EXPECTED_HOSTNAME` | Required exact host, e.g. `castle.example` |
| `SESSION_MAX_AGE_SECONDS` | `43200` (12 hours) unless you deliberately choose another policy |
| `TRUST_CLOUDFLARE_PROXY` | `false` initially |

4. Complete Step 6 (Turnstile) before the first production deployment. Do not deploy production without the three Turnstile values above.
5. Deploy the service and wait for the health check to pass.
6. Open `/api/health`; it should return `status: ok`, `version: 5.2.0` and `database: postgresql`.

## 6. Configure mandatory production bot challenges

Do this before the first production deployment. Cloudflare Turnstile is optional only for local development. Production startup refuses to launch without the public site key, private secret key and exact hostname.

1. In Cloudflare, open **Turnstile** and create a widget for your production hostname (for example `castle.example`).
2. Choose a challenge mode appropriate to your visitors. Restrict allowed hostnames to your actual domain.
3. Copy the **site key** and **secret key**.
4. In Render → Environment, add:
   - `TURNSTILE_SITE_KEY` = public site key
   - `TURNSTILE_SECRET_KEY` = private secret key
   - `TURNSTILE_EXPECTED_HOSTNAME` = `castle.example` (hostname only)
5. Save the variables. All three values are mandatory in production. Startup rejects missing keys, mismatched key pairs or an empty expected hostname. If you have already deployed a staging build, redeploy it after changing these values.
6. Open the LUMA CASTLE sign-in page. The human-verification widget will appear. Complete it before sign-in, first-run setup or password recovery.
7. The backend validates every submitted token against Cloudflare Siteverify. The secret key is never sent to the browser. Tokens are time-limited and single-use; a refreshed widget token is needed after expiration or reuse. Owner recovery has its own challenge widget, separate from the sign-in widget.
8. Open Security Center and verify that **Cloudflare Turnstile** reads `CONFIGURED · SERVER VERIFIED`.

The backend now requires Siteverify `success: true`, exact `action: auth`, a non-empty hostname and the exact configured expected hostname. Production cannot run without this configuration. A missing/mismatched hostname or action fails closed.

Official references: [Turnstile getting started](https://developers.cloudflare.com/turnstile/get-started/) and [mandatory server-side validation](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/).

## 7. Add Cloudflare edge protection

Turnstile verifies form interactions; it does not replace edge filtering or DDoS mitigation.

1. Add your custom domain to Cloudflare and proxy the DNS record (orange cloud).
2. Enable Cloudflare managed WAF / bot protections available on your plan.
3. Add rate-limit rules for `/api/auth/*` and expensive routes such as `/api/chat`, `/api/skills/generate`, `/api/plugins/generate`, `/api/prompts/generate` and `/api/models/*/test`.
4. Apply the conservative starter expressions, counters and mitigation windows in [`cloudflare/WAF_RULES.md`](cloudflare/WAF_RULES.md). The runbook gives separate authentication and model-generation rules.
5. Keep the app's database-backed limits enabled as a second layer.
6. Only set `TRUST_CLOUDFLARE_PROXY=true` when all relevant requests reach the app through Cloudflare and you have considered direct-origin access. This setting trusts only Cloudflare's `CF-Connecting-IP` header; arbitrary `X-Forwarded-For` is ignored. Render's `onrender.com` URL may still be reachable unless you separately control origin access.

## 8. First-run owner account

1. Open the deployed LUMA CASTLE website.
2. Choose **First-run setup** (available only while no owner account exists).
3. Enter display name, owner email, a unique 14+ character password and the `OWNER_SETUP_KEY` value from Render.
4. Accept the Terms of Service and Privacy Notice.
5. Complete Turnstile if enabled, then create the account.
6. Once the first owner exists, public registration is disabled. `OWNER_SETUP_KEY` remains the account recovery key; protect it as a master secret.

## 9. Verify the app

- [ ] Sign out and sign back in.
- [ ] Add at least one Hugging Face Space in Agents.
- [ ] Test the model endpoint; send a simple chat prompt.
- [ ] Verify chat history survives a page refresh.
- [ ] Open Skills, Playbooks, Plugins, Tasks and Memory.
- [ ] Open Security Center and confirm the Turnstile/rate-limit status.
- [ ] Check that failed test sign-ins appear in Security Center.
- [ ] Create a backup and test restore in a separate test environment.
- [ ] Verify chunked requests above 5 MB are rejected and password-change attempts are throttled.

## 10. Run tests locally

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

The automated test suite mocks model inference and Turnstile Siteverify; it does not consume GPU quota or contact Cloudflare. A live Turnstile check and actual Hugging Face inference still need your configured accounts.

## Important

- Free GPU and web plans have quotas, sleeping/cold starts and resource ceilings. This is not an unlimited always-on free service.
- LUMA CASTLE is single-owner, not multi-user SaaS. Don't share one private deployment between unrelated customers.
- If you lose `OWNER_SETUP_KEY`, there is no configured email recovery path. Store it in a password manager.
- The app's rate limiter is PostgreSQL-backed across application workers, but a large distributed attack still needs Cloudflare/host-level WAF and DDoS mitigation.
