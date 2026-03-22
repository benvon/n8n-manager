# Upgrade Runbook

Read [architecture.md](../architecture.md) for how **production** (continuous GitOps) differs from the **staging** overlay (pre-production validation only on a single cluster).

## Staging pins (pre-production)

“Staging” here means **pins and manifests** exercised by CI and optional manual testing—not a second long-lived Argo CD Application on the same cluster as production (that would fight identical object names).

1. Merge the Renovate (or manual) update PR that bumps **staging** pins in `platform-config/versions.yaml` and the **staging** overlay operator URL / `images.newTag` in `k8s/overlays/staging/kustomization.yaml` when those change.
2. Confirm the **Staging Upgrade Render Checks** workflow passed (render-only; no cluster access).
3. Optional — validate on a cluster (separate cluster or short-lived namespace recommended):
   - `kubectl apply -k k8s/overlays/staging`
   - `RUN_JOB=true ./scripts/check-managed-datastores.sh`
   - `tests/smoke/smoke.sh`
4. Verify release notes and open advisories.

## Production promotion

1. Trigger **Promote Staging To Production** (`promote-production` workflow).
2. Review the promotion PR: `platform-config/versions.yaml`, **production** overlay operator URL and `images.newTag`, and history in `platform-config/version-history.md`.
3. Merge the promotion PR.
4. **Sync the production Application in Argo CD** (or wait for automated sync if enabled). Continuous GitOps for the live stack is `k8s/overlays/production` via `argocd/apps/production.yaml`.
5. Verify rollout and smoke checks against the production sync:

```bash
RUN_JOB=true ./scripts/check-managed-datastores.sh
tests/smoke/smoke.sh
```

## Rollback

1. Inspect [`platform-config/version-history.md`](../../platform-config/version-history.md).
2. Revert to previous production versions in `platform-config/versions.yaml` and the **production** overlay operator pin (`kustomization.yaml` URL + `images.newTag`).
3. Open a rollback PR; after merge, sync Argo CD **production** again.

## GitOps URLs (forks)

If you use a fork, keep `git.source` in `platform-config/values.yaml` aligned with the YAML under `argocd/` (`python scripts/sync_argocd_git_sources.py` then commit). See [argocd-bootstrap.md](argocd-bootstrap.md).
