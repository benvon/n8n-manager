# Patch 0002: Reconciliation Update Semantics

Target files in operator fork:

- `internal/controller/resource_management.go`
- `internal/controller/deployment.go`
- `internal/controller/network.go`

Summary:

- Replace create-if-missing reconcile path with create-or-patch behavior.
- Ensure spec changes trigger deployment spec updates.
- Ensure deterministic labels/selectors and safe rollout strategy.
