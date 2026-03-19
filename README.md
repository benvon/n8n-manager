# n8n-manager

GitOps orchestration for secure, private, and sustainable n8n operations on Kubernetes.

## What this repository provides

- Argo CD app-of-apps structure with `staging` and `production` overlays.
- Configurable Argo CD control-plane mode:
  - `existing`: use a pre-existing Argo CD install.
  - `managed`: install pinned official Argo CD manifests, then bootstrap apps.
- Phase 1 deployment using upstream [`jakub-k-slys/n8n-operator`](https://github.com/jakub-k-slys/n8n-operator).
- Security baseline manifests (namespace hardening, network policies, disruption budget).
- External managed datastore abstractions via Kubernetes `ExternalName` Services (`postgres-external`, `redis-external`).
- Cloudflare Tunnel deployment for private WebUI + webhook exposure without Kubernetes Ingress.
- Cloudflare Access reconciliation for Cognito-backed OIDC policies.
- CI policy validation for rendered manifests, plaintext-secret prevention, and config contract consistency.
- Release/advisory monitoring and CVE scanning workflows with Slack notifications.
- Renovate configuration for automated upgrade PR creation (manual merge policy).
- Phase 2 fork plan scaffolding for operator enhancements.

## Repository layout

- `platform-config/`: Platform contract (`values.yaml`) and pinned component versions.
- `cloudflare`: tunnel + Access configuration (Cognito IdP ID is externally managed in Cloudflare/Cognito).
- `argocd/`: Argo CD project + app-of-apps applications.
- `k8s/base`: Shared Kubernetes resources.
- `k8s/overlays/{staging,production}`: Environment overlays.
- `scripts/`: Validation, release monitoring, CVE scan, and utility scripts.
- `.github/workflows/`: CI/CD and monitoring automation.
- `tests/smoke/`: Cluster smoke tests used by upgrade PR workflows.
- `docs/`: Architecture, runbooks, and Phase 2 operator fork spec.

## Quick start

1. Review and update [`platform-config/values.yaml`](/Users/benvon/code/n8n-manager/platform-config/values.yaml).
2. Set cluster-specific values in overlays:
- [`k8s/overlays/staging/n8n-patch.yaml`](/Users/benvon/code/n8n-manager/k8s/overlays/staging/n8n-patch.yaml)
- [`k8s/overlays/production/n8n-patch.yaml`](/Users/benvon/code/n8n-manager/k8s/overlays/production/n8n-patch.yaml)
3. Choose Argo CD mode in [`platform-config/values.yaml`](/Users/benvon/code/n8n-manager/platform-config/values.yaml):
   - `argocd.mode: "existing"` to use an existing Argo CD deployment.
   - `argocd.mode: "managed"` to install Argo CD from pinned upstream manifests.
4. Bootstrap:
```bash
python scripts/bootstrap_argocd.py
```
5. Create Cloudflare tunnel token secret in `n8n-system` namespace (`cloudflare-tunnel-token`, key `token`).
6. Add required secrets and repository settings described in [`docs/operations.md`](/Users/benvon/code/n8n-manager/docs/operations.md).

## Security model (Phase 1)

- Private-only endpoint posture.
- Managed PostgreSQL + Redis (external to cluster).
- Manual Kubernetes secrets with strict no-plaintext checks in Git.
- Compensating controls for upstream operator limitations documented in [`docs/phase1-limitations.md`](/Users/benvon/code/n8n-manager/docs/phase1-limitations.md).

## Phase 2

A maintained operator fork adds:

- `passwordSecretRef` and secret-based DB auth handling.
- n8n image/version overrides.
- env/envFrom/resources support.
- queue-mode topology (`main` + `worker`).
- create-or-patch reconciliation.

See [`docs/phase2-operator-fork.md`](/Users/benvon/code/n8n-manager/docs/phase2-operator-fork.md).

Managed datastore setup details: [`docs/runbooks/managed-datastores.md`](/Users/benvon/code/n8n-manager/docs/runbooks/managed-datastores.md).
