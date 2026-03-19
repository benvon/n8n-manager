# Cloudflare Tunnel + Access Runbook

## Objective

Provide secure external entrypoints for n8n WebUI, webhook endpoints, and Argo CD WebUI through Cloudflare Tunnel and Cloudflare Access, backed by AWS Cognito as the IdP.

## Inputs

- `platform-config/values.yaml` cloudflare section.
- Kubernetes secret: `cloudflare-tunnel-token` in namespace `n8n-system`.
- GitHub Actions secret: `CLOUDFLARE_API_TOKEN` for reconcile workflow.

## Steps

1. Update `cloudflare.routes.webuiHostname`, `cloudflare.routes.webhookHostname`, and `cloudflare.routes.argocdHostname`.
2. Update `cloudflare.access.cognito.identityProviderId` with the existing Cloudflare Access IdP ID mapped to Cognito.
3. Ensure the tunnel token secret exists in cluster.
4. Sync Argo CD application for the environment.
5. Run `python scripts/reconcile_cloudflare_access.py` (or workflow dispatch).
6. Validate access flow:
   - Browser to `https://<webui-hostname>` redirects to Cognito login and then grants n8n access.
   - Browser to `https://<argocd-hostname>` redirects to Cognito login and then grants Argo CD access.
   - Send webhook test request to `https://<webhook-hostname>/webhook-test/<path>` and verify workflow trigger.

## Cognito setup

See [`cognito.md`](/Users/benvon/code/n8n-manager/docs/runbooks/cognito.md).

## Rollback

- Disable Cloudflare routes by editing `cloudflare.routes.*` values and re-syncing.
- Remove/disable Access apps from Cloudflare dashboard or by script updates.
- If needed, scale down `cloudflared` deployment: `kubectl -n n8n-system scale deploy/cloudflared --replicas=0`.
