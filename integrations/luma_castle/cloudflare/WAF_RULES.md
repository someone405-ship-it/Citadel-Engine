# LUMA CASTLE — Cloudflare edge protection runbook

Cloudflare is an outer security layer. These rules do not replace the application's database-backed throttles or Turnstile Siteverify checks. Rule availability, match fields and counting options vary by Cloudflare plan; confirm the fields shown in your dashboard before saving.

## Before enabling rules

1. Add your custom domain to Cloudflare and proxy the DNS record.
2. Test the custom domain and origin service in a staging environment.
3. Keep the Render origin hostname private where possible. If it remains directly reachable, a request can bypass Cloudflare's edge rules.
4. Do not enable `TRUST_CLOUDFLARE_PROXY=true` until all production traffic reaches the application through Cloudflare and direct-origin bypass has been addressed.
5. Keep the application limits enabled. Cloudflare's counters may have a short propagation delay and are not an exact request counter.

## Suggested rate-limit rules

These are conservative starting values for a personal, single-owner console. Adjust after observing real usage. Configure **Count by: IP** unless your plan supports stronger characteristics. Use `Block` for the specified mitigation period. If your dashboard offers Managed Challenge for the rule action, it may be used for browser-facing auth routes, but test it with the AJAX login flow first.

### Rule 1 — Authentication endpoints

Expression:

```text
(http.request.uri.path eq "/api/auth/login" or
 http.request.uri.path eq "/api/auth/register" or
 http.request.uri.path eq "/api/auth/recover-password" or
 http.request.uri.path eq "/api/auth/change-password")
```

Starting threshold: **20 requests per 10 minutes per IP**; mitigation: **10 minutes**.

The application independently applies stricter route-specific limits and requires Turnstile tokens in production. The edge rule helps shed noisy traffic before it reaches the app.

### Rule 2 — Expensive model generation

Expression:

```text
(http.request.uri.path eq "/api/chat" or
 http.request.uri.path eq "/api/skills/generate" or
 http.request.uri.path eq "/api/plugins/generate" or
 http.request.uri.path eq "/api/prompts/generate")
```

Starting threshold: **60 requests per minute per IP**; mitigation: **2 minutes**. The app's own model-generation limit is lower, so this is an outer flood-control layer, not a usage quota.

### Optional verified-bot handling

If your plan exposes Cloudflare's verified-bot fields, avoid challenging recognized good bots unnecessarily. This workspace is private and normally should not need public search indexing, but do not blanket-block all automated traffic without checking the exact expression and plan support.

## Turnstile requirements

Production startup is intentionally blocked until the site key, secret key and exact hostname are configured.

- Create a dedicated widget for the exact production hostname.
- Configure both `TURNSTILE_SITE_KEY` and `TURNSTILE_SECRET_KEY` in the hosting provider's secret environment.
- Set `TURNSTILE_EXPECTED_HOSTNAME` to the hostname only (no scheme, path or port). LUMA CASTLE production startup requires this when Turnstile is enabled.
- The browser action is `auth`; the backend requires a successful Siteverify result, the exact `auth` action and a hostname. If an expected hostname is configured, it must match exactly.
- Failed Siteverify requests fail closed. Expired and replayed tokens must be replaced with a fresh widget token.
- Never expose the secret key in frontend code, HTML or a public repository.

## Verification checklist

- [ ] Correct domain displays the widget.
- [ ] Valid auth challenge allows an owner login.
- [ ] Missing, expired, wrong-action and wrong-host tokens are rejected.
- [ ] Honeypot form submissions are rejected.
- [ ] Repeated login attempts hit the application throttle.
- [ ] Edge rate-limit rule triggers on a controlled staging test.
- [ ] Normal user chat/model requests still work.
- [ ] Security Center shows redacted auth/challenge/rate-limit events.
- [ ] Direct-origin access is blocked or otherwise controlled before trusting Cloudflare client-IP headers.

## Important limits

A Cloudflare edge rule cannot guarantee that all bots are stopped. Distributed attackers can rotate networks, and overly aggressive thresholds can lock out legitimate visitors behind shared NAT. The application cannot stop a volumetric network-layer DDoS by itself. Use Cloudflare and hosting-provider protections for that threat class, and keep an independent backup/restore plan.
