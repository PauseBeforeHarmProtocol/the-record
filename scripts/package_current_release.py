from __future__ import annotations

import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path
from datetime import date

from editorial_state import artifact_names, entry_content_hash, load_state, matching_review, validate_snapshot


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
ENTRY_DIR = ARTIFACTS / "entries"
RELEASE = json.loads((ROOT / "data/release.json").read_text(encoding="utf-8"))
ARCHIVE_METRICS = json.loads((ROOT / "data/archive_metrics.json").read_text(encoding="utf-8"))
TRUTH_META = json.loads((ROOT / "data/truth_social_feed_meta.json").read_text(encoding="utf-8"))
RELEASE_ISO = RELEASE["release_iso"]
RELEASE_HUMAN = RELEASE["release_human"]
CHECKED_AT = RELEASE["checked_at"]
VERSION = RELEASE["version"]
NEW_ENTRY_IDS = set(RELEASE["new_entry_ids"])
year, month, day = (int(part) for part in RELEASE_ISO.split("-"))
FIXED_ZIP_TIME = (year, month, day, 12, 0, 0)
RELEASE_ARTIFACT_STEM = f"{RELEASE_ISO}_v{VERSION}"
NATIONAL_BRIEF_NAME = f"THE_RECORD_NATIONAL_UPDATE_BRIEF_{RELEASE_ARTIFACT_STEM}.md"
IN6_CURRENT_BRIEF_NAME = f"THE_RECORD_IN6_CURRENT_BRIEF_{RELEASE_ARTIFACT_STEM}.md"
RUN_RECEIPT_NAME = f"THE_RECORD_RUN_RECEIPT_{RELEASE_ARTIFACT_STEM}.md"
NATIONAL_PACK_NAME = f"THE_RECORD_NATIONAL_UPDATE_PACK_{RELEASE_ARTIFACT_STEM}.zip"
COMPLETE_PACK_NAME = f"THE_RECORD_CURRENT_UPDATE_PACK_{RELEASE_ARTIFACT_STEM}.zip"
RESOLVED_NAMES = artifact_names(RELEASE)
NATIONAL_PACK_NAME = RESOLVED_NAMES["national_pack"]
COMPLETE_PACK_NAME = RESOLVED_NAMES["complete_pack"]
NATIONAL_BRIEF_NAME = RESOLVED_NAMES["national_brief"]
IN6_CURRENT_BRIEF_NAME = RESOLVED_NAMES["in6_brief"]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def entry_pack_zip_time(entry: dict, release: dict) -> tuple[int, int, int, int, int, int]:
    """Use stable technical ZIP metadata without changing in-pack evidence dates."""
    basis = release.get("entry_pack_timestamp_baseline")
    if basis:
        checked = date.fromisoformat(entry["checked_at"].split(" ", 1)[0])
        chosen = max(date.fromisoformat(basis), checked)
    else:
        chosen = date.fromisoformat(release["release_iso"])
    return chosen.year, chosen.month, chosen.day, 12, 0, 0


def stable_zip(files: dict[str, bytes], *, compress: bool = True,
               compression: int | None = None,
               zip_time: tuple[int, int, int, int, int, int] = FIXED_ZIP_TIME) -> bytes:
    buffer = io.BytesIO()
    if compression is None:
        compression = zipfile.ZIP_DEFLATED if compress else zipfile.ZIP_STORED
    compresslevel = 9 if compression != zipfile.ZIP_STORED else None
    with zipfile.ZipFile(buffer, "w", compression=compression, compresslevel=compresslevel) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, zip_time)
            info.compress_type = compression
            info.external_attr = 0o100644 << 16
            info.create_system = 3
            archive.writestr(info, files[name])
    return buffer.getvalue()


def as_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def source_lines(entry: dict, ledger: dict) -> list[str]:
    return [
        f'- [{ledger[source_id]["name"]}]({ledger[source_id]["url"]}) — {ledger[source_id]["type"]}'
        for source_id in entry["sources"]
    ]


