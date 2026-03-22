#!/usr/bin/env python3
from __future__ import annotations

import os
import re
import sys
from typing import List
from urllib.parse import urlparse

from platform_config import get_path, load_platform_config

REQUIRED_KEYS = [
    "environment.strategy",
    "environment.timezone",
    "git.source.repoURL",
    "git.source.targetRevision",
    "exposure.mode",
    "argocd.namespace",
    "operator.version.staging",
    "operator.version.production",
    "n8n.version.target.staging",
    "n8n.version.target.production",
    "database.provider",
    "database.secretName",
    "database.databaseKey",
    "database.usernameKey",
    "database.passwordKey",
    "redis.provider",
    "redis.secretName",
    "redis.usernameKey",
    "redis.passwordKey",
    "externalServices.postgres.serviceName",
    "externalServices.postgres.port",
    "externalServices.redis.serviceName",
    "externalServices.redis.port",
    "alerts.slack.channel",
    "security.profile",
    "cloudflare.enabled",
    "cloudflare.accountId",
    "cloudflare.zoneId",
    "cloudflare.tunnel.name",
    "cloudflare.tunnel.secretName",
    "cloudflare.routes.webuiHostname",
    "cloudflare.routes.webhookHostname",
    "cloudflare.routes.webuiService",
    "cloudflare.routes.webhookService",
    "cloudflare.access.enabled",
    "cloudflare.access.webhook.protectWithAccess",
    "cloudflare.access.cognito.identityProviderId",
]


def _fail(msgs: List[str], msg: str) -> None:
    msgs.append(msg)


def _scalar_str(config: dict, path: str, errors: List[str]) -> str:
    v = get_path(config, path)
    if v is None:
        _fail(errors, f"Missing or empty: {path}")
        return ""
    if not isinstance(v, str):
        _fail(errors, f"{path} must be a string.")
        return ""
    s = v.strip()
    if not s:
        _fail(errors, f"{path} must be non-empty.")
    return s


def _strict_config() -> bool:
    return os.environ.get("N8N_MANAGER_STRICT_CONFIG", "").lower() in {"1", "true", "yes"}


def _no_placeholder(value: str, path: str, errors: List[str], *, always: bool = False) -> None:
    if not always and not _strict_config():
        return
    if "REPLACE_" in value or value.strip() in {"changeme", "TODO"}:
        _fail(errors, f"{path} still contains a placeholder value ({value!r}).")


def _hostname_ok(value: str, path: str, errors: List[str]) -> None:
    if not value or "REPLACE_" in value:
        return
    # Allow dots, hyphens, wildcards not expected — basic FQDN-ish check
    if not re.match(r"^[a-zA-Z0-9][a-zA-Z0-9.-]*$", value):
        _fail(errors, f"{path} does not look like a valid hostname ({value!r}).")


def _url_ok(value: str, path: str, errors: List[str]) -> None:
    if not value:
        return
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        _fail(errors, f"{path} must be an http(s) URL ({value!r}).")


def main() -> int:
    config = load_platform_config("platform-config/values.yaml")
    errors: List[str] = []

    missing = [key for key in REQUIRED_KEYS if get_path(config, key) is None]
    if missing:
        for item in missing:
            _fail(errors, f"Missing required config contract key: {item}")

    cf_enabled = bool(get_path(config, "cloudflare.enabled", False))
    cf_access_enabled = bool(get_path(config, "cloudflare.access.enabled", False))
    if cf_access_enabled and not cf_enabled:
        _fail(errors, "cloudflare.access.enabled cannot be true when cloudflare.enabled is false.")

    idp = _scalar_str(config, "cloudflare.access.cognito.identityProviderId", errors)
    if cf_access_enabled:
        _no_placeholder(idp, "cloudflare.access.cognito.identityProviderId", errors, always=True)

    for key in (
        "cloudflare.accountId",
        "cloudflare.zoneId",
    ):
        val = _scalar_str(config, key, errors)
        if val:
            _no_placeholder(val, key, errors, always=_strict_config())

    repo = _scalar_str(config, "git.source.repoURL", errors)
    if repo:
        parsed = urlparse(repo)
        if parsed.scheme != "https" or not parsed.netloc or "github.com" not in parsed.netloc:
            _fail(errors, "git.source.repoURL should be an https URL to a Git host (expected github.com).")
        _no_placeholder(repo, "git.source.repoURL", errors, always=True)

    rev = _scalar_str(config, "git.source.targetRevision", errors)
    if rev:
        _no_placeholder(rev, "git.source.targetRevision", errors, always=True)

    for hk in (
        "cloudflare.routes.webuiHostname",
        "cloudflare.routes.webhookHostname",
    ):
        h = _scalar_str(config, hk, errors)
        if h:
            _no_placeholder(h, hk, errors, always=_strict_config())
            _hostname_ok(h, hk, errors)

    for sk in ("cloudflare.routes.webuiService", "cloudflare.routes.webhookService"):
        s = _scalar_str(config, sk, errors)
        if s:
            _url_ok(s, sk, errors)

    webhook_protect = get_path(config, "cloudflare.access.webhook.protectWithAccess")
    if webhook_protect is not None and not isinstance(webhook_protect, bool):
        _fail(errors, "cloudflare.access.webhook.protectWithAccess must be a boolean.")

    if errors:
        print("Platform config contract validation failed:")
        for item in errors:
            print(f"- {item}")
        return 1

    print("Platform config contract validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
