# Architecture

## Control plane

- Argo CD app-of-apps drives `staging` and `production` from one repository.
- Argo CD can be consumed in two modes controlled by `platform-config/values.yaml`:
  - `existing`: bootstrap onto an existing Argo CD control plane.
  - `managed`: install pinned official Argo CD manifests, then bootstrap root application.
- `staging` is auto-synced for fast validation.
- `production` requires manual sync after a promotion PR merges.

## Edge exposure model

- Cloudflare Tunnel (`cloudflared`) runs in-cluster and exposes two hostnames: one for WebUI and one for webhook ingress.
- Cloudflare Access policies are reconciled by script/workflow, using externally managed AWS Cognito IdP configured in Cloudflare Zero Trust.
- Kubernetes remains private-only (no public Ingress/LoadBalancer) while still allowing external entry through Cloudflare.

## Deployment model

- Phase 1 uses upstream n8n operator manifests pinned per environment.
- n8n is declared as an `N8n` custom resource.
- Managed PostgreSQL and managed Redis are required dependencies.
- Managed PostgreSQL and Redis are referenced through in-cluster `ExternalName` Services for stable service naming across environments.
- Network policies default to deny-all with explicit DNS and managed-service egress rules.

## Security and update posture

- Private-only ingress posture (no public Ingress/LoadBalancer in baseline).
- Pod Security `restricted` labels are enforced on namespace.
- CI blocks plaintext secrets and unsafe manifests.
- Hourly release/advisory monitor and daily CVE scan notify Slack and open tracking issues.

## Upgrade flow

1. Renovate opens staging update PRs.
2. PR workflow deploys to staging and runs smoke checks.
3. `Promote Staging To Production` workflow generates promotion PR.
4. Production sync is triggered manually in Argo CD.

## Config contract

- `platform-config/values.yaml` is the control-plane contract consumed by bootstrap, monitoring, and validation scripts.
- `platform-config/versions.yaml` holds environment version pins used by automation and promotion workflows.
- CI enforces contract invariants via `scripts/check-config-contract.py`.
