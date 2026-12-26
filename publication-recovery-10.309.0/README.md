# Preserved release candidate 10.309.0 — not published

This maintenance branch carries an exact Git bundle of the locally accepted
candidate 57e06ea3498167149b8b456bd4cb06a409ea03d4 and tree 853448440d2ce4138ba16a6b75f9c5a59d25f9a5. It is not the candidate's
publication branch and must not be merged. The root canonical contents are
unchanged from 59d8525abe8483517efb87be054aa7393b6e6394; neither public audience nor live cutoff changes.

GitData preflight requires 16,800,949 bytes including its reserve, beyond the 16,777,216-byte connector envelope for the exact canonical JSON. Native Git's noninteractive dry run returned 'fatal: unable to get password from user'; browser upload is unavailable in this workspace.

The exact research window, deferred candidates, evidence review, Truth Social
and Trump TV checks are preserved in the bundle. Read candidate-release.json,
candidate-change-notes.json, run-receipt.md, and acceptance.json before
resuming. Concatenate candidate.bundle.part-* in numbered order, verify the
part hashes and reconstructed bundle SHA-256 in manifest.json, and run
git bundle verify in a checkout with the prerequisite base. The bundle
advertises HEAD at the candidate commit. Fetch it into a new local review
branch, verify the exact tree, then use an authorized transport for that tree.
If main advanced, reconcile and re-run all gates from current main rather than
merging the carrier. The normal PR, CI, post-merge Pages, and mirror gates
remain required.