def entry_markdown(entry: dict, ledger: dict) -> bytes:
    facts = "\n".join(f'- {fact}' for fact in entry["facts"])
    sources = "\n".join(source_lines(entry, ledger))
    corrections = ""
    if entry.get("corrections"):
        correction_lines = "\n".join(
            f'- **{item["timestamp"]}** — {item["note"]}' for item in entry["corrections"]
        )
        corrections = f"\n## CORRECTIONS\n\n{correction_lines}\n"
    analysis_text = entry["goalpost"]
    if entry.get("maybe_therefore"):
        analysis_text += f'\n\n## MAYBE / THEREFORE\n\n{entry["maybe_therefore"]}'
    text = f'''# {entry["title"]}

**Entry ID:** {entry["id"]}
**Date:** {entry["display_date"]}
**Checked:** {entry["checked_at"]}
**Evidence state:** {entry["evidence"]}
**Review state:** {entry["review_status"]}

{entry["dek"]}

## THE FACTS

{facts}

## SIGNIFICANCE

{entry["significance"]}

## GOALPOST / RESPONSE

{analysis_text}
{corrections}

## SOURCES

{sources}

## SCOPE NOTE

This entry is a dated, source-bound update. It does not by itself revalidate every legacy entry in The Record.
'''
    return text.encode()


def entry_pack(entry: dict, ledger: dict) -> bytes:
    source_subset = {source_id: ledger[source_id] for source_id in entry["sources"]}
    review = matching_review(entry, ledger, load_state())
    files = {
        "ENTRY.md": entry_markdown(entry, ledger),
        "VERIFY.txt": b"Verify this pack by comparing its SHA-256 digest with the adjacent .sha256 file.\n",
        "entry.json": as_json(entry),
        "sources.json": as_json(source_subset),
        "review_provenance.json": as_json({
            "content_sha256": entry_content_hash(entry, ledger), "review": review,
            "scope_note": "A null review means no claim-level receipt has been recorded; prior canonical review status is retained without asserting a new source inspection."
        }),
    }
    if any(row.get("encoding") == "entry-with-history-prefix-v1" for row in entry.get("version_history", [])):
        files["HISTORY_FORMAT.md"] = (ROOT / "data/CURRENT_HISTORY_FORMAT.md").read_bytes()
    return stable_zip(files, zip_time=entry_pack_zip_time(entry, RELEASE))


def scoped_brief(
    entries: list[dict], ledger: dict, *, scope: str, title: str
) -> bytes:
    sections = [
        f"# The Record — {title}",
        "",
        f"**Release:** {VERSION} · {RELEASE_HUMAN}",
        f"**Release editorial cutoff:** {CHECKED_AT}",
        "",
        "Each item preserves its own evidence-check time and The Record's labeled distinction between facts, significance, the strongest observed response or goalpost, and any separately reviewed Maybe / Therefore layer.",
    ]
    selected = sorted(
        (entry for entry in entries if entry["scope"] == scope),
        key=lambda entry: (entry["date"], entry["id"]),
        reverse=True,
    )
    for entry in selected:
        sections.extend([
            "",
            f'## {entry["display_date"]} — {entry["title"]}',
            "",
            entry["dek"],
            "",
            f'**Entry evidence checked:** {entry["checked_at"]}',
            "",
            f'**Review state:** {entry["review_status"]}',
            "",
            "**THE FACTS**",
            "",
            *(f'- {fact}' for fact in entry["facts"]),
            "",
            "**SIGNIFICANCE**",
            "",
            entry["significance"],
            "",
            "**GOALPOST / RESPONSE**",
            "",
            entry["goalpost"],
            *(
                ["", "**MAYBE / THEREFORE**", "", entry["maybe_therefore"]]
                if entry.get("maybe_therefore")
                else []
            ),
            "",
            "**Sources**",
            "",
            *source_lines(entry, ledger),
        ])
    return ("\n".join(sections) + "\n").encode()


def national_brief(entries: list[dict], ledger: dict) -> bytes:
    return scoped_brief(
        entries, ledger, scope="national", title="National Update Brief"
    )


