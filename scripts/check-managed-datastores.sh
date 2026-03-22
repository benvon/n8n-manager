#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

NAMESPACE="${NAMESPACE:-n8n-system}"
RUN_JOB="${RUN_JOB:-false}"
TIMEOUT="${TIMEOUT:-300s}"

cfg() {
  python3 scripts/platform_config.py "$1"
}

db_secret="$(cfg database.secretName)"
redis_secret="$(cfg redis.secretName)"
postgres_service="$(cfg externalServices.postgres.serviceName)"
redis_service="$(cfg externalServices.redis.serviceName)"

required_db_keys=(
  "$(cfg database.databaseKey)"
  "$(cfg database.usernameKey)"
  "$(cfg database.passwordKey)"
)

# Password is required; username is optional (password-only Redis is valid — see
# n8n-datastore-prereq-check Job and docs/runbooks/managed-datastores.md).
required_redis_keys=(
  "$(cfg redis.passwordKey)"
)

echo "Checking managed datastore secrets in namespace: ${NAMESPACE}"
kubectl -n "$NAMESPACE" get secret "$db_secret" >/dev/null
kubectl -n "$NAMESPACE" get secret "$redis_secret" >/dev/null
kubectl -n "$NAMESPACE" get service "$postgres_service" >/dev/null
kubectl -n "$NAMESPACE" get service "$redis_service" >/dev/null

postgres_type="$(kubectl -n "$NAMESPACE" get service "$postgres_service" -o jsonpath='{.spec.type}')"
redis_type="$(kubectl -n "$NAMESPACE" get service "$redis_service" -o jsonpath='{.spec.type}')"
if [[ "$postgres_type" != "ExternalName" || "$redis_type" != "ExternalName" ]]; then
  echo "Expected ExternalName services for managed datastores." >&2
  exit 1
fi

for key in "${required_db_keys[@]}"; do
  kubectl -n "$NAMESPACE" get secret "$db_secret" -o jsonpath="{.data.${key}}" | grep -q .
done

for key in "${required_redis_keys[@]}"; do
  kubectl -n "$NAMESPACE" get secret "$redis_secret" -o jsonpath="{.data.${key}}" | grep -q .
done

echo "Required managed datastore secret keys are present."

if [[ "$RUN_JOB" == "true" ]]; then
  echo "Running in-cluster connectivity job..."
  kubectl -n "$NAMESPACE" delete job n8n-datastore-prereq-check --ignore-not-found
  kubectl -n "$NAMESPACE" apply -f k8s/base/n8n/n8n-datastore-prereq-check.yaml
  kubectl -n "$NAMESPACE" wait --for=condition=complete job/n8n-datastore-prereq-check --timeout="$TIMEOUT"
  echo "Managed datastore connectivity check job passed."
fi
