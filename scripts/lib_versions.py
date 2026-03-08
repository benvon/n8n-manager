#!/usr/bin/env python3
"""Shared helpers for reading version pins and comparing semantic versions."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Tuple


def normalize_version(raw: str) -> str:
    value = raw.strip()
    if value.startswith("n8n@"):
        value = value[4:]
    if value.startswith("v") and re.match(r"^v\d", value):
        value = value[1:]
    return value


def semver_tuple(raw: str) -> Tuple[int, int, int, str]:
    value = normalize_version(raw)
    match = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$", value)
    if not match:
        return (0, 0, 0, value)
    return (int(match.group(1)), int(match.group(2)), int(match.group(3)), value)


def is_newer(candidate: str, baseline: str) -> bool:
    return semver_tuple(candidate)[:3] > semver_tuple(baseline)[:3]


def read_versions(path: str = "platform-config/versions.yaml") -> Dict[str, Dict[str, str]]:
    content = Path(path).read_text(encoding="utf-8").splitlines()
    root: Dict[str, Dict[str, str]] = {}
    section = ""
    for line in content:
        if not line.strip() or line.strip().startswith("#"):
            continue
        if not line.startswith(" ") and line.endswith(":"):
            section = line.rstrip(":").strip()
            root[section] = {}
            continue
        if section and re.match(r"^\s{2}[a-zA-Z0-9_-]+:\s*", line):
            key, value = line.strip().split(":", 1)
            root[section][key] = value.strip().strip('"')
    return root


def update_versions_file(
    staging_operator: str,
    staging_n8n: str,
    *,
    path: str = "platform-config/versions.yaml",
) -> Tuple[str, str]:
    versions = read_versions(path)
    old_operator = versions["operator"]["production"]
    old_n8n = versions["n8n"]["production"]
    versions["operator"]["production"] = staging_operator
    versions["n8n"]["production"] = staging_n8n

    output = [
        "operator:",
        f'  staging: "{versions["operator"]["staging"]}"',
        f'  production: "{versions["operator"]["production"]}"',
        "",
        "n8n:",
        f'  staging: "{versions["n8n"]["staging"]}"',
        f'  production: "{versions["n8n"]["production"]}"',
        "",
    ]
    Path(path).write_text("\n".join(output), encoding="utf-8")
    return old_operator, old_n8n
