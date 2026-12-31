"""Apply source-bound editorial changes to the retained 10.317.0 tree."""
import copy
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from night_records import records, sources

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "repo"
sys.path.insert(0, str(REPO / "scripts"))
from editorial_state import append_entry_history, canonical_bytes, entry_content_hash, matching_review, post_content_hash

version = "10.318.0"
previous = "10.317.0"
now = sys.argv[1]
observed = datetime.fromisoformat(now.replace("Z","+00:00")).astimezone(ZoneInfo("America/Indiana/Indianapolis"))
eastern = observed.strftime("%Y-%m-%d %I:%M:%S %p %Z")
checked = observed.strftime("%Y-%m-%d %I:%M %p %Z")
date = observed.date().isoformat()
sha = lambda b: hashlib.sha256(b).hexdigest()
def load(rel, ref="retained-noon"):
    return json.loads(subprocess.check_output(["git","-C",str(REPO),"show",ref+":"+rel]))
def put(rel, obj, compact=False):
    path = REPO / rel
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",",":") if compact else None, indent=None if compact else 2)+"\n", encoding="utf-8")
    return sha(path.read_bytes())
def extend_unique(items, value):
    if value not in items: items.append(value)

entries = load("data/current_entries.json")
indexed = {x["id"]:x for x in entries}
public = {x["id"]:x for x in load("data/current_entries.json","main")}
ledger = load("data/source_ledger.json")
rev = load("data/editorial_state.json")
release = load("data/release.json")
scope = release["research_window"]["through_utc"]
assert scope == "2026-12-30T17:09:17Z" and release["version"] == previous
assert release["research_window"]["from_utc"] == "2026-12-26T05:14:40Z"
old_devs = {x["entry_id"]:x for x in rev["developments"] if x["release_version"] == previous}
old_notes = {x["entry_id"]:x for x in load(f"data/editorial_change_notes/{previous}.json")["changes"]}
sid_map, docs = {}, {}
for sid,(name,publisher,kind,url,file) in sources.items():
    prior_sid = next((k for k,v in ledger.items() if v["url"].rstrip("/") == url.rstrip("/")), None)
    target = prior_sid or sid
    sid_map[sid] = target
    docs[sid] = sha((ROOT / "evidence" / file).read_bytes())
    if not prior_sid:
        ledger[target] = {"date": "2026-12-30","name":name,"publisher":publisher,"type":kind,"url":url}

added, refreshed = [], []
for entry_id,new_info in records.items():
    if entry_id in indexed:
        assert "tags" not in new_info
        old = indexed[entry_id]
        old_review = matching_review(old, ledger, rev)
        assert old_review, entry_id
        inherited = copy.deepcopy(old_review["claims"])
        assert len(inherited) == len(old["facts"]), entry_id
        entry = copy.deepcopy(old)
        entry["version_history"] = append_entry_history(old, now, previous)
        entries[entries.index(old)] = entry
        refreshed.append(entry_id)
    else:
        assert "tags" in new_info
        entry = {"id":entry_id,"date":"2026-12-30","display_date":"December 30, 2026","scope":"national",
                 "tags":new_info["tags"],"institutions":new_info["institutions"],"facts":[],"sources":[],
                 "pack_filename":f"{entry_id}.zip","pack_path":f"artifacts/entries/{entry_id}.zip"}
        inherited = []
        entries.append(entry)
        added.append(entry_id)
    indexed[entry_id] = entry
    facts = new_info["facts"]
    base_index = len(entry["facts"])
    entry["facts"].extend(f[0] for f in facts)
    for field in ("title","dek","significance","goalpost","maybe_therefore","evidence"):
        entry[field] = new_info[field]
    entry.update(checked_at=checked,review_status="current-standard-reviewed")
    claim_rows = inherited[:]
    for i,(fact,sids,locator) in enumerate(facts):
        for s in sids: extend_unique(entry["sources"],sid_map[s])
        claim_rows.append({"fact_index":base_index+i,"fact_sha256":sha(fact.encode()),"relies_on_unnamed_sources":False,
          "supports":[{"source_id":sid_map[s],"locator":locator,"inspected_at":now,"document_sha256":docs[s],
                       "origin_group":sources[s][1],"evidence_status":new_info["status"]} for s in sids]})
    digest = entry_content_hash(entry,ledger)
    reason = [
        ("significance","Reviewed separately for concrete consequences, scope and outcome limits."),
        ("goalpost","Reviewed separately against attributed administration evidence; stated rationale is not a demonstrated effect."),
        ("maybe_therefore","Reviewed separately for plausible limitations and a test using future source records.")
    ]
    rev["reviews"].append({"entry_id":entry_id,"review_id":f"{version}:{entry_id}:{digest[:12]}","content_sha256":digest,
        "reviewed_at":now,"reviewer":{"name":"OpenAI Codex editorial maintenance","kind":"ai_assisted"},
        "claims":claim_rows,"reasoning_review":[{"field":k,"text_sha256":sha(entry[k].encode()),"review_note":n} for k,n in reason],
        "unresolved_questions":[entry["maybe_therefore"].split("Therefore ",1)[1]]})