def in6_current_brief(entries: list[dict], ledger: dict) -> bytes:
    return scoped_brief(
        entries, ledger, scope="in6", title="IN-6 Current Brief"
    )


def run_receipt(entries: list[dict], ledger: dict) -> bytes:
    by_id = {entry["id"]: entry for entry in entries}
    changed = [by_id[entry_id] for entry_id in RELEASE["new_entry_ids"]]
    added = [by_id[entry_id] for entry_id in RELEASE.get("added_entry_ids", [])]
    refreshed = [by_id[entry_id] for entry_id in RELEASE.get("refreshed_entry_ids", [])]
    rejected = RELEASE.get("rejected_candidates", [])
    release_corrections = RELEASE.get("corrections", [])
    maintenance = RELEASE.get("maintenance_revision")
    consolidation = RELEASE.get("publication_consolidation")
    remediated_ids = (
        maintenance.get("remediated_entry_ids", [])
        if isinstance(maintenance, dict)
        else []
    )
    review_status_ids = (
        maintenance.get("review_status_materialized_entry_ids", [])
        if isinstance(maintenance, dict)
        else []
    )
    base_editorial_version = (
        maintenance.get("base_editorial_version")
        if isinstance(maintenance, dict)
        else None
    )
    lines = [
        "# The Record — Maintenance Run Receipt",
        "",
        f"- Release: {VERSION}",
        f"- Checked: {CHECKED_AT}",
        f"- Editorial window: {RELEASE.get('window_started_at', RELEASE['cutoff_start'])} through {RELEASE.get('window_ended_at', CHECKED_AT)}",
        f"- Current layer: {len(entries)} records backed by {len(ledger)} source-ledger records",
        f"- Full archive runtime: {ARCHIVE_METRICS['totals']['full_archive_runtime_entries']:,} records; {ARCHIVE_METRICS['totals']['full_archive_runtime_source_references']:,} source references; {ARCHIVE_METRICS['totals']['full_archive_runtime_unique_urls']:,} distinct stored URLs",
        f"- Legacy custody: {ARCHIVE_METRICS['totals']['canonical_legacy_rows']:,} stored rows; {ARCHIVE_METRICS['totals']['active_legacy_entries']:,} active; {ARCHIVE_METRICS['totals']['superseded_legacy_tombstones']:,} duplicate tombstones excluded from totals",
        f"- Truth Social source: {TRUTH_META['source_post_count']:,} posts; {TRUTH_META['fallback_post_count']:,} retained in the validated local fallback",
        f"- Newest validated fallback post: {TRUTH_META['latest_post_at_eastern']}",
        *(
            [f"- Newest observed official Truth Social post: {RELEASE['truth_social_inspection']['latest_observed_official_post_at_eastern']}"]
            if RELEASE.get("truth_social_inspection", {}).get("latest_observed_official_post_at_eastern")
            else []
        ),
        f"- Truth Social fallback checked: {TRUTH_META['checked_at_eastern']}",
    ]
    run_changes = RELEASE.get("run_changes")
    if run_changes:
        window = RELEASE["research_window"]
        editorial_notes = RELEASE.get("editorial_notes", [])
        if isinstance(editorial_notes, str):
            editorial_notes = [editorial_notes]
        lines.extend([
            "", "## This research run versus retained PR candidates", "",
            f"- Exact source window: {window['from_utc']} through {window['through_utc']} ({window['timezone']})",
            f"- Added in this run: {', '.join(run_changes['added_entry_ids']) or 'none'}",
            f"- Materially refreshed in this run: {', '.join(run_changes['refreshed_entry_ids']) or 'none'}",
            f"- Retained unchanged from earlier PR stages: {', '.join(run_changes['retained_entry_ids']) or 'none'}",
            "- Added/refreshed totals below enumerate the complete PR diff against public main, not additional government actions or fresh reviews in this run.",
            "", "\n\n".join(editorial_notes), "",
        ])
    if consolidation:
        lines.extend([
            "",
            "## Authorized publication consolidation — not a new research run",
            "",
            f"- Previously public release: {consolidation['base_public_release']}",
            f"- Latest staged release carried forward: {consolidation['latest_staged_release']}",
            f"- Preserved intermediate stage releases: {consolidation['stage_count']}",
            f"- Added since public main: {len(added)} national records",
            f"- Materially refreshed since public main: {len(refreshed)} national records",
            f"- Publication acceptance authority: {consolidation['authorization']['authority']}",
            f"- Authorization: {consolidation['authorization']['scope']}",
            "", consolidation["scope"],
            "", consolidation["inspection_scope"],
            "", "Original fact and reasoning review receipts, evidence-as-of times, intermediate research windows, historical artifacts and unresolved leads are preserved. The consolidated development entries identify republication, not additional government actions or new source inspections.",
            "",
            "## Consolidated records added or refreshed since public main",
            "",
            *(f'- `{entry["id"]}` — {entry["title"]}' for entry in changed),
            "",
            "## Withheld candidates from the latest staged inspection",
            "", consolidation["withheld_scope"], "",
        ])
    elif maintenance:
        restored_legacy_count = int(maintenance.get("restored_legacy_entry_count", 0))
        excluded_duplicate_count = int(
            maintenance.get("excluded_same_event_duplicate_count", 0)
        )
        corrected_legacy_ids = maintenance.get("corrected_legacy_entry_ids", [])
        restored_historical_versions = maintenance.get("restored_historical_versions", [])
        lines.extend([
            f"- Base editorial release: {base_editorial_version or 'not recorded'}",
            f"- Base editorial records carried forward: {len(changed)} ({len(added)} added; {len(refreshed)} materially refreshed)",
            f"- Current-layer Maybe / Therefore records remediated: {len(remediated_ids)}",
            f"- Current-layer review statuses materialized: {len(review_status_ids)}",
            f"- Previously published legacy records restored: {restored_legacy_count}",
            f"- Same-event legacy candidates excluded: {excluded_duplicate_count}",
            f"- Recovered or surviving legacy records corrected: {len(corrected_legacy_ids)}",
            f"- Historical aggregate versions recovered: {', '.join(restored_historical_versions) or 'none'}",
            "",
            "## Base editorial findings carried forward (no factual or Maybe / Therefore edits in this maintenance)",
            "",
            *(f'- `{entry["id"]}` — {entry["title"]}' for entry in changed),
            "",
            "## Base editorial withheld candidates carried forward",
            "",
        ])
    else:
        lines.extend([
            f"- Added: {len(added)} national record{'s' if len(added) != 1 else ''}",
            f"- Materially refreshed: {len(refreshed)} national record{'s' if len(refreshed) != 1 else ''}",
            "",
            "## Added or materially refreshed records",
            "",
            *(f'- `{entry["id"]}` — {entry["title"]}' for entry in changed),
            "",
            "## Withheld candidates",
            "",
        ])
    if rejected:
        lines.extend(f'- {item["title"]}: {item["reason"]}' for item in rejected)
    else:
        lines.append(
            "- None recorded in the base editorial release."
            if maintenance
            else "- None recorded in this run."
        )
    feed_inspection = RELEASE.get("truth_social_inspection")
    if feed_inspection:
        lines.extend([
            "", "## Truth Social inspection", "",
            f"- New retained posts: {feed_inspection.get('new_posts', 'not recorded')}",
            f"- Current retained inspection states: {json.dumps(feed_inspection.get('counts', {}), sort_keys=True)}",
            "", feed_inspection.get("note", "Inspection scope not recorded."),
        ])
    tv = RELEASE.get("trump_tv_monitoring")
    if tv:
        lines.extend([
            "", "## Trump TV monitoring", "",
            f"- Checked: {tv['checked_at_eastern']}",
            f"- Inspection state: {tv['inspection_status']}",
            f"- Current official stream link: {tv['stream_url']}",
            f"- Last successful complete broadcast review: {tv.get('last_successful_broadcast_review_through') or 'none; coverage boundary unknown'}",
            "", tv["summary"], "", "Sources and material actually inspected:", "",
            *(f"- {url}" for url in tv["sources"]),
            *(f"- {item['inspection']} ({item['url']})" for item in tv.get("items", [])),
            "", "Access gaps and recheck requirements:", "",
            *(f"- {gap}" for gap in tv["gaps"]),
        ])
    if release_corrections:
        lines.extend([
            "",
            "## Corrections",
            "",
            *(
                f'- **{item.get("checked_at", "date not recorded")}** — '
                f'{item.get("summary", "Correction summary not recorded.")}'
                for item in release_corrections
            ),
        ])
    if maintenance:
        lines.extend([
            "",
            "## Maintenance revision",
            "",
            f'- Recorded: {maintenance.get("recorded_at", "not recorded")}',
            f'- Scope: {maintenance.get("scope", "not recorded")}',
            f'- Artifact identity: {maintenance.get("artifact_identity_rule", "not recorded")}',
            f'- Prior aggregate artifacts preserved byte-for-byte: {len(maintenance.get("preserved_aggregate_artifacts", []))}',
            f'- Publication acceptance authority: {maintenance.get("publication_acceptance_authority", "not recorded")}',
        ])
        if remediated_ids:
            lines.extend([
                "",
                "### Remediated current records",
                "",
                *(f'- `{entry_id}` — {by_id[entry_id]["title"]}' for entry_id in remediated_ids),
            ])
        if review_status_ids:
            lines.extend([
                "",
                "Explicit current-standard review status was materialized for "
                f"{len(review_status_ids)} current records.",
            ])
    lines.extend([
        "",
        "## Verification",
        "",
        "Current front-door pages, canonical datasets, archive bridge, individual evidence packs, versioned aggregate packs, source ledgers, and checksums are generated deterministically. Earlier date-only base aggregates remain byte-frozen and separately addressable; every new same-day aggregate is version-keyed. Candidate publication requires the repository validator, GitHub Actions and acceptance from the publication authority. An already-recorded explicit release instruction satisfies that acceptance for its stated scope; validation alone does not.",
    ])
    if RELEASE.get("engineering_revision"):
        lines.extend(["", "## Software maintenance", "", RELEASE["engineering_revision"]["scope"],
                      "", "No new news research, factual-content change or retrospective source review is asserted. The prior editorial cutoff is preserved."])
    state = load_state()
    mapped = sum(matching_review(e, ledger, state) is not None for e in entries)
    feed_reviews = json.loads((ROOT / "data/truth_social_reviews.json").read_text())
    lines.extend(["", "## Review traceability", "",
                  f"- Current entries with content-bound claim-level receipts: {mapped} / {len(entries)}",
                  "- Prior review-state labels are distinct from claim-level review receipt coverage.",
                  f"- Stored post inspection-state records: {len(feed_reviews)}. Acquisition is not inspection.",
                  "- Per-post text/media states: data/truth_social_reviews.json; deferred follow-ups: data/research_queue.json.",
                  "- Actual acceptance results are recorded by scripts/accept_release.py and retained as a CI artifact; this generated receipt is not a test attestation."])
    if RELEASE.get("artifact_mode") == "feed-only":
        lines.extend(["", "## Reused editorial snapshot", "",
                      f"Editorial snapshot v{RELEASE['editorial_snapshot']['version']} is byte-preserved. Its embedded release metadata and metrics remain historical; only this feed receipt is current.",
                      f"- Current feed data SHA-256: {digest((ROOT / 'data/truth_social_seed.json').read_bytes())}",
                      f"- Current feed metadata SHA-256: {digest((ROOT / 'data/truth_social_feed_meta.json').read_bytes())}"])
    return ("\n".join(lines) + "\n").encode()


