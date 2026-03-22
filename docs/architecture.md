# Architecture

## Control plane

- **Argo CD** is operated **outside** this repository. This repo supplies onboarding manifests (`AppProject`, root Application, child Applications) only.
- **Single-cluster production GitOps**: the default [`argocd/apps`](../argocd/apps/kustomization.yaml) bundle syncs **production** (`k8s/overlays/production`) as the long-lived environment on one cluster.
- **`staging` overlay** is a **pre-production** path: `kubectl kustomize` / CI renders, optional short-lived manual apply, or a **separate** cluster. It is **not** wired into the default app-of-apps set alongside production on the same cluster (identical object names would fight).
- Production promotion is still modeled via `platform-config/versions.yaml` and the promote workflow; production sync in Argo CD follows your policy (manual or automated).

## Edge exposure model

- Cloudflare Tunnel (`cloudflared`) runs in-cluster and exposes hostnames for the n8n Web UI and webhooks.
- **Argo CD UI** is not exposed through this repo’s tunnel configuration by default; operate Argo CD ingress and Zero Trust separately if you want a browser path to Argo CD.
- Cloudflare Access reconciles **interactive** protection for the Web UI. **Webhooks** default to **not** using Access (`cloudflare.access.webhook.protectWithAccess: false`) so normal HTTP webhook callers are not forced through Cognito; rely on tunnel reachability, URL secrecy, and n8n-side verification where applicable. Set `protectWithAccess: true` only with a deliberate policy (for example service tokens).
- Kubernetes remains private-only (no public Ingress/LoadBalancer) while still allowing external entry through Cloudflare.

## Deployment model

- Phase 1 uses upstream n8n operator manifests pinned per overlay, plus a Kustomize `images` entry so the controller image tag matches `platform-config/versions.yaml` (upstream install YAML may ship a stale image tag).
- n8n is declared as an `N8n` custom resource aligned with the **pinned** operator CRD.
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
2. PR workflow renders staging and posts summary (no private cluster access).
3. `Promote Staging To Production` workflow generates promotion PR.
4. Production sync follows your Argo CD configuration.

## Config contract

- `platform-config/values.yaml` is the control-plane contract consumed by bootstrap, monitoring, and validation scripts (including `git.source` for fork-safe GitOps URLs).
- `platform-config/versions.yaml` holds environment version pins used by automation and promotion workflows.
- CI enforces contract invariants via `scripts/check-config-contract.py`, operator image render checks, and N8n CR vs CRD validation.

## Future: dual-namespace soft multi-tenancy

If you later need **two long-lived stacks on one cluster** (for example `n8n-staging` and `n8n-production`), plan for:

- **Distinct namespaces** per instance (not only overlay directories).
- **Distinct Kubernetes resource names**, PVCs, Secrets, and `ExternalName` Services where they would otherwise collide.
- **Distinct external hostnames** and tunnel ingress rules.
- **Two** Argo CD `Application` resources, each scoped to its namespace, and an `AppProject` whose `destinations` allow every namespace you deploy into.

Until that is implemented, keep **one** continuous GitOps target (production) on the cluster and use staging as a validation path only.
