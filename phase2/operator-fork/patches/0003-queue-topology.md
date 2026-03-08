# Patch 0003: Queue Topology Support

Target files in operator fork:

- `api/v1alpha1/n8n_types.go`
- `internal/controller/deployment.go`
- `internal/controller/resources.go`

Summary:

- Add queue mode and separate main/worker settings.
- Reconcile dedicated worker deployment(s).
- Support Redis env injection and worker-specific scaling.
