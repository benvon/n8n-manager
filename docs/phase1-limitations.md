# Phase 1 Limitations And Compensating Controls

## Upstream operator constraints

- CRD currently requires a plaintext `spec.database.postgres.password` field.
- Reconciler is create-oriented and does not reliably patch existing resources for all changes.
- Queue-mode topology is not modeled in the CRD.
- n8n env/envFrom/resource customization is limited.

## Compensating controls in this repository

- Git-tracked manifests keep password as `REPLACE_AT_DEPLOY_TIME_DO_NOT_COMMIT` placeholder only.
- CI fails if committed manifests include plaintext passwords or Secret resources.
- Staging-first update workflow and production promotion PR reduce upgrade blast radius.
- Weekly drift workflow tracks operator changes to support fast fork updates.
