# Documentation

Operational and design docs for n8n-manager. **Argo CD is installed and run outside this repo**; here you only onboard Applications and related GitOps YAML.

## Start here

| Topic | Doc |
| --- | --- |
| Environment model (production GitOps vs staging overlay), edge posture | [architecture.md](architecture.md) |
| End-to-end onboarding checklist | [operations.md](operations.md) |
| Phase 1 operator limits and hardening honesty | [phase1-limitations.md](phase1-limitations.md) |

## Runbooks

| Topic | Doc |
| --- | --- |
| Register this repo in an existing Argo CD (`git.source`, sync, bootstrap) | [runbooks/argocd-bootstrap.md](runbooks/argocd-bootstrap.md) |
| Cloudflare Tunnel + Access (web UI vs webhooks) | [runbooks/cloudflare.md](runbooks/cloudflare.md) |
| Cognito as Cloudflare Access IdP | [runbooks/cognito.md](runbooks/cognito.md) |
| Managed PostgreSQL / Redis + secrets | [runbooks/managed-datastores.md](runbooks/managed-datastores.md) |
| Version promotion and validation flow | [runbooks/upgrade.md](runbooks/upgrade.md) |

## Phase 2

| Topic | Doc |
| --- | --- |
| Operator fork goals and CRD direction | [phase2-operator-fork.md](phase2-operator-fork.md) |
| Patch workspace (implementation tracking) | [../phase2/operator-fork/README.md](../phase2/operator-fork/README.md) |

## Scripts and CI

- Python helpers require: `pip install -r scripts/requirements.txt` (see repo root [README](../README.md)).
- Policy CI runs config contract, `sync_argocd_git_sources.py --check`, operator image vs `versions.yaml`, and N8n CR vs CRD checks (see `.github/workflows/policy-checks.yml`).
