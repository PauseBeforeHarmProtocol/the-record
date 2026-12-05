# The Record live-maintenance rules

This file is the durable acceptance policy for scheduled national-record updates. The automation's quota is a research target, never permission to pad the archive.

## Canonical data and generated outputs

Historical records are edited only in `data/legacy_entries.json`. Current national and IN-6 records are edited only in `data/current_entries.json`; release state belongs in `data/release.json`, and current source metadata belongs in `data/source_ledger.json`. A current record is canonically publishable only when its explicit `review_status` is `current-standard-reviewed` or `corrected`; the presence of a Maybe / Therefore field alone must never imply that status. Federated archive metadata must retain each upstream archive's own unit, scope, observation time, and provenance. Unlike upstream counts are never added together, and an upstream item does not become a verified Record entry without source-level editorial review, the complete reasoning-layer contract, and a duplicate/lifecycle decision.

The legacy blocks inside `the-record.html` and `docs/the-record.html`, the active-only compatibility view in `entries_array.js`, `data/archive_metrics.json`, `current_layer_bridge.js`, current static pages, CSV source ledger, release packs, and checksums are generated outputs. The two HTML custody representations retain superseded tombstones for stable redirects; `entries_array.js` deliberately excludes them so downstream consumers cannot double-count retired records. Do not repair or resolve one generated copy independently. Make the change in its canonical data file, regenerate every dependent output, and review the resulting diff.

