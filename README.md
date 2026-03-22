# n8n-manager

GitOps orchestration for secure, private, and sustainable n8n operations on Kubernetes.

## What this repository provides

- Argo CD onboarding (AppProject, app-of-apps root Application, production workload Application). **Argo CD itself is an external prerequisite** — this repo does not install or version the Argo CD control plane.
- **Single-cluster production GitOps**: the default app-of-apps bundle syncs **production** only. The `staging` overlay is for render/CI and optional manual or separate-cluster validation (see [docs/architecture.md](docs/architecture.md)).
- Phase 1 deployment using upstream [`jakub-k-slys/n8n-operator`](https://github.com/jakub-k-slys/n8n-operator) with an explicit `images` pin so the running controller image matches `platform-config/versions.yaml`.
- Security baseline manifests (namespace hardening, network policies, disruption budget).
- External managed datastore abstractions via Kubernetes `ExternalName` Services (`postgres-external`, `redis-external`).
- Cloudflare Tunnel deployment for private WebUI + webhook exposure without Kubernetes Ingress.
- Optional Cloudflare Access for the Web UI; webhooks stay off Access by default so unauthenticated callers can reach n8n (tunnel + n8n-side checks).
- CI policy validation for rendered manifests, plaintext-secret prevention, config contract, operator image pin, and N8n CR vs operator CRD.
- Release/advisory monitoring and CVE scanning workflows with Slack notifications.
- Renovate configuration for automated upgrade PR creation (manual merge policy).
- Phase 2 fork plan scaffolding for operator enhancements.

## Repository layout

- `platform-config/`: Platform contract (`values.yaml`) and pinned component versions.
- `argocd/`: GitOps onboarding manifests (AppProject, applications, root app).
- `k8s/base`: Shared Kubernetes resources.
- `k8s/overlays/{staging,production}`: Environment overlays (`staging` for validation paths; **production** for continuous GitOps).
- `scripts/`: Validation, release monitoring, CVE scan, and utility scripts (`pip install -r scripts/requirements.txt` for Python helpers).
- `.github/workflows/`: CI/CD and monitoring automation.
- `tests/smoke/`: Cluster smoke tests used by upgrade PR workflows.
- `docs/`: Architecture, runbooks, and Phase 2 operator fork spec.

## Quick start

1. Install Python dependencies for scripts: `pip install -r scripts/requirements.txt` (or use a venv).
2. Review and update [`platform-config/values.yaml`](platform-config/values.yaml), especially `git.source` (your fork/repo URL and branch/tag).
3. Align Argo CD manifests with `git.source` (updates tracked YAML under `argocd/`):

   ```bash
   python scripts/sync_argocd_git_sources.py
   ```

   Then commit the changes (Argo CD reads manifests from Git).

4. Set cluster-specific values in overlays:

   - [`k8s/overlays/staging/n8n-patch.yaml`](k8s/overlays/staging/n8n-patch.yaml) (optional validation / separate cluster)
   - [`k8s/overlays/production/n8n-patch.yaml`](k8s/overlays/production/n8n-patch.yaml)

5. Ensure **Argo CD is already installed** on the cluster (`kubectl` context pointed at that cluster).

6. Onboard this repo into Argo CD:

   ```bash
   python scripts/bootstrap_argo_apps.py
   ```

7. Create Cloudflare tunnel token secret in `n8n-system` namespace (`cloudflare-tunnel-token`, key `token`).
8. Add required secrets and repository settings described in [`docs/operations.md`](docs/operations.md).

## Documentation

- [Documentation index](docs/README.md) — architecture, runbooks, Phase 2 links
- [Operations checklist](docs/operations.md) — secrets, validation, Argo CD onboarding, Cloudflare
- [Argo CD onboarding runbook](docs/runbooks/argocd-bootstrap.md) — external Argo CD + `git.source` + `bootstrap_argo_apps.py`

## Security model (Phase 1)

- Private-only endpoint posture.
- Managed PostgreSQL + Redis (external to cluster).
- Manual Kubernetes secrets with strict no-plaintext checks in Git.
- Compensating controls for upstream operator limitations documented in [`docs/phase1-limitations.md`](docs/phase1-limitations.md).

## Phase 2

A maintained operator fork adds:

- `passwordSecretRef` and secret-based DB auth handling.
- n8n image/version overrides.
- env/envFrom/resources support.
- queue-mode topology (`main` + `worker`).
- create-or-patch reconciliation.

See [`docs/phase2-operator-fork.md`](docs/phase2-operator-fork.md).

Managed datastore setup details: [`docs/runbooks/managed-datastores.md`](docs/runbooks/managed-datastores.md).
