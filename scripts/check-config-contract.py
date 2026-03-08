#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_PATTERNS = [
    r"^environment:",
    r"^exposure:",
    r"^operator:",
    r"^\s{2}version:",
    r"^n8n:",
    r"^\s{2}version:",
    r"^\s{4}target:",
    r"^database:",
    r"^redis:",
    r"^alerts:",
    r"^\s{2}slack:",
    r"^security:",
    r"^\s{2}profile:",
]


def main() -> int:
    content = Path("platform-config/values.yaml").read_text(encoding="utf-8")
    missing = []
    for pattern in REQUIRED_PATTERNS:
        if not re.search(pattern, content, flags=re.MULTILINE):
            missing.append(pattern)

    if missing:
        print("Missing required config contract keys:")
        for item in missing:
            print(f"- {item}")
        return 1

    print("Platform config contract validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
