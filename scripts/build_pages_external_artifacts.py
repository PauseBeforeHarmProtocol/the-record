from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
CUTOFF = "2026-12-24"
SOURCE_COMMIT = "a36253e1c544075ba0a9cdb74f0c5440748bfcff"
ADDITIONAL_SOURCE_COMMIT = "846ef64803ce7adb60f486179cd7608b810771c9"
DECEMBER_9_SOURCE_COMMIT = "062578cc02f995e9fcda17ae9fc65ce46fd61ce9"
DECEMBER_10_SOURCE_COMMIT = "cb4bfd3e43ddc1493be1653ec552c6a5afc10c43"
DECEMBER_11_SOURCE_COMMIT = "0d58799e4bc252404ca083bbff527c4699a9cdeb"
DECEMBER_15_SOURCE_COMMIT = "7a51a853f17a0aeae8a84c06a7a8ee4e3d183d07"
DECEMBER_15_NOON_SOURCE_COMMIT = "17ac717172edd00a0843d52277bd0cc4b42847ff"
DECEMBER_15_AFTERNOON_SOURCE_COMMIT = "c0aee46cd30ca0316c903e996ead89b435c75301"
DECEMBER_17_NOON_SOURCE_COMMIT = "f0a303de47d68b54578e620ba43e6943e477ab4d"
DECEMBER_18_SOURCE_COMMIT = "bb651751efd05dc8879c03469582c4ff662b8a2f"
DECEMBER_20_SOURCE_COMMIT = "b997a04862075cb1f8dc8cf08ac9ff2b11e564a6"
DECEMBER_20_NOON_SOURCE_COMMIT = "3b24e6a016343e429bd5bc0074fa67beb8182682"
DECEMBER_22_SOURCE_COMMIT = "daaf3bf1404bb0a4de9ef9bbaa00fd9e6e62577b"
DECEMBER_22_NOON_SOURCE_COMMIT = "0d64285ec3770827129dcf25f8b5a481fe45167b"
DECEMBER_23_SOURCE_COMMIT = "5c02bfa3287f66b5c81aab48e99ada4a220d1d1c"
MAX_STAGED_SOURCE_BYTES = 650_000_000
EXPECTED_EXTERNAL_COUNT = 648
CURRENT_VERSION = json.loads((ROOT / "data/release.json").read_text())["version"]
RETAINED_LEGACY_PACKS = {
    "artifacts/THE_RECORD_JULY_18_UPDATE_PACK_2026-07-18.zip",
    "artifacts/THE_RECORD_NATIONAL_UPDATE_PACK_2026-07-18.zip",
    "artifacts/THE_RECORD_IN6_UPDATE_PACK_2026-07-18.zip",
}
CONFIG_PATH = ROOT / "_config.yml"
MANIFEST_PATH = ROOT / "data/pages_external_artifacts.json"
CATALOG_PATH = ROOT / "downloads/history/index.html"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def external_artifacts() -> list[Path]:
    selected: list[Path] = []
    for path in sorted(ARTIFACTS.iterdir()):
        relative = path.relative_to(ROOT).as_posix()
        if not path.is_file() or path.suffix.lower() not in {".zip", ".pdf"}:
            continue
        dates = re.findall(r"2026-\d{2}-\d{2}", path.name)
        if (dates and dates[-1] < CUTOFF and relative not in RETAINED_LEGACY_PACKS
                and f"_v{CURRENT_VERSION}." not in path.name):
            selected.append(path)
    if len(selected) != EXPECTED_EXTERNAL_COUNT:
        raise ValueError(
            f"historical Pages split changed: expected {EXPECTED_EXTERNAL_COUNT}, found {len(selected)}"
        )
    return selected


def source_tree(commit: str) -> dict[str, tuple[str, int]]:
    output = subprocess.check_output(
        ["git", "ls-tree", "-r", "-l", commit, "--", "artifacts"],
        cwd=ROOT,
        text=True,
    )
    result: dict[str, tuple[str, int]] = {}
    for line in output.splitlines():
        metadata, path = line.split("\t", 1)
        _mode, kind, object_id, size = metadata.split()
        if kind == "blob":
            result[path] = (object_id, int(size))
    return result


