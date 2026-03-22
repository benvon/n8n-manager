#!/usr/bin/env python3
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from lib_versions import read_versions, update_versions_file


def update_operator_overlay(path: str, new_version: str) -> None:
    file_path = Path(path)
    lines = file_path.read_text(encoding="utf-8").splitlines()
    updated: list[str] = []
    pending_operator_image = False
    for line in lines:
        if "raw.githubusercontent.com/jakub-k-slys/n8n-operator/" in line and "/dist/install.yaml" in line:
            prefix, suffix = line.split("/jakub-k-slys/n8n-operator/", 1)
            _, right = suffix.split("/dist/install.yaml", 1)
            line = f"{prefix}/jakub-k-slys/n8n-operator/{new_version}/dist/install.yaml{right}"
        stripped = line.strip()
        # Kustomize images use list items: "  - name: ..." -> stripped "- name: ..."
        is_image_name_line = stripped.startswith("- name:") or stripped.startswith("name:")
        if is_image_name_line and "jakub-k-slys/n8n-operator" in stripped:
            pending_operator_image = True
        elif pending_operator_image and stripped.startswith("newTag:"):
            indent = line[: len(line) - len(line.lstrip())]
            line = f'{indent}newTag: "{new_version}"'
            pending_operator_image = False
        elif is_image_name_line:
            pending_operator_image = False
        updated.append(line)
    file_path.write_text("\n".join(updated) + "\n", encoding="utf-8")


def append_history(old_operator: str, old_n8n: str, new_operator: str, new_n8n: str) -> None:
    history = Path("platform-config/version-history.md")
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    line = f"- {timestamp}: production operator `{old_operator}` -> `{new_operator}`, n8n `{old_n8n}` -> `{new_n8n}`"
    if history.exists():
        content = history.read_text(encoding="utf-8").rstrip()
        if content:
            history.write_text(content + "\n" + line + "\n", encoding="utf-8")
        else:
            history.write_text(line + "\n", encoding="utf-8")
    else:
        history.write_text("# Production Promotion History\n\n" + line + "\n", encoding="utf-8")


def main() -> int:
    versions = read_versions("platform-config/versions.yaml")
    staging_operator = versions["operator"]["staging"]
    staging_n8n = versions["n8n"]["staging"]

    old_operator, old_n8n = update_versions_file(staging_operator, staging_n8n)
    update_operator_overlay("k8s/overlays/production/kustomization.yaml", staging_operator)
    append_history(old_operator, old_n8n, staging_operator, staging_n8n)

    print(
        f"Promoted production versions: operator {old_operator} -> {staging_operator}, "
        f"n8n {old_n8n} -> {staging_n8n}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
