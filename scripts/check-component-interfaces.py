#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import List


ROOT = Path(__file__).resolve().parent.parent


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def require_file(path: str, errors: List[str]) -> None:
    if not (ROOT / path).exists():
        errors.append(f"Missing required interface file: {path}")


def check_versions_contract(errors: List[str]) -> None:
    versions = read("platform-config/versions.yaml")
    required = [
        r"^operator:\s*$",
        r"^\s{2}staging:\s*\".+\"\s*$",
        r"^\s{2}production:\s*\".+\"\s*$",
        r"^n8n:\s*$",
    ]
    for pattern in required:
        if not re.search(pattern, versions, re.MULTILINE):
            errors.append(f"versions.yaml missing required key shape: {pattern}")


def check_argocd_interface(errors: List[str]) -> None:
    staging = read("argocd/apps/staging.yaml")
    production = read("argocd/apps/production.yaml")

    if "path: k8s/overlays/staging" not in staging:
        errors.append("ArgoCD staging app must point to k8s/overlays/staging.")
    if "path: k8s/overlays/production" not in production:
        errors.append("ArgoCD production app must point to k8s/overlays/production.")


def check_python_boundaries(errors: List[str]) -> None:
    scripts_dir = ROOT / "scripts"
    allowed_internal_import = "lib_versions"
    for script in scripts_dir.glob("*.py"):
        if script.name == Path(__file__).name:
            continue

        for line in script.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("from "):
                module = line.split()[1].split(".")[0]
                if module.startswith("lib_") and module != allowed_internal_import:
                    errors.append(
                        f"{script.relative_to(ROOT)} imports internal module '{module}', "
                        f"but only '{allowed_internal_import}' is allowed by interface contract."
                    )


def main() -> int:
    errors: List[str] = []

    require_file("platform-config/interfaces.yaml", errors)
    require_file("platform-config/values.yaml", errors)
    require_file("platform-config/versions.yaml", errors)
    require_file("argocd/apps/staging.yaml", errors)
    require_file("argocd/apps/production.yaml", errors)

    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        return 1

    check_versions_contract(errors)
    check_argocd_interface(errors)
    check_python_boundaries(errors)

    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        return 1

    print("Component interface boundary checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
