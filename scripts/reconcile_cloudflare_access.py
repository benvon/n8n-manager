#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List
from urllib import request

from platform_config import get_path, load_platform_config

API_ROOT = "https://api.cloudflare.com/client/v4"


def api_request(method: str, path: str, token: str, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    req = request.Request(f"{API_ROOT}{path}", data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    with request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8")
    parsed = json.loads(body)
    if not parsed.get("success"):
        raise RuntimeError(f"Cloudflare API failed for {method} {path}: {body}")
    return parsed


def upsert_access_application(account_id: str, token: str, name: str, domain: str, session_duration: str) -> str:
    app_path = f"/accounts/{account_id}/access/apps"
    existing = api_request("GET", app_path, token)
    matches: List[Dict[str, Any]] = [a for a in existing.get("result", []) if a.get("name") == name]

    payload = {
        "name": name,
        "domain": domain,
        "type": "self_hosted",
        "session_duration": session_duration,
    }

    if matches:
        app_id = matches[0]["id"]
        api_request("PUT", f"{app_path}/{app_id}", token, payload)
        return app_id

    created = api_request("POST", app_path, token, payload)
    return created["result"]["id"]


def upsert_allow_policy(account_id: str, token: str, app_id: str, policy_name: str, idp_id: str) -> None:
    path = f"/accounts/{account_id}/access/apps/{app_id}/policies"
    existing = api_request("GET", path, token)
    matches: List[Dict[str, Any]] = [p for p in existing.get("result", []) if p.get("name") == policy_name]

    payload = {
        "name": policy_name,
        "decision": "allow",
        "precedence": 1,
        "include": [{"login_method": {"id": idp_id}}],
        "require": [],
        "exclude": [],
    }

    if matches:
        api_request("PUT", f"{path}/{matches[0]['id']}", token, payload)
    else:
        api_request("POST", path, token, payload)


def main() -> int:
    config = load_platform_config("platform-config/values.yaml")
    if not get_path(config, "cloudflare.enabled", False):
        print("cloudflare.enabled is false; nothing to reconcile.")
        return 0

    if not get_path(config, "cloudflare.access.enabled", False):
        print("cloudflare.access.enabled is false; tunnel config remains Kubernetes-managed only.")
        return 0

    token = os.getenv("CLOUDFLARE_API_TOKEN", "")
    if not token:
        print("CLOUDFLARE_API_TOKEN is required.", file=sys.stderr)
        return 2

    account_id = str(get_path(config, "cloudflare.accountId"))
    session_duration = str(get_path(config, "cloudflare.access.sessionDuration", "24h"))
    idp_id = str(get_path(config, "cloudflare.access.cognito.identityProviderId"))

    webui_host = str(get_path(config, "cloudflare.routes.webuiHostname"))
    webhook_host = str(get_path(config, "cloudflare.routes.webhookHostname"))
    protect_webhooks = bool(get_path(config, "cloudflare.access.webhook.protectWithAccess", False))

    webui_app_id = upsert_access_application(account_id, token, "n8n-webui", webui_host, session_duration)
    upsert_allow_policy(account_id, token, webui_app_id, "allow-cognito-users", idp_id)

    if protect_webhooks:
        webhook_app_id = upsert_access_application(
            account_id, token, "n8n-webhooks", webhook_host, session_duration
        )
        upsert_allow_policy(account_id, token, webhook_app_id, "allow-cognito-users", idp_id)
        print(
            f"Reconciled Cloudflare Access apps for {webui_host} and {webhook_host} "
            "(webhook hostname behind Access — ensure callers use service tokens or compatible auth)."
        )
    else:
        print(
            f"Reconciled Cloudflare Access for web UI only ({webui_host}). "
            f"Webhook hostname {webhook_host} is not behind Access (tunnel only)."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