- The entry-pack ZIP timestamp baseline fixes only ZIP member headers. Carry \`entry_pack_timestamp_baseline\` forward unchanged after adoption; members use the later of that date and the entry’s own displayed check date. Unchanged entry packs stay byte-identical across calendar runs, while modified content and all in-pack evidence dates are still regenerated and checked.
Earlier date-only aggregate artifact paths are a frozen compatibility boundary. When another release occurs on the same date, every new aggregate filename must include both the date and release version; a maintenance build may regenerate canonical per-entry packs, but it must not overwrite an earlier aggregate pack, brief, receipt, or checksum sidecar. When `maintenance_revision.base_editorial_version` is present, `new_entry_ids`, `added_entry_ids`, and `refreshed_entry_ids` describe the carried-forward base editorial release; the maintenance scope and its exact changed IDs belong in `maintenance_revision` and must be labeled separately in receipts and public copy.

Legacy stable IDs and review states must survive edits, merges, and corrections. A legacy entry marked `legacy-unreviewed` has not yet been revalidated under the current standard; that state does not assert that the entry is false.

Potential legacy content duplicates are a visible adjudication queue, not an automatic deletion. `data/archive_metrics.json` must surface exact, same-date, and cross-date heading candidates until an editor merges, distinguishes, or rejects them while preserving stable IDs and revision history. Once a duplicate is confirmed, keep the retired row as a `superseded` tombstone with `superseded_by` and `superseded_reason`; exclude it from runtime totals, sources, search, and the default timeline while redirecting its old stable permalink to the one active canonical record. A tombstone and all three state fields require an append-only ledger revision. Redirect chains, cycles, missing targets, and superseded-to-superseded targets fail the build.

Every newly added current record—and every legacy backfill that approaches the current bridge—must be compared across active legacy and national-current layers. Exact formal identifiers, canonical primary/official URLs, normalized headings, direct-source overlap, date proximity, and fact similarity are collision signals. A candidate requires an explicit `distinct_lifecycle_stage` or `false_positive` resolution with both IDs and notes. A `same_event_update` must consolidate or suppress one active row before publication; recording the label alone is not permission to double count. Duplicate legacy IDs, normalized source-ledger URLs, registry IDs/metrics, divergent generated representations, and unresolved strong cross-layer collisions are structural errors and must fail.

In the federated layer, machine candidates may coexist only as unpublished research leads. Independently derived evidence-URL, formal-ID, fact/title, canonical-target, date-interval, family, chronology, and lifecycle-cycle checks must run before review or publication; editor-entered hashes are never the only barrier. Two reviewed or published records may not claim the same event or target unless they are explicitly reciprocal, chronological stages in the same event family. A published crosswalk may target only a canonical record that has completed The Record's evidence and Maybe / Therefore standard.

For auditability, `data/federated_records.json` and other explicitly labeled research exports may publicly expose substantive AI-assisted draft fields before human review. Public accessibility is not publication authorization. Every such record must state that it is unreviewed, unauthorized for canonical publication, excluded from all canonical totals, and not presented as a finding. Public pages may summarize its origin and workflow state, but must not render draft analysis as accepted editorial content. Claims that “all AI-assisted content is human-approved” therefore apply only to canonically published findings, never to transparently exposed research-draft data.

## Publication threshold

An item qualifies when it documents a material exercise, attempted exercise, review, or measurable result of presidential or federal power. Examples include signed actions, implemented policy, formal proposals, court rulings, appropriations or expenditures, credible investigations, war-powers decisions, and evidence-based effectiveness findings.

Each entry must:

- carry an explicit canonical review state rather than deriving publication readiness from the presence of analysis fields;
- separate sourced facts from significance and from the strongest relevant administration response;
- include a labeled **Maybe / Therefore** layer: the strongest plausible competing frame or material uncertainty, followed by the evidence-bound consequence, falsifier, or remaining test;
- describe the evidence state precisely: announced, proposed, ordered, implemented, enjoined, reversed, reported, or independently measured;
- use a primary record when reasonably available and independent reporting for corroboration or context;
- use at least two independent sources when a consequential claim rests mainly on unnamed sources;
- avoid duplicating an existing event; update an existing entry when the underlying event has evolved;
- preserve uncertainty and avoid turning an allegation, stated intent, or pending action into an accomplished fact;
- include a visible checked time, working source URLs, institutions, and a reproducible entry pack.

For a candidate branch, `current-standard-reviewed` or `corrected` is a proposed canonical state that must be supported by the review record and exact-field diff. Phillip Linstrum remains the final publication acceptance authority: no candidate state becomes canonical merely because a generator or validator accepts its shape, and no AI system may merge it on that basis alone.

Phillip's standing maintenance instruction expressly authorizes opening a PR, waiting for CI, and merging routine national maintenance when the evidence, local acceptance and CI gates pass. That scoped instruction supplies publication authority; a fresh conversational approval is not required on every run. Phillip retains final human authority and may hold or reject a specific candidate, and no validator, generated review label or AI decision alone grants merge permission. Record the applicable standing authorization in release metadata and the PR, honor any candidate-specific hold, and merge after all gates pass. An explicit instruction to release the current version or push it to the Record sites likewise satisfies the gate for that scope; the October 27, 2026 instruction expressly approves the accumulated backlog. Do not ask for that same approval again or indefinitely stack new maintenance PRs behind an unmerged release: surface the actual release blocker and consolidate retained candidates against current `main` when authorized. A consolidation preserves intermediate source windows, original review and evidence-as-of times, unresolved leads and versioned artifacts; it does not claim a new research scan or bypass failed checks.

## Six-hour run

### Required reliability contract (10.32.0 onward)

- Read `data/editorial_state.json`, `data/research_queue.json`, and `data/truth_social_reviews.json` before research. The immutable migration baseline retains existing review labels; it is not a new source review. Do not edit baseline hashes to permit changed content.
- Use `research_window.through_utc` as the previous coverage boundary. A new research run records `from_utc`, `through_utc`, `precision: "second"`, and `timezone: "America/Indiana/Indianapolis"` in release metadata. `checked_at` is only the human-readable display. Existing minute-precision boundaries are labeled honestly; never invent historical seconds. Keep article publication time, action/effective date, source inspection time and completed research coverage separate. A feed fetch timestamp does not establish coverage of other sources.
- Every added or materially changed current entry, including source-ledger changes affecting its evidence, requires a matching content-bound review in `data/editorial_state.json`. Use `entry_content_hash(entry, ledger)` from `scripts/editorial_state.py`. Map every fact index and SHA-256 to specific attached sources, document hashes, locators, actual inspection times, evidence status and independent origin groups. Two syndicated copies are one origin. Review significance, response and Maybe/Therefore separately, with each text hash and review note. Record reviewer identity/kind and unresolved questions. Never populate these fields without actual inspection. Old receipts remain append-only; a changed content version requires a new receipt.
- Append a dated development for each added/refreshed record. Preserve the original event date and stable ID. `as_of_utc` is the material update's evidence-as-of time, bounded by the research cutoff. It is not the original action date or the later publication/merge time; the latter remains recorded in Git/CI history. Prefer an independent, committed exact-field change note as the hashed provenance file; do not create circular hashes against a generated package containing that same ledger. The seven-day digest ends at the editorial cutoff and includes material updates without adding another canonical count. Mere rechecks do not move an entry up the digest.
- Keep deferred candidates in `data/research_queue.json` with a stable ID, first-seen time/precision, status, reason, provenance and recheck trigger; use an exact `next_check_at` when known. Before changing a candidate, append its complete previous object to its `revisions` array. Never delete unresolved candidates. A candidate promoted to published must identify its canonical target. Earlier public inspection and later formal publication are separate timestamps, not an automatic reason to miss both windows.
- The Truth Social updater acquires data and creates pending inspection states; it does not review content. Record text and media inspection separately against `post_content_hash(post)`. When changing an inspection state, retain the complete previous object in a `revisions` array. A media URL, image-only post, successful download or OCR output is not completed visual review. Use `unavailable` when access fails and keep a recheck trigger. Report counts of reviewed, pending, unavailable and unrecorded posts separately. Do not say all posts were reviewed when any relevant content was inaccessible. Engagement-only changes do not invalidate a content review. `python scripts/update_truth_social_feed.py --check` is an offline integrity check and never advances the feed check time.
- For software-only maintenance, use `engineering_revision` with the preserved base version/commit and explicit scope. Do not advance the research cutoff or change editorial content. Review migration, schema, code and historical corrections require a full package build.
- A strictly feed-only release may set `artifact_mode: "feed-only"` and `editorial_snapshot` with the prior full snapshot's `version` and four `{path, sha256}` references: `complete_pack`, `national_pack`, `national_brief`, `in6_brief`. Paths remain directly under `artifacts/`. All new/added/refreshed IDs and corrections must be empty. The validator requires byte equality for all snapshot canonical inputs and entry ZIPs. Reuse the original full snapshot across consecutive feed releases, not a prior feed-only receipt. Never overwrite old aggregates. Generate a fresh small receipt and checksum manifest; downloads explicitly label the reused snapshot's embedded metadata as historical. Current feed metadata and inspection states remain separately available. A source, record, reasoning, historical, federation or schema change forbids feed-only reuse.
- Run the ordered builders below, then `python scripts/accept_release.py --base-ref BASE_COMMIT --receipt /tmp/record-acceptance.json`. The same runner is used by GitHub Actions. It requires dependencies, complete schemas, source/legacy/metrics/federation/bridge/package/page checks, regression tests, repository validation, JavaScript, Python compilation, all ZIP integrity and repository/nested-package credential scans. Missing dependencies fail. A generated editorial receipt is not proof that tests ran; only the execution receipt and CI attest actual passed/failed/not-run gates.

1. Read `data/release.json`, both canonical entry datasets, the source ledger, the generated archive metrics, the federated archive registry, and recent merged or open maintenance pull requests.
2. Refresh the Truth Social fallback with `python scripts/update_truth_social_feed.py`, then review new posts since the prior snapshot as leads. A post is a primary record of what Trump published, not independent proof of claims inside it.
3. Search from the last checked time through the run time. Aim for at least four qualifying national items.
4. Publish fewer than four when fewer than four pass the threshold. Record rejected candidates and the reason; never manufacture volume.
5. Check for corrections or material developments to existing entries before creating new IDs.
6. Edit canonical JSON and release metadata only. Use `data/legacy_entries.json` for historical remediation; never hand-edit a generated legacy representation. The landing pages summarize, while the full Trump archive remains the canonical long-form research layer.
7. Regenerate deterministic outputs in this order:
   1. `python scripts/sync_source_ledger.py`
   2. `python scripts/apply_legacy_remediations.py` when the append-only revision ledger changed
   3. `python scripts/sync_legacy_data.py`
   4. `python scripts/build_archive_metrics.py`
   5. `python scripts/sync_readme_metrics.py`
   6. `python scripts/validate_federated_records.py --self-test`
   7. `python scripts/build_legacy_bridge.py`
   8. `python scripts/package_current_release.py`
   9. `python scripts/build_current_pages.py`
   10. `python scripts/build_pages_external_artifacts.py`
   11. `python scripts/validate.py`
8. Repeat the same dependency order using each builder's `--check` mode where available: source ledger, legacy remediation ledger, legacy synchronization, archive metrics, README metrics, federated records, legacy bridge, packaging, current pages, Pages external-artifact inventory, then the repository validator. Packaging precedes page generation because the downloads page publishes the generated artifact hashes. The Pages inventory keeps byte-identical older aggregate files in Git while publishing SHA-pinned replacement links and enforcing the staged-source budget. Run the JavaScript syntax checks after the repository validator.
9. Open a reviewable pull request and wait for GitHub Actions. Merge only when the evidence checks, local validation, deterministic checks, and CI all pass. Otherwise leave the pull request open and report the blocker.

Ordinary six-hour currentizations should leave the large historical application body unchanged except for deterministic legacy synchronization when canonical legacy data actually changed. Current national entries and release metadata reach the published archive through the generated bridge.

## Authenticated publication transport

A shell `git push` failure caused by missing HTTPS credentials does not establish that the connected GitHub app is unable to publish. Inspect the available authenticated connector before declaring the entire run blocked. Do not request, print, or store a personal access token to bridge the two environments.

`scripts/prepare_gitdata_publish.py` and `scripts/publish_gitdata_runtime.js` provide a GitData transport for a clean, committed, locally accepted tree. They do not authorize publication or bypass evidence review, final acceptance, PR review, CI, branch protection, or merge gates. Create a unique `maintenance/` branch through the connector at the current verified main commit, then prepare a scratch manifest outside the checkout:

```sh
python scripts/accept_release.py --base-ref BASE_COMMIT --receipt /tmp/record-acceptance.json
python scripts/prepare_gitdata_publish.py plan --base-ref BASE_COMMIT --receipt /tmp/record-acceptance.json --output /tmp/record-gitdata-plan.json
```

Run the transport from `functions.exec`, where authenticated GitHub tools are available. Substitute the actual absolute checkout path and already-created branch. The script and plan are read into the execution runtime; do not print their payloads or base64 content into a conversation:

```javascript
const root = "/absolute/path/to/checkout";
const source = await tools.exec_command({
  cmd: "cat scripts/publish_gitdata_runtime.js", workdir: root, max_output_tokens: 20000
});
if (source.exit_code !== 0) throw new Error("Cannot load transport");
const publish = eval(source.output + "\npublishGitDataRuntime");
const result = await publish({
  tools, root, planPath: "/tmp/record-gitdata-plan.json",
  repository: "PauseBeforeHarmProtocol/the-record",
  branch: "maintenance/UNIQUE_RELEASE_BRANCH",
  message: "Maintain The Record: accepted release VERSION",
  report: value => notify(value)
});
text(result);
```

The plan reuses unchanged Git subtree and blob hashes, uploads each new blob once, and creates only changed trees in child-before-parent order. Where a directory exists at the base path, its request supplies `base_tree_sha` and only added/changed children plus explicit `sha: null` deletions. This avoids resending a large historical artifact directory to add a few new artifacts. The manifest retains complete target entries and their expected full tree SHA; directories with no base counterpart use complete entries. Small payloads are grouped; large binary artifacts use bounded 192 KiB raw chunks assembled inside the runtime. This avoids shell-output truncation and preserves binary bytes, executable/symlink modes, Unicode names, renames, and deletions. The connector uses an exactly decoded UTF-8 body only for strictly valid large text whose base64 envelope would exceed the connector size limit. It checks the final JSON body size and still requires byte-exact Git object SHA parity. For an oversize binary or UTF-8 request, retain the accepted candidate and use authenticated native Git rather than rewriting away version history.
Every returned blob and subtree SHA must equal the planned local Git hash; the final remote tree SHA must equal the accepted local commit's tree SHA.

The transport verifies the acceptance receipt against the complete tested inventory before upload and again before creating the remote commit. It requires remote main to remain at the accepted base and the maintenance branch to remain at its explicitly expected head, and updates the maintenance ref with `expected_sha` and `force: false`. Initially the expected branch head defaults to the accepted main commit. To add a validated fix to the same PR, prepare with `--transport-base-ref LOCAL_PREVIOUSLY_PUBLISHED_COMMIT` and pass `expectedBranchSha: "REMOTE_PREVIOUSLY_PUBLISHED_COMMIT"` to the runtime. It verifies the remote parent's tree equals that local transport-base tree before reusing objects, then parents and leases the new remote commit against that head. The acceptance base remains current main; transport reuse never changes the accepted research boundary. A race, failed request, incomplete response, hash mismatch, or input drift stops publication. Unreferenced uploaded objects are harmless and may be reused on retry; never retry a rejected lease without inspecting the new head and rebuilding the plan as needed. The remote commit hash may differ from the local commit because GitHub supplies commit metadata; exact tree equality is the parity requirement.

After transport, open the PR and run the existing acceptance and merge process. Report actual branch/PR/CI/merge state separately; an uploaded blob, constructed commit, or successful branch update is not a merged release. Keep receipt and manifest scratch files outside the repository so they cannot create self-referential package hashes. On every future run, start from fresh main and retain the exact research boundary; a transport failure does not advance coverage.

## Correction rule

Never silently overwrite a material error. Add a timestamped correction note to the affected entry, retain the original claim in version history, regenerate its evidence pack, and summarize the correction in the run receipt.

AI output is drafting and review assistance, not a source.
