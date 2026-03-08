#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${1:-${ROOT_DIR}/.rendered}"
mkdir -p "${OUT_DIR}"

for overlay in staging production; do
  if command -v kubectl >/dev/null 2>&1; then
    kubectl kustomize "${ROOT_DIR}/k8s/overlays/${overlay}" > "${OUT_DIR}/${overlay}.yaml"
  elif command -v kustomize >/dev/null 2>&1; then
    kustomize build "${ROOT_DIR}/k8s/overlays/${overlay}" > "${OUT_DIR}/${overlay}.yaml"
  else
    echo "kubectl or kustomize is required" >&2
    exit 1
  fi
  echo "Rendered ${overlay} -> ${OUT_DIR}/${overlay}.yaml"
done
