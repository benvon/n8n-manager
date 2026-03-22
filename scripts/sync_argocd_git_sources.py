#!/usr/bin/env python3
"""Align Argo CD manifest repo URLs and revisions with platform-config git.source."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List

import yaml

from platform_config import get_path, load_platform_config

ROOT = Path(__file__).resolve().parent.parent


def _dump(documents: List[Dict[str, Any]], path: Path) -> None:
    text = yaml.dump_all(
        documents,
        default_flow_style=False,
        sort_keys=False,
        allow_unicode=True,
    )
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _load_multi(path: Path) -> List[Dict[str, Any]]:
    raw = path.read_text(encoding="utf-8")
    return [d for d in yaml.safe_load_all(raw) if d]


def _expected_mismatches(
    path: Path, repo_url: str, target_revision: str
) -> List[str]:
    mismatches: List[str] = []
    for doc in _load_multi(path):
        kind = doc.get("kind")
        if kind == "AppProject":
            repos = doc.get("spec", {}).get("sourceRepos") or []
            if repos != [repo_url]:
                mismatches.append(
                    f"{path.name}: AppProject.sourceRepos expected {[repo_url]!r}, got {repos!r}"
                )
        elif kind == "Application":
            src = doc.get("spec", {}).get("source", {})
            if src.get("repoURL") != repo_url or src.get("targetRevision") != target_revision:
                mismatches.append(
                    f"{path.name}: Application source expected repoURL={repo_url!r} "
                    f"targetRevision={target_revision!r}, got {src!r}"
                )
    return mismatches


def _patch_in_place(path: Path, repo_url: str, target_revision: str) -> bool:
    docs = _load_multi(path)
    changed = False
    for doc in docs:
        kind = doc.get("kind")
        if kind == "AppProject":
            spec = doc.setdefault("spec", {})
            if spec.get("sourceRepos") != [repo_url]:
                spec["sourceRepos"] = [repo_url]
                changed = True
        elif kind == "Application":
            spec = doc.setdefault("spec", {})
            src = spec.setdefault("source", {})
            if src.get("repoURL") != repo_url:
                src["repoURL"] = repo_url
                changed = True
            if src.get("targetRevision") != target_revision:
                src["targetRevision"] = target_revision
                changed = True
    if changed:
        _dump(docs, path)
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 1 if any Argo manifest disagrees with git.source (no writes).",
    )
    args = parser.parse_args()

    config = load_platform_config(str(ROOT / "platform-config/values.yaml"))
    repo_url = get_path(config, "git.source.repoURL")
    target_revision = get_path(config, "git.source.targetRevision")
    if not repo_url or not target_revision:
        print(
            "git.source.repoURL and git.source.targetRevision must be set in platform-config/values.yaml.",
            file=sys.stderr,
        )
        return 2

    targets = [
        ROOT / "argocd/root-application.yaml",
        ROOT / "argocd/projects/n8n-manager-project.yaml",
        ROOT / "argocd/apps/production.yaml",
        ROOT / "argocd/apps/staging.yaml",
    ]

    for path in targets:
        if not path.is_file():
            print(f"Missing {path.relative_to(ROOT)}", file=sys.stderr)
            return 1

    if args.check:
        all_ok = True
        for path in targets:
            for msg in _expected_mismatches(path, str(repo_url), str(target_revision)):
                print(msg, file=sys.stderr)
                all_ok = False
        if not all_ok:
            return 1
        print("Argo CD manifests match git.source.")
        return 0

    any_changed = False
    for path in targets:
        if _patch_in_place(path, str(repo_url), str(target_revision)):
            any_changed = True

    if any_changed:
        print("Updated Argo CD manifests from git.source (review and commit).")
    else:
        print("Argo CD manifests already match git.source.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
