#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

render_overlay() {
  local overlay="$1"
  if command -v kubectl >/dev/null 2>&1; then
    kubectl kustomize "k8s/overlays/${overlay}"
  elif command -v kustomize >/dev/null 2>&1; then
    kustomize build "k8s/overlays/${overlay}"
  else
    echo "kubectl or kustomize is required" >&2
    exit 1
  fi
}

assert_contains() {
  local haystack="$1"
  local needle="$2"
  local message="$3"
  if ! grep -q "$needle" <<<"$haystack"; then
    echo "[ERROR] ${message}" >&2
    exit 1
  fi
}

for overlay in staging production; do
  echo "Validating overlay: ${overlay}"
  rendered="$(render_overlay "$overlay")"

  assert_contains "$rendered" "kind: Namespace" "Namespace missing in ${overlay}"
  assert_contains "$rendered" "pod-security.kubernetes.io/enforce: restricted" "Pod Security enforce label missing in ${overlay}"
  assert_contains "$rendered" "name: default-deny" "Default deny network policy missing in ${overlay}"
  assert_contains "$rendered" "name: postgres-external" "postgres ExternalName service missing in ${overlay}"
  assert_contains "$rendered" "name: redis-external" "redis ExternalName service missing in ${overlay}"

  if grep -qE '^kind: Secret$' <<<"$rendered"; then
    echo "[ERROR] Secret objects are not allowed in git-tracked manifests (${overlay})." >&2
    echo "Use manual out-of-band secret creation and reference only names/keys." >&2
    exit 1
  fi

  if grep -E '^[[:space:]]+password:[[:space:]]+[^[:space:]#]+' <<<"$rendered" | grep -Ev 'REPLACE_|<redacted>|\$\{' >/dev/null; then
    echo "[ERROR] Plaintext password value detected in rendered manifest (${overlay})." >&2
    exit 1
  fi

  if grep -qE '^\s+type:\s+LoadBalancer$' <<<"$rendered"; then
    echo "[ERROR] Public LoadBalancer Service detected (${overlay})." >&2
    exit 1
  fi

  if grep -qE '^kind:\s+Ingress$' <<<"$rendered"; then
    echo "[ERROR] Ingress resources are forbidden by private-only baseline (${overlay})." >&2
    exit 1
  fi

done

echo "Manifest policy validation passed."