def records(paths: list[Path]) -> list[dict[str, object]]:
    trees = {
        SOURCE_COMMIT: source_tree(SOURCE_COMMIT),
        ADDITIONAL_SOURCE_COMMIT: source_tree(ADDITIONAL_SOURCE_COMMIT),
        DECEMBER_9_SOURCE_COMMIT: source_tree(DECEMBER_9_SOURCE_COMMIT),
        DECEMBER_10_SOURCE_COMMIT: source_tree(DECEMBER_10_SOURCE_COMMIT),
        DECEMBER_11_SOURCE_COMMIT: source_tree(DECEMBER_11_SOURCE_COMMIT),
        DECEMBER_15_SOURCE_COMMIT: source_tree(DECEMBER_15_SOURCE_COMMIT),
        DECEMBER_15_NOON_SOURCE_COMMIT: source_tree(DECEMBER_15_NOON_SOURCE_COMMIT),
        DECEMBER_15_AFTERNOON_SOURCE_COMMIT: source_tree(DECEMBER_15_AFTERNOON_SOURCE_COMMIT),
        DECEMBER_17_NOON_SOURCE_COMMIT: source_tree(DECEMBER_17_NOON_SOURCE_COMMIT),
        DECEMBER_18_SOURCE_COMMIT: source_tree(DECEMBER_18_SOURCE_COMMIT),
        DECEMBER_20_SOURCE_COMMIT: source_tree(DECEMBER_20_SOURCE_COMMIT),
        DECEMBER_20_NOON_SOURCE_COMMIT: source_tree(DECEMBER_20_NOON_SOURCE_COMMIT),
        DECEMBER_22_SOURCE_COMMIT: source_tree(DECEMBER_22_SOURCE_COMMIT),
        DECEMBER_22_NOON_SOURCE_COMMIT: source_tree(DECEMBER_22_NOON_SOURCE_COMMIT),
        DECEMBER_23_SOURCE_COMMIT: source_tree(DECEMBER_23_SOURCE_COMMIT),
    }
    result = []
    for path in paths:
        relative = path.relative_to(ROOT).as_posix()
        data = path.read_bytes()
        blob_id = subprocess.check_output(
            ["git", "hash-object", relative], cwd=ROOT, text=True
        ).strip()
        source_commit = next(
            (commit for commit, tree in trees.items() if tree.get(relative) == (blob_id, len(data))),
            None,
        )
        if source_commit is None:
            raise ValueError(f"historical artifact differs from pinned source commit: {relative}")
        result.append(
            {
                "path": relative,
                "size_bytes": len(data),
                "sha256": digest(data),
                "git_blob_sha": blob_id,
                "source_commit": source_commit,
                "url": (
                    "https://raw.githubusercontent.com/PauseBeforeHarmProtocol/the-record/"
                    f"{source_commit}/{quote(relative, safe='/')}"
                ),
            }
        )
    return result


