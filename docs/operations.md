# Operations Checklist

For a full doc index see [docs/README.md](README.md). Python steps below assume `pip install -r scripts/requirements.txt` (or an activated venv with the same deps).

## Quick Checklist

- [ ] 1. Create GitHub repo secret `SLACK_WEBHOOK_URL` ([details](#1-create-github-repo-secret-slack_webhook_url)).
- [ ] 2. Create GitHub repo secret `CLOUDFLARE_API_TOKEN` with required scopes ([details](#2-create-github-repo-secret-cloudflare_api_token)).
- [ ] 3. Create Kubernetes secret `cloudflare-tunnel-token` in namespace `n8n-system` ([details](#3-create-kubernetes-secret-cloudflare-tunnel-token)).
- [ ] 4. Configure Cognito and Cloudflare Access IdP integration ([details](#4-configure-cognito--cloudflare-access-idp)).
- [ ] 5. Set environment hostnames/services in `platform-config/values.yaml` and overlay patches ([details](#5-configure-platform-values-and-external-service-patches)).
- [ ] 6. Create managed datastore Kubernetes secrets ([details](#6-create-managed-datastore-secrets)).
- [ ] 7. Run config and datastore preflight checks ([details](#7-run-preflight-validation)).
- [ ] 8. Sync `git.source` into `argocd/` manifests and onboard Argo CD ([details](#8-sync-git-source-into-argocd-manifests-and-onboard-argo-cd)).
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

- Follow [`cognito.md`](runbooks/cognito.md).
- Set `cloudflare.access.cognito.identityProviderId` in `platform-config/values.yaml`.

## 5. Configure platform values and external service patches

Update:

- [`platform-config/values.yaml`](platform-config/values.yaml) (`git.source`, Cloudflare routes, access).
- [`k8s/overlays/staging/external-services-patch.yaml`](k8s/overlays/staging/external-services-patch.yaml) (optional / validation paths)
- [`k8s/overlays/production/external-services-patch.yaml`](k8s/overlays/production/external-services-patch.yaml)
- [`k8s/overlays/staging/cloudflared-patch.yaml`](k8s/overlays/staging/cloudflared-patch.yaml)
- [`k8s/overlays/production/cloudflared-patch.yaml`](k8s/overlays/production/cloudflared-patch.yaml)

Include hostnames for:

- n8n web UI
- n8n webhooks

Argo CD UI is **not** routed through this repo’s tunnel by default; manage Argo CD ingress separately if needed.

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

More detail: [`managed-datastores.md`](runbooks/managed-datastores.md).

## 7. Run preflight validation

```bash
pip install -r scripts/requirements.txt
./scripts/check-manifests.sh
python scripts/check-config-contract.py
python scripts/sync_argocd_git_sources.py --check
./scripts/render-manifests.sh
./scripts/check-managed-datastores.sh
RUN_JOB=true ./scripts/check-managed-datastores.sh
```

For stricter placeholder checks (e.g. before production): `N8N_MANAGER_STRICT_CONFIG=1 python scripts/check-config-contract.py`.

## 8. Onboard Argo CD GitOps

Argo CD itself must already be running; this repo only applies onboarding manifests.

1. Set `git.source` in `platform-config/values.yaml`.
2. Run `python scripts/sync_argocd_git_sources.py` and commit updated `argocd/*.yaml` so Git matches what Argo CD will sync.
3. Push to the branch/tag in `git.source.targetRevision` (Argo CD reads from Git).
4. With `kubectl` pointed at the cluster where Argo CD runs:

```bash
python scripts/bootstrap_argo_apps.py
```

More detail: [`argocd-bootstrap.md`](runbooks/argocd-bootstrap.md).

## 9. Reconcile Cloudflare Access

```bash
pip install -r scripts/requirements.txt
CLOUDFLARE_API_TOKEN='<token>' python scripts/reconcile_cloudflare_access.py
```

Or run workflow `Reconcile Cloudflare Access` manually.

More detail: [`cloudflare.md`](runbooks/cloudflare.md).

## 10. Private-cluster validation

- GitHub PR workflow performs render-only checks and does not connect to your private cluster.
- **Preferred path for the live stack:** sync the **production** Application in Argo CD (GitOps) instead of hand-applying, unless you are debugging a one-off.

From your private network (e.g. after GitOps sync or for ad hoc apply):

```bash
kubectl apply -k k8s/overlays/production
RUN_JOB=true ./scripts/check-managed-datastores.sh
tests/smoke/smoke.sh
```

Optional **staging** overlay (pre-production only; do not run alongside production on one cluster without isolating namespaces—see [architecture.md](architecture.md)):

```bash
kubectl apply -k k8s/overlays/staging
```
