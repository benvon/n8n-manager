# Operations Checklist

## Quick Checklist

- [ ] 1. Create GitHub repo secret `SLACK_WEBHOOK_URL` ([details](#1-create-github-repo-secret-slack_webhook_url)).
- [ ] 2. Create GitHub repo secret `CLOUDFLARE_API_TOKEN` with required scopes ([details](#2-create-github-repo-secret-cloudflare_api_token)).
- [ ] 3. Create Kubernetes secret `cloudflare-tunnel-token` in namespace `n8n-system` ([details](#3-create-kubernetes-secret-cloudflare-tunnel-token)).
- [ ] 4. Configure Cognito and Cloudflare Access IdP integration ([details](#4-configure-cognito--cloudflare-access-idp)).
- [ ] 5. Set environment hostnames/services in `platform-config/values.yaml` and overlay patches ([details](#5-configure-platform-values-and-external-service-patches)).
- [ ] 6. Create managed datastore Kubernetes secrets ([details](#6-create-managed-datastore-secrets)).
- [ ] 7. Run config and datastore preflight checks ([details](#7-run-preflight-validation)).
- [ ] 8. Bootstrap Argo CD mode (`existing` or `managed`) ([details](#8-bootstrap-argo-cd)).
- [ ] 9. Reconcile Cloudflare Access apps/policies ([details](#9-reconcile-cloudflare-access)).
- [ ] 10. Perform private-cluster in-cluster validation ([details](#10-private-cluster-validation)).

## 1. Create GitHub repo secret `SLACK_WEBHOOK_URL`

- Purpose: release/advisory/security alert notifications.
- Value: full Slack Incoming Webhook URL.
- Reference: [Slack Incoming Webhooks](https://api.slack.com/messaging/webhooks).

## 2. Create GitHub repo secret `CLOUDFLARE_API_TOKEN`

- Purpose: reconcile Cloudflare Access applications and policies via API.
- Minimum token permissions (Account scope):
  - `Access: Apps and Policies` -> `Edit`
  - `Access: Organizations, Identity Providers, and Groups` -> `Read`
- References:
  - [Cloudflare API tokens](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/)
  - [Cloudflare Access API](https://developers.cloudflare.com/api/resources/zero_trust/subresources/access/subresources/applications/)

## 3. Create Kubernetes secret `cloudflare-tunnel-token`

```bash
kubectl -n n8n-system create secret generic cloudflare-tunnel-token \
  --from-literal=token='<cloudflare-tunnel-token>'
```

- Reference: [Cloudflare Tunnel deployment](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/deployment-guides/kubernetes/).

## 4. Configure Cognito + Cloudflare Access IdP

- Follow [`cognito.md`](/Users/benvon/code/n8n-manager/docs/runbooks/cognito.md).
- Set `cloudflare.access.cognito.identityProviderId` in `platform-config/values.yaml`.

## 5. Configure platform values and external service patches

Update:

- [`platform-config/values.yaml`](/Users/benvon/code/n8n-manager/platform-config/values.yaml)
- [`k8s/overlays/staging/external-services-patch.yaml`](/Users/benvon/code/n8n-manager/k8s/overlays/staging/external-services-patch.yaml)
- [`k8s/overlays/production/external-services-patch.yaml`](/Users/benvon/code/n8n-manager/k8s/overlays/production/external-services-patch.yaml)
- [`k8s/overlays/staging/cloudflared-patch.yaml`](/Users/benvon/code/n8n-manager/k8s/overlays/staging/cloudflared-patch.yaml)
- [`k8s/overlays/production/cloudflared-patch.yaml`](/Users/benvon/code/n8n-manager/k8s/overlays/production/cloudflared-patch.yaml)

Include hostnames for:

- n8n web UI
- n8n webhooks
- Argo CD web UI

## 6. Create managed datastore secrets

```bash
kubectl -n n8n-system create secret generic n8n-db-credentials \
  --from-literal=database='<db-name>' \
  --from-literal=username='<db-user>' \
  --from-literal=password='<db-password>'

kubectl -n n8n-system create secret generic n8n-redis-credentials \
  --from-literal=username='<redis-user>' \
  --from-literal=password='<redis-password>'
```

More detail: [`managed-datastores.md`](/Users/benvon/code/n8n-manager/docs/runbooks/managed-datastores.md).

## 7. Run preflight validation

```bash
./scripts/check-manifests.sh
python scripts/check-config-contract.py
./scripts/render-manifests.sh
./scripts/check-managed-datastores.sh
RUN_JOB=true ./scripts/check-managed-datastores.sh
```

## 8. Bootstrap Argo CD

Set `argocd.mode` in `platform-config/values.yaml` and run:

```bash
python scripts/bootstrap_argocd.py
```

More detail: [`argocd-bootstrap.md`](/Users/benvon/code/n8n-manager/docs/runbooks/argocd-bootstrap.md).

## 9. Reconcile Cloudflare Access

```bash
CLOUDFLARE_API_TOKEN='<token>' python scripts/reconcile_cloudflare_access.py
```

Or run workflow `Reconcile Cloudflare Access` manually.

More detail: [`cloudflare.md`](/Users/benvon/code/n8n-manager/docs/runbooks/cloudflare.md).

## 10. Private-cluster validation

- GitHub PR workflow performs render-only checks and does not connect to your private cluster.
- Run cluster validation from your private network:

```bash
kubectl apply -k k8s/overlays/staging
RUN_JOB=true ./scripts/check-managed-datastores.sh
tests/smoke/smoke.sh
```