def manifest_bytes(items: list[dict[str, object]]) -> bytes:
    inventory = "\n".join(
        f"{item['path']}\0{item['size_bytes']}\0{item['sha256']}" for item in items
    ).encode()
    payload = {
        "schema_version": "1.0.0",
        "source_commit": SOURCE_COMMIT,
        "source_commits": [SOURCE_COMMIT, ADDITIONAL_SOURCE_COMMIT, DECEMBER_9_SOURCE_COMMIT, DECEMBER_10_SOURCE_COMMIT, DECEMBER_11_SOURCE_COMMIT, DECEMBER_15_SOURCE_COMMIT, DECEMBER_15_NOON_SOURCE_COMMIT, DECEMBER_15_AFTERNOON_SOURCE_COMMIT, DECEMBER_17_NOON_SOURCE_COMMIT, DECEMBER_18_SOURCE_COMMIT, DECEMBER_20_SOURCE_COMMIT, DECEMBER_20_NOON_SOURCE_COMMIT, DECEMBER_22_SOURCE_COMMIT, DECEMBER_22_NOON_SOURCE_COMMIT, DECEMBER_23_SOURCE_COMMIT],
        "cutoff_rule": (
            "Root aggregate ZIP/PDF artifacts dated before 2026-12-24, except the active "
            "release, are served from exact accepted Git commits; three immutable July 18 candidate packs remain "
            "inside the Pages deployment. Canonical data and Git history remain unchanged."
        ),
        "excluded_from_pages_count": len(items),
        "excluded_from_pages_bytes": sum(int(item["size_bytes"]) for item in items),
        "inventory_sha256": digest(inventory),
        "artifacts": items,
    }
    return (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode()


def config_bytes(items: list[dict[str, object]]) -> bytes:
    lines = [
        "# Generated by scripts/build_pages_external_artifacts.py. Do not edit by hand.",
        "# These byte-identical files remain in Git and use SHA-pinned download URLs.",
        "exclude:",
    ]
    lines.extend(f"  - {json.dumps(item['path'])}" for item in items)
    return ("\n".join(lines) + "\n").encode()


def human_size(value: int) -> str:
    return f"{value / (1024 * 1024):,.2f} MiB"


def catalog_bytes(items: list[dict[str, object]]) -> bytes:
    rows = "\n".join(
        "<tr>"
        f"<td><a href=\"{html.escape(str(item['url']), quote=True)}\" download>"
        f"{html.escape(Path(str(item['path'])).name)}</a></td>"
        f"<td>{human_size(int(item['size_bytes']))}</td>"
        f"<td><code>{item['sha256']}</code></td>"
        "</tr>"
        for item in items
    )
    body = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="SHA-pinned historical aggregate downloads for The Record."><meta name="theme-color" content="#0b1320"><title>Historical downloads · The Record</title><link rel="icon" href="/the-record/assets/brand/the-record-mark.svg" type="image/svg+xml"><link rel="stylesheet" href="/the-record/assets/styles.css"></head><body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="header-inner"><a class="brand" href="/the-record/index.html"><img class="brand-mark" src="/the-record/assets/brand/the-record-mark.svg" width="48" height="48" alt=""><span><strong>THE RECORD</strong><span>Evidence · context · accountability</span></span></a><nav class="primary-nav" aria-label="Primary"><a href="/the-record/index.html">Home</a><a href="/the-record/the-record.html#home">The Archive</a><a href="/the-record/downloads/index.html" aria-current="page">Downloads</a></nav></div></header>
<main id="main"><div class="container"><header class="page-head"><div class="eyebrow">Preserved outside the Pages payload</div><h1>Historical aggregate downloads</h1><p>These {len(items)} older aggregate ZIP/PDF files remain byte-for-byte in Git. Each link is pinned to the accepted source commit recorded in the machine-readable inventory; the displayed SHA-256 is calculated from that exact file. Current pages, canonical data, individual entry packs, receipts, Markdown briefs and recent aggregate downloads remain directly deployed with the site.</p><div class="button-row"><a class="button button--primary" href="/the-record/downloads/index.html">Current downloads</a><a class="button button--ghost" href="/the-record/data/pages_external_artifacts.json">Machine-readable inventory</a></div></header>
<div class="integrity-note"><h2>Legacy URL behavior</h2><p>Earlier <code>/artifacts/…</code> URLs are recognized by the site’s 404 recovery page and forwarded to the corresponding SHA-pinned file below. No artifact was deleted from the repository or rewritten to reduce the deployment.</p></div>
<div class="table-wrap"><table><thead><tr><th>Artifact</th><th>Size</th><th>SHA-256</th></tr></thead><tbody>{rows}</tbody></table></div></div></main>
<script src="/the-record/assets/site.js"></script></body></html>
'''
    return body.encode()


def staged_source_bytes(excluded: set[str]) -> int:
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
    ).split(b"\0")
    paths = {item.decode() for item in tracked if item}
    paths.update(
        path.relative_to(ROOT).as_posix()
        for path in (CONFIG_PATH, MANIFEST_PATH, CATALOG_PATH)
        if path.exists()
    )
    return sum((ROOT / path).stat().st_size for path in paths if path not in excluded)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build the deterministic external-artifact inventory for GitHub Pages."
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    items = records(external_artifacts())
    outputs = {
        CONFIG_PATH: config_bytes(items),
        MANIFEST_PATH: manifest_bytes(items),
        CATALOG_PATH: catalog_bytes(items),
    }
    stale = []
    for path, data in outputs.items():
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if stale:
        raise SystemExit("Pages external-artifact outputs are stale: " + ", ".join(stale))
    staged = staged_source_bytes({str(item["path"]) for item in items})
    if staged > MAX_STAGED_SOURCE_BYTES:
        raise SystemExit(
            f"Pages staged source is {staged:,} bytes; limit is {MAX_STAGED_SOURCE_BYTES:,}"
        )
    action = "Verified" if args.check else "Built"
    print(
        f"{action} {len(items)} external artifacts; Pages staged source is {staged:,} bytes."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
