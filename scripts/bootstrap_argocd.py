#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess

from platform_config import get_path, load_platform_config


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bootstrap existing or managed Argo CD, then apply n8n-manager root app.")
    parser.add_argument("--mode", choices=["existing", "managed"], default="", help="Override platform-config argocd mode")
    parser.add_argument("--skip-root-app", action="store_true", help="Only install/validate Argo CD, skip root app apply")
    parser.add_argument("--timeout", default="10m", help="Rollout wait timeout for managed installation")
    return parser.parse_args()


def ensure_argocd_existing(namespace: str) -> None:
    run(["kubectl", "get", "namespace", namespace])
    run(["kubectl", "-n", namespace, "get", "deploy", "argocd-server"])


def install_argocd_managed(namespace: str, timeout: str) -> None:
    if subprocess.run(["kubectl", "get", "namespace", namespace], check=False).returncode != 0:
        run(["kubectl", "create", "namespace", namespace])
    run(["kubectl", "apply", "-k", "argocd/install"])
    run(["kubectl", "-n", namespace, "rollout", "status", "deployment/argocd-server", f"--timeout={timeout}"])
    run(["kubectl", "-n", namespace, "rollout", "status", "deployment/argocd-repo-server", f"--timeout={timeout}"])
    run(["kubectl", "-n", namespace, "rollout", "status", "statefulset/argocd-application-controller", f"--timeout={timeout}"])


def apply_root_app() -> None:
    run(["kubectl", "apply", "-f", "argocd/root-application.yaml"])


def main() -> int:
    args = parse_args()
    config = load_platform_config()

    configured_mode = str(get_path(config, "argocd.mode", "existing"))
    mode = args.mode or configured_mode
    namespace = str(get_path(config, "argocd.namespace", "argocd"))
    if namespace != "argocd":
        raise SystemExit("Custom Argo CD namespace is not supported yet; use argocd.")

    if mode == "managed":
        install_argocd_managed(namespace, args.timeout)
    else:
        ensure_argocd_existing(namespace)

    if not args.skip_root_app:
        apply_root_app()

    print(f"Bootstrap complete (mode={mode}, namespace={namespace}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