def adjacent_checksum(name: str, data: bytes) -> bytes:
    return f"{digest(data)}  {name}\n".encode()


def build_outputs() -> dict[Path, bytes]:
    entries = json.loads((ROOT / "data/current_entries.json").read_text(encoding="utf-8"))
    ledger = json.loads((ROOT / "data/source_ledger.json").read_text(encoding="utf-8"))
    validate_snapshot(RELEASE)
    if RELEASE.get("artifact_mode") == "feed-only":
        receipt = ARTIFACTS / RUN_RECEIPT_NAME
        outputs = {receipt: run_receipt(entries, ledger)}
        candidates = {*ARTIFACTS.glob("*.md"), *ARTIFACTS.glob("*.zip"), *ENTRY_DIR.glob("*.zip"), receipt}
        rows = [f"{digest(outputs[path] if path in outputs else path.read_bytes())}  {path.relative_to(ARTIFACTS).as_posix()}"
                for path in sorted(candidates)]
        outputs[ARTIFACTS / "SHA256SUMS.txt"] = ("\n".join(rows) + "\n").encode()
        return outputs
    by_id = {entry["id"]: entry for entry in entries}
    missing_new_ids = NEW_ENTRY_IDS - set(by_id)
    if missing_new_ids:
        raise ValueError(f"release.json names unknown entries: {sorted(missing_new_ids)}")
    maintenance = RELEASE.get("maintenance_revision")
    remediated_ids = (
        maintenance.get("remediated_entry_ids", [])
        if isinstance(maintenance, dict)
        else []
    )
    missing_remediated_ids = set(remediated_ids) - set(by_id)
    if missing_remediated_ids:
        raise ValueError(
            "release.json names unknown remediated entries: "
            f"{sorted(missing_remediated_ids)}"
        )

    outputs: dict[Path, bytes] = {}
    for entry in entries:
        entry_path = ENTRY_DIR / entry["pack_filename"]
        # Entry packs are canonical derivatives, not immutable snapshots. Rebuild
        # every one on every run so a source-ledger correction or a refreshed
        # existing entry cannot leave an internally stale ZIP behind.
        entry_bytes = entry_pack(entry, ledger)
        outputs[entry_path] = entry_bytes
        outputs[entry_path.with_suffix(entry_path.suffix + ".sha256")] = adjacent_checksum(
            entry_path.name, entry_bytes
        )

    def artifact_bytes(path: Path) -> bytes:
        if path in outputs:
            return outputs[path]
        return path.read_bytes()

    brief_bytes = national_brief(entries, ledger)
    brief_path = ARTIFACTS / NATIONAL_BRIEF_NAME
    outputs[brief_path] = brief_bytes

    in6_brief_bytes = in6_current_brief(entries, ledger)
    in6_brief_path = ARTIFACTS / IN6_CURRENT_BRIEF_NAME
    outputs[in6_brief_path] = in6_brief_bytes

    receipt_bytes = run_receipt(entries, ledger)
    receipt_path = ARTIFACTS / RUN_RECEIPT_NAME
    outputs[receipt_path] = receipt_bytes

    national_entries = [entry for entry in entries if entry["scope"] == "national"]
    in6_entries = [entry for entry in entries if entry["scope"] == "in6"]
    base_editorial_version = (
        maintenance.get("base_editorial_version")
        if isinstance(maintenance, dict)
        else None
    )
    national_release_note = (
        f"The factual and Maybe / Therefore content of the {len(NEW_ENTRY_IDS)} base "
        f"editorial records is carried forward from release {base_editorial_version}; "
        "review-status metadata is materialized separately, and this maintenance remediates "
        f"Maybe / Therefore reasoning in {len(remediated_ids)} current records and "
        "does not imply a new post-cutoff finding.\n"
        if maintenance
        else f"{len(NEW_ENTRY_IDS)} records were added or materially refreshed in this run.\n"
    )
    national_files = {
        "README.md": (
            "# NATIONAL update pack\n\n"
            f"Release: {VERSION} · {RELEASE_HUMAN}\nEditorial cutoff: {CHECKED_AT}\n"
            f"Contains {len(national_entries)} national records. {national_release_note}"
            "Entry-pack digests are consolidated in entries/SHA256SUMS.txt.\n"
        ).encode(),
        NATIONAL_BRIEF_NAME: brief_bytes,
        RUN_RECEIPT_NAME: receipt_bytes,
        "data/release.json": (ROOT / "data/release.json").read_bytes(),
        "data/archive_metrics.json": (ROOT / "data/archive_metrics.json").read_bytes(),
        "source_ledger.csv": (ROOT / "data/source_ledger.csv").read_bytes(),
        "source_ledger.json": (ROOT / "data/source_ledger.json").read_bytes(),
    }
    national_entry_checksums = []
    for entry in national_entries:
        pack_path = ENTRY_DIR / entry["pack_filename"]
        pack_bytes = artifact_bytes(pack_path)
        national_files[f'entries/{entry["pack_filename"]}'] = pack_bytes
        national_entry_checksums.append(f'{digest(pack_bytes)}  {entry["pack_filename"]}')
    national_files["entries/SHA256SUMS.txt"] = (
        "\n".join(national_entry_checksums) + "\n"
    ).encode()
    # Aggregate packs already contain compressed entry ZIPs. Store their members
    # without an outer DEFLATE pass so the bytes remain identical across zlib
    # patch versions used by local builders and GitHub Actions.
    national_pack = stable_zip(national_files, compress=True)
    national_path = ARTIFACTS / NATIONAL_PACK_NAME
    outputs[national_path] = national_pack
    outputs[national_path.with_suffix(national_path.suffix + ".sha256")] = adjacent_checksum(
        national_path.name, national_pack
    )

    complete_files = {
        "README.md": (
            "# The Record current update pack\n\n"
            f"Release: {VERSION}\nRelease date: {RELEASE_HUMAN}\nEditorial/base-release cutoff: {CHECKED_AT}\n\n"
            f"Contains {len(national_entries)} national and {len(in6_entries)} IN-6 current-layer records. "
            "Each brief and entry pack preserves the individual record's evidence-check time; the release cutoff does not imply that every record was re-researched on that date. "
            "The national and IN-6 briefs at the pack root are generated from the current canonical layer. "
            "Entry-pack digests are consolidated in entries/SHA256SUMS.txt. "
            "A separately labeled snapshots directory preserves the immutable July 18 IN-6 brief without presenting it as current. "
            f"The full searchable Trump archive renders {ARCHIVE_METRICS['totals']['full_archive_runtime_entries']:,} active canonical/bridged entries. "
            f"It retains {ARCHIVE_METRICS['totals']['superseded_legacy_tombstones']:,} duplicate tombstones outside that count. "
            "External archive units and normalized crosslinks remain separate until source review and deduplication promote a distinct event.\n"
        ).encode(),
        NATIONAL_BRIEF_NAME: brief_bytes,
        IN6_CURRENT_BRIEF_NAME: in6_brief_bytes,
        RUN_RECEIPT_NAME: receipt_bytes,
        "EDITORIAL_AUTOMATION.md": (ROOT / "EDITORIAL_AUTOMATION.md").read_bytes(),
        "AI_PROVENANCE.md": (ROOT / "AI_PROVENANCE.md").read_bytes(),
        "current_layer_bridge.js": (ROOT / "current_layer_bridge.js").read_bytes(),
        "data/current_entries.json": (ROOT / "data/current_entries.json").read_bytes(),
        "data/CURRENT_HISTORY_FORMAT.md": (ROOT / "data/CURRENT_HISTORY_FORMAT.md").read_bytes(),
        "data/archive_metrics.json": (ROOT / "data/archive_metrics.json").read_bytes(),
        "data/archive_registry.json": (ROOT / "data/archive_registry.json").read_bytes(),
        "data/federated_records.json": (ROOT / "data/federated_records.json").read_bytes(),
        "data/legacy_entries.json": (ROOT / "data/legacy_entries.json").read_bytes(),
        "data/legacy_revisions.json": (ROOT / "data/legacy_revisions.json").read_bytes(),
        "data/legacy_restoration_manifest.json": (ROOT / "data/legacy_restoration_manifest.json").read_bytes(),
        "data/release.json": (ROOT / "data/release.json").read_bytes(),
        "data/source_ledger.csv": (ROOT / "data/source_ledger.csv").read_bytes(),
        "data/source_ledger.json": (ROOT / "data/source_ledger.json").read_bytes(),
        "data/editorial_state.json": (ROOT / "data/editorial_state.json").read_bytes(),
        "data/research_queue.json": (ROOT / "data/research_queue.json").read_bytes(),
        "data/truth_social_reviews.json": (ROOT / "data/truth_social_reviews.json").read_bytes(),
        "schemas/editorial_state.schema.json": (ROOT / "schemas/editorial_state.schema.json").read_bytes(),
        "schemas/federated_record.schema.json": (ROOT / "schemas/federated_record.schema.json").read_bytes(),
    }
    in6_brief = ARTIFACTS / "THE_RECORD_IN6_UPDATE_BRIEF_2026-07-18.md"
    if in6_brief.exists():
        complete_files[f"snapshots/{in6_brief.name}"] = in6_brief.read_bytes()
        complete_files["snapshots/README.md"] = (
            "# Preserved snapshots\n\n"
            f"`{in6_brief.name}` is the immutable July 18 IN-6 brief. "
            f"The current canonical IN-6 brief for release {VERSION} is "
            f"`../{IN6_CURRENT_BRIEF_NAME}`. The snapshot and current per-entry "
            "packs must not be treated as one contemporaneous package.\n"
        ).encode()
    complete_entry_checksums = []
    for entry in entries:
        pack_path = ENTRY_DIR / entry["pack_filename"]
        pack_bytes = artifact_bytes(pack_path)
        complete_files[f'entries/{entry["pack_filename"]}'] = pack_bytes
        complete_entry_checksums.append(f'{digest(pack_bytes)}  {entry["pack_filename"]}')
    complete_files["entries/SHA256SUMS.txt"] = (
        "\n".join(complete_entry_checksums) + "\n"
    ).encode()
    # The complete pack embeds hundreds of already-compressed entry packs plus
    # the full canonical text datasets. BZIP2 keeps every member byte-for-byte
    # intact while keeping the deterministic aggregate below the authenticated
    # GitData connector's request envelope. Python's standard zipfile reader
    # and the repository ZIP-integrity gate both support this ZIP method.
    complete_pack = stable_zip(complete_files, compression=zipfile.ZIP_BZIP2)
    complete_path = ARTIFACTS / COMPLETE_PACK_NAME
    outputs[complete_path] = complete_pack
    outputs[complete_path.with_suffix(complete_path.suffix + ".sha256")] = adjacent_checksum(
        complete_path.name, complete_pack
    )

    checksum_candidates = {
        *ARTIFACTS.glob("*.md"),
        *ARTIFACTS.glob("*.zip"),
        *ENTRY_DIR.glob("*.zip"),
        *(path for path in outputs if path.suffix in {".md", ".zip"}),
    }
    checksum_rows = []
    for path in sorted(checksum_candidates, key=lambda item: item.relative_to(ARTIFACTS).as_posix()):
        data = artifact_bytes(path)
        checksum_rows.append(f"{digest(data)}  {path.relative_to(ARTIFACTS).as_posix()}")
    outputs[ARTIFACTS / "SHA256SUMS.txt"] = ("\n".join(checksum_rows) + "\n").encode()
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Build deterministic current-release artifacts from data/release.json.")
    parser.add_argument("--check", action="store_true", help="fail if committed artifacts differ from generated bytes")
    args = parser.parse_args()
    outputs = build_outputs()
    mismatches = []
    for path, expected in outputs.items():
        if args.check:
            if not path.exists() or path.read_bytes() != expected:
                mismatches.append(path.relative_to(ROOT).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected)
    if mismatches:
        print("Release artifacts are stale:")
        print("\n".join(f"- {path}" for path in mismatches))
        return 1
    print(f"{'Verified' if args.check else 'Built'} {len(outputs)} deterministic release artifacts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
