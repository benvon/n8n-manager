#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${NAMESPACE:-n8n-system}"
APP_NAME="${APP_NAME:-n8n}"
TIMEOUT="${TIMEOUT:-300s}"

kubectl -n "${NAMESPACE}" wait --for=condition=available deployment/"${APP_NAME}" --timeout="${TIMEOUT}"
kubectl -n "${NAMESPACE}" get svc "${APP_NAME}" >/dev/null
kubectl -n "${NAMESPACE}" get n8n.n8n.slys.dev "${APP_NAME}" >/dev/null

# Verify core DB configuration is present on the deployment.
kubectl -n "${NAMESPACE}" get deployment "${APP_NAME}" -o jsonpath='{.spec.template.spec.containers[0].env[*].name}' | grep -q 'DB_POSTGRESDB_HOST'

# ServiceMonitor is not guaranteed in Phase 1 / without metrics enabled on the N8n CR.
if kubectl -n "${NAMESPACE}" get servicemonitor "${APP_NAME}" >/dev/null 2>&1; then
  echo "ServiceMonitor present; metrics wiring check satisfied."
else
  echo "ServiceMonitor not found (optional for Phase 1); skipping metrics wiring assertion."
fi

echo "Smoke checks passed for ${NAMESPACE}/${APP_NAME}."
