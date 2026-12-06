"""Shared chronology, evidence-version and immutable snapshot contracts."""
from __future__ import annotations

import copy
import hashlib
import json
import subprocess
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
LOCAL_ZONE = ZoneInfo("America/Indiana/Indianapolis")
STATE_PATH = ROOT / "data/editorial_state.json"
HISTORY_ENCODING = "entry-with-history-prefix-v1"
SNAPSHOT_FILES = (
    "data/current_entries.json", "data/source_ledger.json", "data/source_ledger.csv",
    "data/legacy_entries.json", "data/legacy_revisions.json",
    "data/legacy_restoration_manifest.json", "data/federated_records.json",
    "schemas/federated_record.schema.json", "data/editorial_state.json",
    "schemas/editorial_state.schema.json",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp requires an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def legacy_checked_at(value: str) -> str:
    """Migrate a displayed minute without pretending seconds were measured."""
    local = datetime.strptime(value.rsplit(" ", 1)[0], "%Y-%m-%d %I:%M %p").replace(tzinfo=LOCAL_ZONE)
    return local.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def load_state(root: Path = ROOT) -> dict:
    return json.loads((root / "data/editorial_state.json").read_text())


def entry_content_hash(entry: dict, ledger: dict) -> str:
    # Check-time and package-location changes do not imply new factual content.
    content = {k: v for k, v in entry.items() if k not in {"checked_at", "pack_path", "pack_filename"}}
    return digest(canonical_bytes({"entry": content, "sources": {s: ledger[s] for s in entry["sources"]}}))


def reconstruct_history_entry(history: list[dict], index: int) -> dict:
    """Recover a complete prior entry without recursively duplicating its history.

    The prior version's history is exactly the unchanged prefix before this row.
    No prior entry field or historical row is discarded by this encoding.
    """
    if not isinstance(history, list) or type(index) is not int or not 0 <= index < len(history):
        raise ValueError("invalid history snapshot index")
    row = history[index]
    if not isinstance(row, dict) or row.get("encoding") != HISTORY_ENCODING:
        raise ValueError("unknown history snapshot encoding")
    if type(row.get("version_history_prefix_length")) is not int or row["version_history_prefix_length"] != index:
        raise ValueError("history snapshot must reference its complete preceding prefix")
    present = row.get("version_history_was_present")
    if type(present) is not bool or (not present and index != 0):
        raise ValueError("invalid prior version_history presence")
    value = row.get("entry")
    if not isinstance(value, dict) or "version_history" in value:
        raise ValueError("encoded history entry must omit only the shared version_history field")
    result = copy.deepcopy(value)
    if present:
        result["version_history"] = copy.deepcopy(history[:index])
    signature = row.get("entry_sha256")
    if not isinstance(signature, str) or len(signature) != 64 or digest(canonical_bytes(result)) != signature:
        raise ValueError("complete prior entry snapshot checksum mismatch")
    return result


def append_entry_history(before: dict, timestamp: str, release_version: str) -> list[dict]:
    """Return untouched prior history plus a lossless, hash-bound full snapshot.

    Assign the returned list to the refreshed entry's version_history. The
    caller's complete before object and all of its existing rows stay unchanged.
    """
    if not isinstance(before, dict):
        raise ValueError("prior entry must be an object")
    parse_utc(timestamp)
    if not isinstance(release_version, str) or not release_version:
        raise ValueError("prior release version is required")
    history = copy.deepcopy(before.get("version_history", []))
    if not isinstance(history, list):
        raise ValueError("version_history must be an array")
    history.append({
        "timestamp": timestamp,
        "release_version": release_version,
        "encoding": HISTORY_ENCODING,
        "version_history_prefix_length": len(history),
        "version_history_was_present": "version_history" in before,
        "entry_sha256": digest(canonical_bytes(before)),
        "entry": copy.deepcopy({k: v for k, v in before.items() if k != "version_history"}),
    })
    if reconstruct_history_entry(history, len(history) - 1) != before:
        raise ValueError("prior entry snapshot did not round-trip exactly")
    return history


def validate_entry_history(entry: dict, previous: dict | None = None) -> None:
    """Fail closed on encoded snapshot drift and rewriting an existing prefix."""
    history = entry.get("version_history", [])
    if not isinstance(history, list):
        raise ValueError("version_history must be an array")
    if previous is not None:
        prior = previous.get("version_history", [])
        if not isinstance(prior, list) or history[:len(prior)] != prior:
            raise ValueError("version_history is append-only; prior prefix changed")
        if "version_history" in previous and "version_history" not in entry:
            raise ValueError("existing version_history field was removed")
    for index, row in enumerate(history):
        if not isinstance(row, dict):
            raise ValueError("history snapshot row must be an object")
        if "encoding" not in row:
            # Older inline/correction rows retain their original representation.
            continue
        restored = reconstruct_history_entry(history, index)
        if restored.get("id") != entry.get("id"):
            raise ValueError("history snapshot targets a different canonical entry")
        parse_utc(row.get("timestamp", ""))
        if not isinstance(row.get("release_version"), str) or not row["release_version"]:
            raise ValueError("history snapshot lacks its prior release version")


def post_content_hash(post: dict) -> str:
    # Engagement-only changes must not invalidate inspection of the actual post.
    return digest(canonical_bytes({k: post.get(k) for k in ("id", "created_at", "content", "media", "url")}))


def developments(entry: dict, state: dict) -> list[dict]:
    return sorted((d for d in state["developments"] if d["entry_id"] == entry["id"]),
                  key=lambda d: (d["as_of_utc"], d["change_id"]), reverse=True)


def activity_date(entry: dict, state: dict) -> str:
    dates = [entry["date"]]
    dates.extend(parse_utc(d["as_of_utc"]).astimezone(LOCAL_ZONE).date().isoformat()
                 for d in developments(entry, state))
    return max(dates)


def activity_key(entry: dict, state: dict) -> tuple:
    return activity_date(entry, state), entry["date"], entry["id"]


def rolling_window(release: dict) -> tuple[str, str]:
    end = parse_utc(release["research_window"]["through_utc"]).astimezone(LOCAL_ZONE).date()
    return (end - timedelta(days=6)).isoformat(), end.isoformat()


def render_coverage_notice(release: dict) -> str:
    """Bind the visible current-run boundary to canonical release metadata.

    The prose disclosure intentionally carries no timestamp of its own.  This
    keeps a selected catch-up caveat durable while preventing a copied literal
    from making the public homepage describe an older run as the active one.
    """
    disclosure = str(release.get("editorial_coverage_notice") or "").strip()
    if not disclosure:
        return ""
    boundary = release["research_window"]["from_utc"]
    parse_utc(boundary)
    return f"{disclosure} This bounded run began at the exact {boundary} acceptance boundary."


def weekly_entries(entries: list[dict], release: dict, state: dict) -> list[dict]:
    start, end = rolling_window(release)
    return sorted((e for e in entries if start <= activity_date(e, state) <= end),
                  key=lambda e: activity_key(e, state), reverse=True)


def matching_review(entry: dict, ledger: dict, state: dict) -> dict | None:
    signature = entry_content_hash(entry, ledger)
    return next((r for r in reversed(state["reviews"]) if r["entry_id"] == entry["id"]
                 and r["content_sha256"] == signature), None)


def artifact_names(release: dict) -> dict[str, str]:
    stem = f'{release["release_iso"]}_v{release["version"]}'
    names = {
        "national_pack": f"THE_RECORD_NATIONAL_UPDATE_PACK_{stem}.zip",
        "complete_pack": f"THE_RECORD_CURRENT_UPDATE_PACK_{stem}.zip",
        "national_brief": f"THE_RECORD_NATIONAL_UPDATE_BRIEF_{stem}.md",
        "in6_brief": f"THE_RECORD_IN6_CURRENT_BRIEF_{stem}.md",
        "receipt": f"THE_RECORD_RUN_RECEIPT_{stem}.md",
    }
    if release.get("artifact_mode") == "feed-only":
        for key in ("national_pack", "complete_pack", "national_brief", "in6_brief"):
            names[key] = Path(release["editorial_snapshot"][key]["path"]).name
    return names


def validate_snapshot(release: dict, root: Path = ROOT) -> None:
    if release.get("artifact_mode", "full") not in {"full", "feed-only"}:
        raise ValueError("unknown artifact_mode")
    if release.get("artifact_mode") != "feed-only":
        return
    if any(release.get(k) for k in ("new_entry_ids", "added_entry_ids", "refreshed_entry_ids", "corrections", "maintenance_revision", "engineering_revision")):
        raise ValueError("feed-only cannot contain editorial or engineering changes")
    snapshot = release["editorial_snapshot"]
    for key in ("national_pack", "complete_pack", "national_brief", "in6_brief"):
        record = snapshot[key]
        relative = Path(record["path"])
        if relative.parent != Path("artifacts") or not relative.name:
            raise ValueError("snapshot paths must be directly inside artifacts/")
        if digest((root / relative).read_bytes()) != record["sha256"]:
            raise ValueError(f"snapshot checksum mismatch: {key}")
        if f'_v{snapshot["version"]}.' not in relative.name:
            raise ValueError("snapshot artifact version mismatch")
    with zipfile.ZipFile(root / snapshot["complete_pack"]["path"]) as archive:
        if archive.testzip() is not None:
            raise ValueError("snapshot ZIP integrity failed")
        prior_release = json.loads(archive.read("data/release.json"))
        if prior_release["version"] != snapshot["version"]:
            raise ValueError("snapshot embedded version mismatch")
        for path in SNAPSHOT_FILES:
            if archive.read(path) != (root / path).read_bytes():
                raise ValueError(f"feed-only changes canonical snapshot input: {path}")
        entries = json.loads((root / "data/current_entries.json").read_text())
        for entry in entries:
            name = entry["pack_filename"]
            if archive.read(f"entries/{name}") != (root / entry["pack_path"]).read_bytes():
                raise ValueError(f"feed-only entry ZIP differs from snapshot: {name}")


def validate_frozen_artifacts(base_ref: str, root: Path = ROOT) -> None:
    original = set(subprocess.check_output(["git", "ls-tree", "-r", "--name-only", base_ref, "--", "artifacts"], cwd=root, text=True).splitlines())
    changed = subprocess.check_output(["git", "diff", "--name-only", base_ref, "--", "artifacts"], cwd=root, text=True).splitlines()
    for name in changed:
        path = Path(name)
        if name in original and path.parent == Path("artifacts") and path.name != "SHA256SUMS.txt":
            raise ValueError(f"immutable historical artifact changed from base: {name}")
