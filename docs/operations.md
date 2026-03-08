# Operations Setup

## Required repository secrets

- `SLACK_WEBHOOK_URL`: Slack incoming webhook for alerts.
- `STAGING_KUBECONFIG_B64`: Base64 kubeconfig for staging smoke deployments.

## Manual Kubernetes secrets (Phase 1)

Create required secrets out-of-band before syncing overlays.

Example:

```bash
kubectl -n n8n-system create secret generic n8n-db-credentials \
  --from-literal=host='<db-host>' \
  --from-literal=port='5432' \
  --from-literal=database='<db-name>' \
  --from-literal=username='<db-user>' \
  --from-literal=password='<db-password>'

kubectl -n n8n-system create secret generic n8n-redis-credentials \
  --from-literal=host='<redis-host>' \
  --from-literal=port='6379' \
  --from-literal=password='<redis-password>'
```

## Bootstrap Argo CD

```bash
kubectl apply -f argocd/root-application.yaml
```

## CI policy checks locally

```bash
./scripts/check-manifests.sh
./scripts/render-manifests.sh
```

## Promotion to production

- Run GitHub workflow `Promote Staging To Production`.
- Review generated PR and merge.
- Manually sync `n8n-production` application in Argo CD.
