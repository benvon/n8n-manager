# Managed PostgreSQL and Redis Prerequisites

This runbook prepares externally managed PostgreSQL and Redis for n8n-manager.

**Overlays:** patch **production** for the long-lived stack that Argo CD syncs by default. Patch **staging** when you use that overlay for CI renders or optional pre-production cluster tests (see [architecture.md](../architecture.md)).

## PostgreSQL prerequisites

- Version: PostgreSQL 14+
- TLS: required (`sslmode=require`)
- Network: allow inbound from cluster egress CIDR(s)
- Database and role bootstrap (example):

```sql
CREATE ROLE n8n_app LOGIN PASSWORD '<strong-password>';
CREATE DATABASE n8n OWNER n8n_app;
\c n8n
GRANT CONNECT, TEMP ON DATABASE n8n TO n8n_app;
GRANT USAGE, CREATE ON SCHEMA public TO n8n_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO n8n_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT, UPDATE ON SEQUENCES TO n8n_app;
```

## Redis prerequisites

- Version: Redis 6+
- TLS: required
- Network: allow inbound from cluster egress CIDR(s)
- ACL/user bootstrap example:

```redis
ACL SETUSER n8n_app on >strong-password ~* +@all
```

If your provider does not support ACL user names, only password auth is acceptable for Phase 1.

## Kubernetes secret requirements

Create secrets in namespace `n8n-system`:

```bash
kubectl -n n8n-system create secret generic n8n-db-credentials \
  --from-literal=database='n8n' \
  --from-literal=username='n8n_app' \
  --from-literal=password='<db-password>'

kubectl -n n8n-system create secret generic n8n-redis-credentials \
  --from-literal=username='n8n_app' \
  --from-literal=password='<redis-password>'
```

## External service abstraction requirements

Set provider endpoint hostnames in:

- `k8s/overlays/staging/external-services-patch.yaml`
- `k8s/overlays/production/external-services-patch.yaml`

These define `ExternalName` services consumed by n8n:

- `postgres-external.n8n-system.svc.cluster.local`
- `redis-external.n8n-system.svc.cluster.local`

## Preflight validation

1. Validate required secret keys:

```bash
./scripts/check-managed-datastores.sh
```

2. Validate in-cluster connectivity before syncing n8n:

```bash
RUN_JOB=true ./scripts/check-managed-datastores.sh
```

The same connectivity job runs as an Argo CD `PreSync` hook.