for eid in added:
    extend_unique(release["added_entry_ids"],eid)
    extend_unique(release["new_entry_ids"],eid)
for eid in refreshed:
    if eid not in release["added_entry_ids"]: extend_unique(release["refreshed_entry_ids"],eid)
    extend_unique(release["new_entry_ids"],eid)
prior_unchanged = [eid for eid in old_devs if eid not in records]
release["run_changes"] = {"added_entry_ids":added,"refreshed_entry_ids":refreshed,"retained_entry_ids":prior_unchanged}
release["retained_stages"].append({"version":previous,"source_commit":"26cf721bc44d197a2c3cf91e17ec21635f7eb1bb",
    "research_through_utc":scope,"reason":"Locally accepted; retained exact bundle and 27 passing gates on verified GitHub recovery branch."})
release.update(version=version, checked_at=checked, release_iso=date, release_human=observed.strftime("%B %d, %Y"),
               window_ended_at=now, week_start=(observed.date()-timedelta(days=6)).isoformat(), week_end=date)
release["week_label"] = f"{release['week_start']} through {release['week_end']}"
release["research_window"]["through_utc"] = now
release["research_window"]["note"] = f"Fresh bounded review after retained 10.317.0 through {scope}; combined window starts at the last published boundary. Selected catch-up does not close the separate November 20–December 3 gap."
release["editorial_notes"] = "Selected verified dispositions, updates to existing developments, and newer validated Truth Social material. Earlier guarded corrections, the historical body, and IN-6 are preserved."
release["publication_transport_attempts"] = [
    {"route":"Native Git from the scheduled workspace","outcome":"Dry-run continues to require GitHub HTTPS authentication; no mutation attempted."},
    {"route":"Authenticated GitData","outcome":"Exact UTF-8 payload exceeds the 16 MiB request envelope. Recovery custody is not a PR, accepted GitHub release, or live deployment."}]
release["legacy_quality"] = {"checked_at_utc":now,"result":"no_material_change","summary":"Canonical legacy collision scan for the selected bills and current actions found no merge-ready historical change in this batch. Existing source-health and duplicate queues were retained."}

notes=[]
for eid in release["new_entry_ids"]:
    e=indexed[eid]
    if eid not in records:
        notes.append(old_notes[eid])
        continue
    base=public.get(eid)
    fields=sorted(k for k in set(e)|set(base or {}) if (base or {}).get(k)!=e.get(k))
    notes.append({"entry_id":eid,"kind":"material_refresh" if base else "added","summary":records[eid]["action"],
                  "note":"December 30 verified development; original stable date retained when applicable. No inference of later outcome.",
                  "previous_sha256":sha(canonical_bytes(base)) if base else None,"exact_changed_fields":fields,
                  "prior_version_history_rows":len(base.get("version_history",[])) if base else 0})
