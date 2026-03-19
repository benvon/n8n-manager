#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from pathlib import Path
from typing import Dict, List

from lib_versions import normalize_version, read_versions
from platform_config import get_path, load_platform_config


def fetch_latest_n8n_tag() -> str:
    req = urllib.request.Request("https://api.github.com/repos/n8n-io/n8n/releases/latest")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "n8n-manager-security-scan")
    with urllib.request.urlopen(req, timeout=20) as res:
        payload = json.loads(res.read().decode("utf-8"))
    return normalize_version(payload["tag_name"])


def trivy_scan(image: str) -> Dict[str, int]:
    cmd = [
        "trivy",
        "image",
        "--quiet",
        "--format",
        "json",
        "--severity",
        "HIGH,CRITICAL",
        image,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"trivy scan failed for {image}: {result.stderr.strip()}")

    payload = json.loads(result.stdout)
    high = 0
    critical = 0
    for res in payload.get("Results", []):
        for vuln in res.get("Vulnerabilities", []) or []:
            severity = (vuln.get("Severity") or "").upper()
            if severity == "HIGH":
                high += 1
            elif severity == "CRITICAL":
                critical += 1
    return {"high": high, "critical": critical}


def post_slack(webhook: str, message: str) -> None:
    if not webhook:
        return
    req = urllib.request.Request(
        webhook,
        data=json.dumps({"text": message}).encode("utf-8"),
        method="POST",
    )
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=20):
        return


def main() -> int:
    versions = read_versions("platform-config/versions.yaml")
    config = load_platform_config("platform-config/values.yaml")
    latest_n8n = fetch_latest_n8n_tag()
    argocd_mode = str(get_path(config, "argocd.mode", "existing"))
    argocd_version = str(get_path(config, "argocd.install.version", "v0.0.0"))

    images = {
        f"ghcr.io/jakub-k-slys/n8n-operator:{versions['operator']['staging']}",
        f"ghcr.io/jakub-k-slys/n8n-operator:{versions['operator']['production']}",
        f"ghcr.io/n8n-io/n8n:{versions['n8n']['staging']}",
        f"ghcr.io/n8n-io/n8n:{versions['n8n']['production']}",
        f"ghcr.io/n8n-io/n8n:{latest_n8n}",
    }
    if argocd_mode == "managed":
        images.add(f"quay.io/argoproj/argocd:{argocd_version}")
    images = sorted(images)

    critical_threshold = int(os.getenv("CRITICAL_THRESHOLD", "0"))
    high_threshold = int(os.getenv("HIGH_THRESHOLD", "20"))
    slack_webhook = os.getenv("SLACK_WEBHOOK_URL", "")
    report_path = Path(os.getenv("REPORT_PATH", "security-scan-report.md"))

    lines: List[str] = ["# Security Scan Report", "", "| Image | Critical | High |", "|---|---:|---:|"]
    breaches: List[str] = []

    for image in images:
        counts = trivy_scan(image)
        lines.append(f"| `{image}` | {counts['critical']} | {counts['high']} |")
        if counts["critical"] > critical_threshold or counts["high"] > high_threshold:
            breaches.append(f"{image} (critical={counts['critical']}, high={counts['high']})")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if breaches:
        msg = "Security threshold breach detected:\n" + "\n".join(f"- {item}" for item in breaches)
        post_slack(slack_webhook, msg)
        print(msg)
        return 1

    print("No security threshold breaches detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
