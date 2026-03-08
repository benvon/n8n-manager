# Architecture

## Control plane

- Argo CD app-of-apps drives `staging` and `production` from one repository.
- `staging` is auto-synced for fast validation.
- `production` requires manual sync after a promotion PR merges.

## Deployment model

- Phase 1 uses upstream n8n operator manifests pinned per environment.
- n8n is declared as an `N8n` custom resource.
- Managed PostgreSQL and managed Redis are required dependencies.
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
