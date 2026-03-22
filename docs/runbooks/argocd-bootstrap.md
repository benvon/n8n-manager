# Argo CD Onboarding Runbook

Argo CD is **not** installed or upgraded by this repository. Install and operate the Argo CD control plane separately, then use this runbook to register **n8n-manager** as a GitOps app.

## Prerequisites

1. Argo CD is running (typical namespace: `argocd`).
2. `kubectl` context targets the cluster where Argo CD runs.
3. `git.source.repoURL` and `git.source.targetRevision` in `platform-config/values.yaml` match the Git repository Argo CD should pull (use your fork if applicable).
4. Argo manifest files under `argocd/` list the same repo URL and revision — sync from config before committing:

```bash
pip install -r scripts/requirements.txt
python scripts/sync_argocd_git_sources.py
```

CI enforces this with `python scripts/sync_argocd_git_sources.py --check`.

## Apply onboarding manifests

Apply the AppProject and root Application (order is handled by applying both; the project must exist before child apps sync):

```bash
pip install -r scripts/requirements.txt
python scripts/bootstrap_argo_apps.py
```

Optional dry run:

```bash
python scripts/bootstrap_argo_apps.py --dry-run
```

## What gets synced

- The **root** Application points at `argocd/apps` and syncs the **production** Application (and AppProject) by default. See [architecture](../architecture.md) for the staging vs production model.
- The root Application uses Argo CD’s **`default` project**; workload Applications use **`n8n-manager`** (`AppProject` in `argocd/projects/`). The `AppProject` allows destinations in **`n8n-system`** and **`argocd`**.

## References

- Bootstrap paths: `argocd.bootstrap.projectManifestPath` and `argocd.bootstrap.rootApplicationPath` in `platform-config/values.yaml`.
