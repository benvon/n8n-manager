# Patch 0001: CRD Extensions For Secrets And Runtime Overrides

Target files in operator fork:

- `api/v1alpha1/n8n_types.go`
- `config/crd/bases/n8n.slys.dev_n8ns.yaml`
- `internal/controller/helpers.go`

Summary:

- Introduce `passwordSecretRef`.
- Add optional `runtime.image`, `runtime.env`, `runtime.envFrom`, `runtime.resources`.
- Preserve compatibility with existing `password` for transition window.
