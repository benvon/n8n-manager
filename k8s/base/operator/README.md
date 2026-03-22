# Operator manifests

Phase 1 pulls upstream install YAML from a pinned Git tag in each environment overlay (`k8s/overlays/*/kustomization.yaml`).

The upstream bundle may reference a **stale controller image tag**. Each overlay therefore sets a Kustomize **`images`** entry so the running operator image matches **`platform-config/versions.yaml`** (`operator.staging` / `operator.production`). CI asserts the rendered Deployment image against those pins (`scripts/check_operator_deployment_image.py`).

When you bump the operator version, keep the remote resource URL, **`images.newTag`**, and `platform-config/versions.yaml` in sync (Renovate and the **Promote Staging To Production** workflow update production; mirror changes in staging when needed).

Phase 2 introduces a forked operator image and CRD extensions (`docs/phase2-operator-fork.md`).
