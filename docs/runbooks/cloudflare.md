# Cloudflare Tunnel + Access Runbook

## Objective

Provide secure external entrypoints for n8n WebUI and webhook endpoints through Cloudflare Tunnel and Cloudflare Access, backed by AWS Cognito as the IdP for **human** operators. Argo CD UI exposure is **out of scope** for this repo’s tunnel config.

## Inputs

- `platform-config/values.yaml` cloudflare section.
- Kubernetes secret: `cloudflare-tunnel-token` in namespace `n8n-system`.
- GitHub Actions secret: `CLOUDFLARE_API_TOKEN` for reconcile workflow.

## Steps

1. Update `cloudflare.routes.webuiHostname` and `cloudflare.routes.webhookHostname`.
2. Set `cloudflare.access.webhook.protectWithAccess` (default `false` for typical unauthenticated webhooks; use `true` only with service tokens or compatible policies).
3. Update `cloudflare.access.cognito.identityProviderId` with the Cloudflare Access IdP ID mapped to Cognito.
4. Ensure the tunnel token secret exists in cluster.
5. Sync Argo CD application for **production** (or your target environment).
6. Run `python scripts/reconcile_cloudflare_access.py` (or workflow dispatch). Install Python deps first: `pip install -r scripts/requirements.txt`.
7. Validate access flow:
   - Browser to `https://<webui-hostname>` redirects to Cognito login and then grants n8n access.
   - Send webhook test request to `https://<webhook-hostname>/...` and verify behavior (no Cognito redirect when `protectWithAccess` is `false`).

### Optional: Argo CD behind Cloudflare Access

If you expose Argo CD through Cloudflare in your own setup, create Access applications and policies **outside** this repository’s reconcile script, or extend automation locally — this repo no longer manages Argo CD hostnames or Access apps for it.

## Cognito setup

See [`cognito.md`](cognito.md).

## Rollback

- Disable Cloudflare routes by editing `cloudflare.routes.*` values and re-syncing.
- Remove/disable Access apps from Cloudflare dashboard or by script updates.
- If needed, scale down `cloudflared` deployment: `kubectl -n n8n-system scale deploy/cloudflared --replicas=0`.
