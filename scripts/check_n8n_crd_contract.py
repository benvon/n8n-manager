#!/usr/bin/env python3
"""Validate merged N8n CR spec against the N8n CRD from the pinned operator install."""

from __future__ import annotations

import re
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

import yaml

ROOT = Path(__file__).resolve().parent.parent


def _operator_version_from_overlay(overlay_kustomization: Path) -> str:
    text = overlay_kustomization.read_text(encoding="utf-8")
    m = re.search(
        r"githubusercontent\.com/jakub-k-slys/n8n-operator/([^/]+)/dist/install\.yaml",
        text,
    )
    if not m:
        raise SystemExit(f"No pinned operator URL in {overlay_kustomization}")
    return m.group(1)


def _fetch_install_docs(version: str) -> List[Dict[str, Any]]:
    url = f"https://raw.githubusercontent.com/jakub-k-slys/n8n-operator/{version}/dist/install.yaml"
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "n8n-manager-crd-check")
    with urllib.request.urlopen(req, timeout=60) as res:
        raw = res.read().decode("utf-8")
    return [d for d in yaml.safe_load_all(raw) if d]


def _n8n_crd_schema(docs: List[Dict[str, Any]]) -> Dict[str, Any]:
    for doc in docs:
        if doc.get("kind") != "CustomResourceDefinition":
            continue
        if doc.get("spec", {}).get("names", {}).get("kind") != "N8n":
            continue
        versions = doc.get("spec", {}).get("versions") or []
        if not versions:
            continue
        schema = versions[0].get("schema", {}).get("openAPIV3Schema")
        if isinstance(schema, dict):
            return schema
    raise SystemExit("N8n CustomResourceDefinition with openAPIV3Schema not found in operator install.")


def _validate_under_schema(obj: Any, schema: Any, path: str, errors: List[str]) -> None:
    if schema is None:
        return
    if not isinstance(schema, dict):
        return
    stype = schema.get("type")
    if stype == "object" or "properties" in schema:
        props = schema.get("properties") or {}
        if isinstance(obj, dict):
            for key, val in obj.items():
                sub = props.get(key)
                if sub is None:
                    errors.append(f"Unsupported field (not in CRD schema): {path}.{key}")
                    continue
                _validate_under_schema(val, sub, f"{path}.{key}", errors)
        return
    if stype == "array" and isinstance(obj, list):
        items = schema.get("items") or {}
        for i, item in enumerate(obj):
            _validate_under_schema(item, items, f"{path}[{i}]", errors)


def main() -> int:
    overlay_dir = sys.argv[1] if len(sys.argv) > 1 else "k8s/overlays/staging"
    overlay = ROOT / overlay_dir / "kustomization.yaml"
    version = _operator_version_from_overlay(overlay)
    docs = _fetch_install_docs(version)
    root_schema = _n8n_crd_schema(docs)

    proc = subprocess.run(
        ["kubectl", "kustomize", str(ROOT / overlay_dir)],
        check=True,
        capture_output=True,
        text=True,
    )
    rendered = [d for d in yaml.safe_load_all(proc.stdout) if d]
    n8n = next((d for d in rendered if d.get("kind") == "N8n"), None)
    if not n8n:
        raise SystemExit(f"No N8n resource in kubectl kustomize {overlay_dir}")

    spec = n8n.get("spec") or {}
    spec_schema = root_schema.get("properties", {}).get("spec")
    errors: List[str] = []
    _validate_under_schema(spec, spec_schema, "spec", errors)

    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        print(
            f"\nCRD contract check failed (operator {version}, overlay {overlay_dir}). "
            "Adjust N8n manifests to match the CRD or update the operator pin.",
            file=sys.stderr,
        )
        return 1

    print(f"N8n CR spec matches operator CRD schema (operator {version}, overlay {overlay_dir}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
