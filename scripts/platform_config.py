#!/usr/bin/env python3
"""Load platform-config/values.yaml (full YAML; nested mappings and scalars)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

import yaml


def load_platform_config(path: str = "platform-config/values.yaml") -> Dict[str, Any]:
    raw = Path(path).read_text(encoding="utf-8")
    data = yaml.safe_load(raw)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} must parse to a YAML mapping at the root.")
    return data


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
