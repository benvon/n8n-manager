#!/usr/bin/env bash
set -euo pipefail

FORK_REPO_URL="${FORK_REPO_URL:-}"
FORK_REF="${FORK_REF:-main}"

if [[ -z "${FORK_REPO_URL}" ]]; then
  echo "FORK_REPO_URL is required (for example: https://github.com/<org>/n8n-operator.git)." >&2
  exit 1
fi

workdir="$(mktemp -d)"
trap 'rm -rf "$workdir"' EXIT

git clone --depth 1 --branch "${FORK_REF}" "${FORK_REPO_URL}" "$workdir/operator"

pushd "$workdir/operator" >/dev/null

go test ./...
popd >/dev/null

echo "Operator fork regression tests passed for ${FORK_REPO_URL}@${FORK_REF}."
