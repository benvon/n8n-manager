# Argo CD Bootstrap Runbook

## Mode: existing

1. Ensure Argo CD is already running in namespace `argocd`.
2. Set in `platform-config/values.yaml`:

```yaml
argocd:
  mode: "existing"
```

3. Bootstrap n8n-manager apps:

```bash
python scripts/bootstrap_argocd.py
```

## Mode: managed

1. Pin Argo CD version in:
- `platform-config/values.yaml` (`argocd.install.version`)
- `argocd/install/kustomization.yaml` (must match)

2. Set mode:

```yaml
argocd:
  mode: "managed"
```

3. Install and bootstrap:

```bash
python scripts/bootstrap_argocd.py
```
