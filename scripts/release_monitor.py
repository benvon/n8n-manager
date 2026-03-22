#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Dict, List

from lib_versions import is_newer, normalize_version, read_versions

GITHUB_API = "https://api.github.com"


def gh_request(path: str, token: str = "") -> dict:
    req = urllib.request.Request(f"{GITHUB_API}{path}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "n8n-manager-release-monitor")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.loads(res.read().decode("utf-8"))


def fetch_latest_release(repo: str, token: str = "") -> Dict[str, str]:
    payload = gh_request(f"/repos/{repo}/releases/latest", token=token)
    return {
        "repo": repo,
        "tag": payload["tag_name"],
        "name": payload.get("name") or payload["tag_name"],
        "html_url": payload["html_url"],
        "published_at": payload.get("published_at", ""),
    }


def fetch_latest_advisory(repo: str) -> Dict[str, str] | None:
    url = f"https://github.com/{repo}/security/advisories.atom"
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "n8n-manager-release-monitor")
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            xml_data = res.read().decode("utf-8")
    except Exception:
        return None

    root = ET.fromstring(xml_data)
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    entry = root.find("atom:entry", ns)
    if entry is None:
        return None
    title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
    updated = (entry.findtext("atom:updated", default="", namespaces=ns) or "").strip()
    link_node = entry.find("atom:link", ns)
    href = ""
    if link_node is not None:
        href = link_node.attrib.get("href", "")
    return {
        "repo": repo,
        "title": title,
        "updated": updated,
        "url": href,
    }


def issue_exists(repo: str, title: str, token: str) -> bool:
    if not token:
        return False
    q = urllib.parse.quote_plus(f'repo:{repo} in:title "{title}" is:issue')
    result = gh_request(f"/search/issues?q={q}", token=token)
    return int(result.get("total_count", 0)) > 0


def create_issue(repo: str, title: str, body: str, token: str) -> None:
    if not token:
        return
    req = urllib.request.Request(
        f"{GITHUB_API}/repos/{repo}/issues",
        data=json.dumps({"title": title, "body": body}).encode("utf-8"),
        method="POST",
    )
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("User-Agent", "n8n-manager-release-monitor")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=20):
        return


def send_slack(webhook: str, blocks: List[dict]) -> None:
    if not webhook:
        return
    payload = {"blocks": blocks}
    req = urllib.request.Request(
        webhook,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
    )
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=20):
        return


def main() -> int:
    repo = os.getenv("GITHUB_REPOSITORY", "")
    token = os.getenv("GITHUB_TOKEN", "")
    slack_webhook = os.getenv("SLACK_WEBHOOK_URL", "")

    versions = read_versions("platform-config/versions.yaml")
    op_staging = versions["operator"]["staging"]
    n8n_staging = versions["n8n"]["staging"]

    alerts: List[dict] = []

    latest_n8n = fetch_latest_release("n8n-io/n8n", token)
    latest_op = fetch_latest_release("jakub-k-slys/n8n-operator", token)

    latest_n8n_version = normalize_version(latest_n8n["tag"])
    latest_op_version = normalize_version(latest_op["tag"])

    if is_newer(latest_n8n_version, n8n_staging):
        title = f"[release-alert] n8n {latest_n8n_version} available"
        body = (
            f"New n8n release detected.\n\n"
            f"- Current staging target: `{n8n_staging}`\n"
            f"- Latest upstream: `{latest_n8n_version}`\n"
            f"- Release: {latest_n8n['html_url']}\n"
            f"- Published: {latest_n8n['published_at']}\n"
        )
        if repo and token and not issue_exists(repo, title, token):
            create_issue(repo, title, body, token)
            alerts.append({"title": title, "body": body})

    if is_newer(latest_op_version, op_staging):
        title = f"[release-alert] n8n-operator {latest_op_version} available"
        body = (
            f"New n8n-operator release detected.\n\n"
            f"- Current staging target: `{op_staging}`\n"
            f"- Latest upstream: `{latest_op_version}`\n"
            f"- Release: {latest_op['html_url']}\n"
            f"- Published: {latest_op['published_at']}\n"
        )
        if repo and token and not issue_exists(repo, title, token):
            create_issue(repo, title, body, token)
            alerts.append({"title": title, "body": body})

    advisory_repos = ["n8n-io/n8n", "jakub-k-slys/n8n-operator"]

    for advisory_repo in advisory_repos:
        advisory = fetch_latest_advisory(advisory_repo)
        if not advisory:
            continue
        title = f"[security-advisory] {advisory_repo} {advisory['title']}"
        body = (
            f"New security advisory detected for `{advisory_repo}`.\n\n"
            f"- Title: {advisory['title']}\n"
            f"- Updated: {advisory['updated']}\n"
            f"- URL: {advisory['url']}\n"
        )
        if repo and token and not issue_exists(repo, title, token):
            create_issue(repo, title, body, token)
            alerts.append({"title": title, "body": body})

    if alerts and slack_webhook:
        blocks = [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": "n8n-manager release/security alerts"},
            }
        ]
        for alert in alerts:
            blocks.append(
                {
                    "type": "section",
                    "text": {"type": "mrkdwn", "text": f"*{alert['title']}*\n{alert['body']}"},
                }
            )
        send_slack(slack_webhook, blocks)

    print(json.dumps({"alerts_created": len(alerts)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
