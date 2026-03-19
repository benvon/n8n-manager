#!/usr/bin/env python3
"""Minimal YAML reader for platform-config/values.yaml (mapping-only)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


def _parse_scalar(raw: str) -> Any:
    value = raw.strip()
    if value == "true":
        return True
    if value == "false":
        return False
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1]
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def load_platform_config(path: str = "platform-config/values.yaml") -> Dict[str, Any]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    root: Dict[str, Any] = {}
    stack: List[Tuple[int, Dict[str, Any]]] = [(-1, root)]

    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.lstrip().startswith("-"):
            raise ValueError("List syntax is not supported by this minimal parser.")

        indent = len(raw) - len(raw.lstrip(" "))
        key_value = raw.strip().split(":", 1)
        if len(key_value) != 2:
            continue

        key = key_value[0].strip()
        value = key_value[1].strip()

        while stack and indent <= stack[-1][0]:
            stack.pop()

        parent = stack[-1][1]

        if value == "":
            node: Dict[str, Any] = {}
            parent[key] = node
            stack.append((indent, node))
        else:
            parent[key] = _parse_scalar(value)

    return root


def get_path(data: Dict[str, Any], dotted_path: str, default: Any = None) -> Any:
    current: Any = data
    for part in dotted_path.split("."):
        if not isinstance(current, dict) or part not in current:
            return default
        current = current[part]
    return current


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: platform_config.py <key.path>", file=sys.stderr)
        return 2

    config = load_platform_config()
    value = get_path(config, sys.argv[1])
    if value is None:
        return 1

    if isinstance(value, (dict, list)):
        print(json.dumps(value))
    else:
        print(value)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