prov_path=f"data/editorial_change_notes/{version}.json"
prov_sha=put(prov_path,{"changes":notes,"version":version,"window":release["research_window"]})
for note in notes:
    eid=note["entry_id"]
    kind=("added" if eid in added else "material_refresh") if eid in records else old_devs[eid]["kind"]
    if eid in records:
        effective=now
        n="Facts, significance, response and Maybe / Therefore reviewed separately; further implementation or remedies not presumed."
    else:
        effective=old_devs[eid]["as_of_utc"]
        n="Inherited local candidate development; source timing and original review retained. Not a new editorial action in this run."
    rev["developments"].append({"change_id":f"{version}:{eid}:{kind}","entry_id":eid,"kind":kind,
        "release_version":version,"as_of_utc":effective,"timestamp_precision":"second","summary":note["summary"],
        "note":n,"provenance_path":prov_path,"provenance_sha256":prov_sha})

queue=load("data/research_queue.json")
held=[
 ("iran-cuba-private", "Reported Iran briefing and possible Cuba discussion", "Reuters cites unnamed people. The public schedule confirms a policy meeting only, not its reported topics, a decision, or a policy change. No second independent confirmation of the consequential claim was located.",
  ["https://www.reuters.com/world/us/trump-aides-meet-iran-next-steps-possibly-cuba-sources-say-2026-12-30/","https://pool.pp.tools/schedule"], "Recheck a named official, official release, or independent origin."),
 ("s6088-final", "S. 6088 final presidential disposition", "GovInfo still listed December 21 presentment, and no signed, vetoed or enacted status was verified. Closed-press signing time does not establish this bill’s disposition.",
  ["https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119s6088.xml"], "Recheck Congress, GovInfo and the White House for named disposition."),
 ("omnibus-follow-up", "Other year-end enactments in White House signing lists", "The lists overlap and include already documented measures and ceremonial bills. Additional individual material records require text, dates and duplicate review; no portfolio-wide total or inclusion inference was made.",
  [sources["wh_dec30_package_103_2026"][3]], "Review remaining texts and independently verified implementation or dates as meaningful; do not repeat prior signings."),
]
for key,title,reason,urls,trigger in held:
    release["rejected_candidates"].append({"title":title,"reason":reason,"source_urls":urls})
    queue.append({"candidate_id":f"candidate-2026-12-31-midnight-{key}","title":title,"first_seen_at":now,
                  "timestamp_precision":"second","status":"withheld","reason":reason,"provenance":urls,
                  "canonical_id":None,"next_check_at":None,"recheck_trigger":trigger})
put("data/research_queue.json",queue)

meta=json.loads((ROOT/"baseline/data/truth_social_feed_meta.json").read_text())
feed=json.loads((ROOT/"baseline/data/truth_social_seed.json").read_text())
post_reviews=load("data/truth_social_reviews.json")
id_details={
 "117878662018538215":("not_applicable","Reviewed repost text and destination URL. The external reel content was not verified; no independent factual claim or new action established."),
 "117877736746332124":("reviewed","Visually inspected still image showing construction activity; date of capture, authority, contracting and legal compliance are not established by the posting."),
 "117877736315756265":("reviewed","Visually inspected second construction still; not evidence of a new order, appropriation or official approval.")
}
for p in feed:
    if p["id"] not in id_details: continue
    media,note=id_details[p["id"]]
    if p["id"]=="117878662018538215": media="unavailable"
    d={"post_id":p["id"],"content_sha256":post_content_hash(p),"text_status":"pending",
       "media_status":"pending" if p.get("media") else "not_applicable","reviewer":None,"reviewed_at":None,
       "note":"Acquired as a research lead; not verification of claims."}
    post_reviews.append({**d,"text_status":"reviewed","media_status":media,"reviewer":"OpenAI Codex editorial maintenance",
                         "reviewed_at":now,"note":note,"revisions":[d]})
