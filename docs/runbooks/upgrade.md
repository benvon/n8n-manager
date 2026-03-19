# Upgrade Runbook

## Staging upgrade

1. Merge Renovate update PR for staging pins.
2. Confirm `Staging Upgrade Render Checks` workflow passed.
3. Run private-cluster validation (`kubectl apply -k ...`, `RUN_JOB=true ./scripts/check-managed-datastores.sh`, `tests/smoke/smoke.sh`).
4. Verify release notes and open advisories.

## Production promotion

1. Trigger `Promote Staging To Production` workflow.
2. Review promotion PR diff (`platform-config/versions.yaml` and production operator pin).
3. Merge promotion PR.
4. Sync Argo CD production app.
5. Verify rollout and smoke checks.

## Rollback

1. Inspect [`platform-config/version-history.md`](/Users/benvon/code/n8n-manager/platform-config/version-history.md).
2. Revert to previous production versions in `platform-config/versions.yaml` and production overlay pin.
3. Open rollback PR and sync Argo CD production after merge.
