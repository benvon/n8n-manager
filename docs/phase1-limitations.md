# Phase 1 Limitations And Compensating Controls

## Upstream operator constraints

- CRD currently requires a plaintext `spec.database.postgres.password` field.
- Reconciler is create-oriented and does not reliably patch existing resources for all changes.
- Queue-mode topology is not modeled in the CRD.
- n8n env/envFrom/resource customization is limited — **the operator does not apply arbitrary environment variables from this repo’s ConfigMaps in Phase 1.**

## Compensating controls in this repository

- Git-tracked manifests keep password as `REPLACE_AT_DEPLOY_TIME_DO_NOT_COMMIT` placeholder only.
- CI fails if committed manifests include plaintext passwords or Secret resources.
- Staging-first update workflow and production promotion PR reduce upgrade blast radius.
- Weekly drift workflow tracks operator changes to support fast fork updates.

## Hardening env block (`security.n8nHardening`)

Values under `security.n8nHardening` in `platform-config/values.yaml` and the related ConfigMap are **target** settings for a future operator fork / Phase 2. **They are not injected into the n8n runtime by the upstream operator today.** Treat them as documentation of intent until Phase 2 delivers `env` / `envFrom` support; do not count them as enforced controls in Phase 1.
