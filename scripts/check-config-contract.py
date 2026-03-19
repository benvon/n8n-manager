#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path

from platform_config import get_path, load_platform_config

REQUIRED_KEYS = [
    "environment.strategy",
    "exposure.mode",
    "argocd.mode",
    "argocd.install.version",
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
    "cloudflare.routes.argocdHostname",
    "cloudflare.routes.webuiService",
    "cloudflare.routes.webhookService",
    "cloudflare.routes.argocdService",
    "cloudflare.access.enabled",
    "cloudflare.access.cognito.identityProviderId",
]


def main() -> int:
    config = load_platform_config("platform-config/values.yaml")
    missing = [key for key in REQUIRED_KEYS if get_path(config, key) is None]

    if missing:
        print("Missing required config contract keys:")
        for item in missing:
            print(f"- {item}")
        return 1

    mode = str(get_path(config, "argocd.mode", "existing"))
    if mode not in {"existing", "managed"}:
        print("argocd.mode must be either 'existing' or 'managed'.")
        return 1

    pinned = str(get_path(config, "argocd.install.version", ""))
    install_file = Path("argocd/install/kustomization.yaml").read_text(encoding="utf-8")
    match = re.search(r"argoproj/argo-cd/([^/]+)/manifests/install\.yaml", install_file)
    if not match:
        print("argocd/install/kustomization.yaml does not contain a pinned Argo CD install URL.")
        return 1
    manifest_version = match.group(1)
    if pinned != manifest_version:
        print(
            "Argo CD version mismatch between platform config and install manifest: "
            f"values.yaml={pinned}, install={manifest_version}"
        )
        return 1

    cf_enabled = bool(get_path(config, "cloudflare.enabled", False))
    cf_access_enabled = bool(get_path(config, "cloudflare.access.enabled", False))
    if cf_access_enabled and not cf_enabled:
        print("cloudflare.access.enabled cannot be true when cloudflare.enabled is false.")
        return 1

    idp = str(get_path(config, "cloudflare.access.cognito.identityProviderId", ""))
    if cf_access_enabled and not idp:
        print("cloudflare.access.cognito.identityProviderId must be set when cloudflare.access.enabled is true.")
        return 1

    print("Platform config contract validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
