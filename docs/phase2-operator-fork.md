# Phase 2 Operator Fork Plan

## Goals

- Add `passwordSecretRef` and deprecate plaintext password path.
- Add n8n image/version override fields independent of operator build-time pin.
- Add env/envFrom/resources controls.
- Add queue topology fields (`main`, `worker`, replicas).
- Move reconciliation behavior to create-or-patch for managed resources.

## Proposed CRD extensions

```yaml
spec:
  database:
    postgres:
      host: string
      port: 5432
      database: string
      user: string
      passwordSecretRef:
        name: string
        key: string
  runtime:
    image: ghcr.io/n8n-io/n8n:2.11.1
    envFrom:
      - secretRef:
          name: n8n-runtime
  topology:
    mode: queue
    main:
      replicas: 2
    worker:
      replicas: 3
```

## Acceptance criteria

- Updating CRD version/image/env fields updates live Deployment(s) without manual delete/recreate.
- Password is sourced from secret reference and plaintext path is rejected by validation (after migration window).
- Queue mode creates distinct main/worker workloads and survives rollout/rollback tests.
