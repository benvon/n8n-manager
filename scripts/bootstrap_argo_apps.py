#!/usr/bin/env python3
"""Apply Argo CD AppProject and root Application (onboarding only; Argo CD itself is external)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from platform_config import get_path, load_platform_config

ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Apply n8n-manager AppProject and root Application into an existing Argo CD."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print kubectl commands without executing.",
    )
    return parser.parse_args()


def resolve_path(config_path: str) -> Path:
    p = Path(config_path)
    return p if p.is_absolute() else ROOT / p


def main() -> int:
    args = parse_args()
    config = load_platform_config()
    project_path = resolve_path(
        str(get_path(config, "argocd.bootstrap.projectManifestPath", "argocd/projects/n8n-manager-project.yaml"))
    )
    root_path = resolve_path(
        str(get_path(config, "argocd.bootstrap.rootApplicationPath", "argocd/root-application.yaml"))
    )

    for path in (project_path, root_path):
        if not path.is_file():
            print(f"Missing manifest: {path}", file=sys.stderr)
            return 1

    cmds = [
        ["kubectl", "apply", "-f", str(project_path)],
        ["kubectl", "apply", "-f", str(root_path)],
    ]
    if args.dry_run:
        for c in cmds:
            print(" ".join(c))
        return 0

    for c in cmds:
        run(c)
    print("Onboarding apply complete (AppProject + root Application).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