put("data/truth_social_reviews.json",post_reviews)
for file in ("truth_social_seed.json","truth_social_feed_meta.json"):
    (REPO/"data"/file).write_bytes((ROOT/"baseline/data"/file).read_bytes())
release["truth_social_inspection"] = {"new_posts":3,"new_text_reviewed":3,"new_text_not_recorded":0,"new_media_reviewed":2,
 "new_media_pending":0,"new_media_unavailable":1,
 "counts":{"text_reviewed":3,"media_reviewed":2,"media_unavailable":1},**{k:meta[k] for k in ("checked_at_utc","checked_at_eastern","latest_post_id","latest_post_at_utc","latest_post_at_eastern")},
 "note":"Two construction images visually reviewed; no independent new action. The third is an external-reel repost, with the reel content not verified."}

tv=release["trump_tv_monitoring"]
tv.update(checked_at_utc=now, checked_at_eastern=eastern,
   summary="No qualifying new item located in the material reviewed. The official pages still linked the same player; the visible Shield of the Americas, veterans-law, and Cuba clips were already cataloged.",
   inspection_status="Official White House Trump TV, Live, Videos, Remarks and Releases pages and linked stream metadata reviewed; playable footage and captions not verified.",
   inspected_items=["White House Trump TV and Live metadata, player A4gNgHfZ-v4", "Dated Videos listings, including the repeated Shield of the Americas, veterans-law, and Cuba clips", "White House Remarks and Releases; no complete transcript feed assumed"],
   gaps=["No verified playable stream, captions, new costs or documented funding/oversight finding in the reviewed material. Last successful broadcast-content boundary unchanged."])

registry=load("data/archive_registry.json")
archive_pages={"trump_archive":"https://trump-archive.com/archive","undotrump":"https://www.undotrump.com/","immigration_policy_tracking_project":"https://immpolicytracking.org/policies/","record47":"https://record47.org/"}
updated={"trump_archive.total_items":16783,"trump_archive.truth_social_posts":13912}
for a in registry["archives"]:
    key=a["archive_id"]
    a["check_history"].append(copy.deepcopy(a["last_check"]))
    result="verified_unchanged"
    note="Primary project page rechecked; no change recorded to an equivalent existing measure."
    if key=="trump_archive":
        result="verified_changed"
        note="Primary monthly index showed 16,783 items, 13,912 posts, 2,182 speeches/transcripts. Units kept separate."
    if key=="record47":
        result="access_gap_prior_measurement_retained"
        note="Front page checked; API statistics were not verifiable in the inspection. No re-scoped or combined measure."
    a["last_check"]={"checked_at":now,"state":result,"verification_pages":[archive_pages[key]],"note":note}
    for m in a["measurements"]:
        if m["metric_id"] not in updated or m["value"]==updated[m["metric_id"]]: continue
        a["measurement_history"].append(copy.deepcopy(m))
        m.update(value=updated[m["metric_id"]],observed_at=now,note="Observed on primary monthly index; existing scope and unit unchanged. No canonical imports.")
put("data/archive_registry.json",registry)
release["external_archive_inspection"]={"checked_at":checked,"checked_at_utc":now,
 "summary":"All four primary project pages checked; only two same-scope Trump Archive measures changed. Record47 API observation was unavailable. Zero canonical imports.",
 "updated_archives":["trump_archive"],"unchanged_archives":["undotrump","immigration_policy_tracking_project"],
 "scope_reconciliation_archives":[],"observed_changed_archives":["trump_archive"],"access_gap_archives":["record47"]}

put("data/current_entries.json",entries,compact=True)
put("data/source_ledger.json",ledger)
put("data/editorial_state.json",rev,compact=True)
put("data/release.json",release)
print("staged",version,"from",scope,"through",now,"added",added,"refreshed",refreshed)
