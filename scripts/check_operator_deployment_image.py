#!/usr/bin/env python3
"""Ensure the operator controller image tag in rendered manifests matches platform-config/versions.yaml."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml

from lib_versions import read_versions

ROOT = Path(__file__).resolve().parent.parent
IMAGE_PATTERN = re.compile(r"^(?:.*\/)?jakub-k-slys\/n8n-operator:(.+)$")


def _extract_tags_from_docs(docs: list) -> set[str]:
    tags: set[str] = set()
    for doc in docs:
        if not isinstance(doc, dict):
            continue
        if doc.get("kind") != "Deployment":
            continue
        for c in doc.get("spec", {}).get("template", {}).get("spec", {}).get("containers", []) or []:
            image = c.get("image") or ""
            m = IMAGE_PATTERN.match(image)
            if m:
                tags.add(m.group(1))
    return tags


def main() -> int:
    overlay = sys.argv[1] if len(sys.argv) > 1 else "k8s/overlays/staging"
    versions = read_versions(str(ROOT / "platform-config/versions.yaml"))
    track = "staging" if "/staging" in overlay.replace("\\", "/") else "production"
    expected = versions["operator"][track]

    proc = subprocess.run(
        ["kubectl", "kustomize", str(ROOT / overlay)],
        check=True,
        capture_output=True,
        text=True,
    )
    docs = list(yaml.safe_load_all(proc.stdout))
    tags = _extract_tags_from_docs(docs)
    if not tags:
        print("No jakub-k-slys/n8n-operator Deployment image found in render output.", file=sys.stderr)
        return 1
    if len(tags) > 1:
        print(f"Multiple operator image tags in render (ambiguous): {tags}", file=sys.stderr)
        return 1
    found = next(iter(tags))
    if found != expected:
        print(
            f"Operator image tag mismatch: versions.yaml expects {expected!r}, "
            f"rendered Deployment uses {found!r} (overlay {overlay}).",
            file=sys.stderr,
        )
        return 1
    print(f"Operator deployment image tag matches versions.yaml ({expected}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
