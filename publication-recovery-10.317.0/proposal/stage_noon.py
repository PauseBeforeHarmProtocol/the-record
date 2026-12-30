import copy
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from noon_records import ACCOUNTS, NONPROFIT, POW, SOURCES, STABLE, UPDATES

TOP = Path(__file__).resolve().parent
ROOT = TOP / "repo"
sys.path.insert(0, str(ROOT / "scripts"))
from editorial_state import append_entry_history, canonical_bytes, digest, entry_content_hash, matching_review, post_content_hash

VERSION = "10.317.0"
PRIOR = "10.316.0"
BOUNDARY = "2026-12-30T05:07:47Z"
THROUGH = sys.argv[1]
LOCAL = datetime.fromisoformat(THROUGH).astimezone(ZoneInfo("America/Indiana/Indianapolis"))
CHECK = LOCAL.strftime("%Y-%m-%d %I:%M %p %Z")
REVIEWER = "OpenAI Codex editorial maintenance"
POST_NOTE = "One newer text-only post, reviewed as evidence only of Trump's statement. The separately corroborated Wednesday transfer was entered on the existing event; the post's full-exchange count and timing were not independently verified."

def repo_git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])

def from_ref(ref, name):
    return json.loads(repo_git("show", f"{ref}:data/{name}.json"))

def write(name, obj, compact=False):
    file = ROOT / "data" / (name + ".json")
    file.write_text(json.dumps(obj, ensure_ascii=False, **({"separators":(",",":")} if compact else {"indent":2})) + "\n", encoding="utf-8")
    return digest(file.read_bytes())

entries = from_ref("retained-midnight","current_entries")
by_id = {e["id"]:e for e in entries}
public = {e["id"]:e for e in from_ref("main","current_entries")}
ledger = from_ref("retained-midnight","source_ledger")
state = from_ref("retained-midnight","editorial_state")
release = from_ref("retained-midnight","release")
assert release["research_window"]["through_utc"] == BOUNDARY == release["window_ended_at"]
assert release["research_window"]["from_utc"] == from_ref("main","release")["research_window"]["through_utc"]
assert release["release_iso"] == str(LOCAL.date())

documents = {}
for sid, date, label, publisher, source_type, url, path in SOURCES:
    assert sid not in ledger and not any(s["url"] == url for s in ledger.values()), (sid,url)
    ledger[sid] = {"date":date,"name":label,"publisher":publisher,"type":source_type,"url":url}
    documents[sid] = digest((TOP / "evidence" / path).read_bytes())

layers = {"significance":"Reviewed interpretation separately from verified status and outcomes.",
          "goalpost":"Reviewed the strongest relevant explanation or administration position without adopting it as evidence.",
          "maybe_therefore":"Reviewed the uncertainty and its independently observable follow-up tests separately."}
for eid, update in UPDATES.items():
    if eid in by_id:
        e = by_id[eid]
        previous_review = matching_review(e, ledger, state)
        assert previous_review, eid
        prior_claims = copy.deepcopy(previous_review["claims"])
        e["version_history"] = append_entry_history(e, THROUGH, PRIOR)
    else:
        assert eid not in public
        base = {"id":eid, "date":str(LOCAL.date()), "display_date":LOCAL.strftime("%B %d, %Y"),"scope":"national"}
        e = {**base, "facts":[], "sources":[], "tags":update["tags"],"institutions":update["institutions"],
             "pack_filename":eid+".zip","pack_path":"artifacts/entries/"+eid+".zip"}
        entries.insert(0, e)
        by_id[eid] = e
        prior_claims = []
    for field in ("title","dek","significance","goalpost","maybe_therefore","evidence"):
        e[field] = update[field]
    e["checked_at"] = CHECK
    e["review_status"] = "current-standard-reviewed"
    for fact, sources in update["claims"]:
        i = len(e["facts"])
        e["facts"].append(fact)
        supports = []
        for sid, locator, status in sources:
            if sid not in e["sources"]:
                e["sources"].append(sid)
            supports.append({"source_id":sid,"document_sha256":documents[sid],"origin_group":ledger[sid]["publisher"],
                             "locator":locator,"evidence_status":status,"inspected_at":THROUGH})
        prior_claims.append({"fact_index":i,"fact_sha256":digest(fact.encode()),"relies_on_unnamed_sources":False,"supports":supports})
    state["reviews"].append({
        "review_id":f"{VERSION}:{eid}","entry_id":eid,"content_sha256":entry_content_hash(e,ledger),
        "reviewed_at":THROUGH,"reviewer":{"name":REVIEWER,"kind":"ai_assisted"},"claims":prior_claims,
        "reasoning_review":[{"field":f,"text_sha256":digest(e[f].encode()),"review_note":note} for f,note in layers.items()],
        "unresolved_questions":[update["question"]]})

old_notes = {c["entry_id"]:c for c in from_ref("retained-midnight",f"editorial_change_notes/{PRIOR}")["changes"]}
old_developments = {d["entry_id"]:d for d in state["developments"] if d["release_version"] == PRIOR}
unchanged = [eid for eid in release["new_entry_ids"] if eid not in UPDATES]
release["version"], release["checked_at"], release["window_ended_at"] = VERSION, CHECK, THROUGH
release["research_window"].update(through_utc=THROUGH, note=(
    f"Fresh bounded review after retained 10.316.0 through {BOUNDARY}; exact combined window starts at the last published boundary. "
    "Selected catch-up does not close the separate November 20–December 3 gap."))
release["retained_stages"].append({"version":PRIOR,"source_commit":repo_git("rev-parse","retained-midnight").decode().strip(),
                                   "research_through_utc":BOUNDARY,"reason":"Locally accepted, not published; exact candidate preserved on verified GitHub recovery branch."})
release["run_changes"] = {"added_entry_ids":[STABLE,NONPROFIT],"refreshed_entry_ids":[POW,ACCOUNTS],"retained_entry_ids":unchanged}
for eid in (STABLE,NONPROFIT,POW,ACCOUNTS):
    if eid not in release["new_entry_ids"]:
        release["new_entry_ids"].append(eid)
    key = "refreshed_entry_ids" if eid in public else "added_entry_ids"
    if eid not in release[key]:
        release[key].append(eid)
release["editorial_notes"] = ("Four material noon developments: two stable-event refreshes and two additions. "
    "The December 29 Truth API ruling stays on its prior unpublished stable record, with no injunction inferred. Earlier guarded corrections, the historical body and IN-6 are preserved.")
release["legacy_quality"] = {"checked_at_utc":THROUGH,"result":"no_material_change",
    "summary":"Retained the canonical legacy remediation/source-health queue and revision ledger. No candidate was sufficiently resolved with direct record-specific evidence in this bounded cycle."}
release["publication_transport_attempts"] = [
    {"route":"native Git at preceding run","outcome":"GitHub credentials unavailable to shell; retry on this candidate"},
    {"route":"GitHub GitData connector at preceding run","outcome":"16 MiB exact JSON envelope preflight failed; exact candidate retained using split bundle custody"}
]
withheld = [
    ("Uncompleted December 31 POW tranche", "The December 30 reciprocal exchange was corroborated; the remaining tranche and the post’s precise full-exchange quantity were not verified.",
     [ledger["ua_pow_350_dec30"]["url"],ledger["ap_pow_exchange_dec30"]["url"],"https://truthsocial.com/@realDonaldTrump/117875578860643972"],"Check named, dated confirmation of the later reciprocal transfers."),
    ("Later order in The Intercept Media v. Trump, 26-cv-6867", "The December 29 ruling is already retained as NAT-2026-12-29-001. No subsequent injunction was verified; a likelihood finding and a request for remedy briefing do not enjoin conduct.",
     ["https://www.investing.com/news/economic-indicators/judge-says-paid-access-to-trumps-social-media-posts-likely-unconstitutional-5106722"],"Check the docket for a later remedy order or material change."),
    ("OCC bank appeals final rule", "December 29 agency issuance and December 30 Federal Register text were reviewed. No independent implementation evidence; prioritized the four higher-impact records in this bounded batch.",
     ["https://www.govinfo.gov/content/pkg/FR-2026-12-30/html/2026-26516.htm","https://www.occ.gov/news-issuances/news-releases/2026/nr-occ-2026-119.html"],"Recheck for independent substantive analysis or March 1 implementation."),
]
queue = from_ref("retained-midnight","research_queue")
for i, (title, reason, urls, trigger) in enumerate(withheld, 1):
    release["rejected_candidates"].append({"title":title,"reason":reason,"source_urls":urls})
    queue.append({"candidate_id":f"candidate-2026-12-30-noon-{i:02d}","title":title,"first_seen_at":THROUGH,
                  "timestamp_precision":"second","status":"withheld","reason":reason,"provenance":urls,
                  "canonical_id":None,"next_check_at":None,"recheck_trigger":trigger})

tv = release["trump_tv_monitoring"]
tv["checked_at_utc"], tv["checked_at_eastern"] = THROUGH, CHECK
tv["inspection_status"] = "Official pages and publication/replay metadata reviewed; no accessible footage or captions verified"
tv["summary"] = ("No qualifying new item located in the material reviewed. The official page and White House Live link to the same player. "
                 "Recent archive clips promote earlier actions or recap events already tracked; they are not new actions or evidence of programs airing.")
tv["gaps"] = ["Official player request did not yield verified playable footage or captions; do not infer that the stream was offline.",
              "No verified channel contracts, spending, staffing changes, press-access consequences or oversight findings identified in the material inspected. Last successful footage/caption review boundary unchanged."]
tv["inspected_items"] = ["Official Trump TV, White House Live, linked official player, Videos library, Remarks, Releases and Presidential Actions; checked official site publication and embed metadata only."]
for title, slug, vid, event, date, posted, fmt in (
    ("Veterans law signing highlight","president-trump-signs-the-historic-take-care-of-americas-veterans-act-into-law","i5P4T2bgXwI","2026-12-28","2026-12-29","December 29 6:16:05 p.m. EST","Edited clip of prior signing"),
    ("Cuba strike recap","eliminating-a-direct-threat-to-the-american-homeland","_SlvB-Z4UvY",None,"2026-12-29","December 29 10:37:21 a.m. EST","Edited clip; original footage date not verified"),
    ("Shield of the Americas meeting","president-trump-participates-in-a-meeting-with-leaders-of-the-shield-of-the-americas","RDIvw-VW6bM","2026-12-29","2026-12-29","December 29 8:46:23 p.m. EST","Meeting replay listing"),
    ("Trump Accounts promotional clip","families-across-america-thank-president-trump-for-trump-accounts","Na7mk6liFg8",None,"2026-12-26","December 26 12:45:40 p.m. EST","Older promotional clip; source event date unknown"),
):
    url = f"https://www.whitehouse.gov/videos/{slug}/"
    tv["items"].append({"title":title,"url":url,"video_id":vid,"event_date":event,"listed_date":date,
        "posted_or_broadcast_time":f"{posted} (official listing upload metadata, not a verified broadcast time).",
        "format":fmt,"inspection":"Official HTML listing and embedded video ID; no footage or caption review.",
        "disposition":"Repeated coverage or promotional footage; no new qualifying action established by listing."})
    tv["sources"].extend([url, "https://www.youtube.com/embed/"+vid])

archives = from_ref("retained-midnight","archive_registry")
for a in archives["archives"]:
    key = a["archive_id"]
    info = a["last_check"]
    info["checked_at"] = THROUGH
    if key == "trump_archive":
        vals = dict(zip(("total_items","truth_social_posts","speeches_transcripts"),(16781,13911,2182)))
        info.update(state="verified_changed", note="Primary monthly index: 16,781 items, 13,911 posts, 2,182 speeches/transcripts. No canonical imports.")
    elif key == "immigration_policy_tracking_project":
        vals = {"trump_actions_home":1870,"policy_actions_browse":1870}
        info.update(state="verified_changed", verification_pages=["https://immpolicytracking.org/","https://immpolicytracking.org/policies/"],
                    note="Both pages display 1,870. Preserve the homepage’s 2017–2021 label separately from the unfiltered browse metric; do not infer identical scope.")
    else:
        vals = {}
    for m in a["measurements"]:
        metric = m["metric_id"].split(".")[-1]
        if metric in vals and vals[metric] != m["value"]:
            m.update(value=vals[metric],observed_at=THROUGH,note=f"Primary project page directly displayed {vals[metric]:,} {m['as_reported_label']}. Existing scope and unit retained; no canonical import.")
release["external_archive_inspection"] = {"checked_at":CHECK,"checked_at_utc":THROUGH,
    "summary":"Four primary projects checked. Two Trump Archive measures and two separately scoped IPTP personal-policy measurements changed; no canonical imports.",
    "updated_archives":["trump_archive","immigration_policy_tracking_project"],"unchanged_archives":["undotrump"],
    "scope_reconciliation_archives":["record47"],"observed_changed_archives":["trump_archive","immigration_policy_tracking_project"],"access_gap_archives":[]}

feed = json.loads((TOP/"baseline/data/truth_social_seed.json").read_text())
meta = json.loads((TOP/"baseline/data/truth_social_feed_meta.json").read_text())
reviews = from_ref("retained-midnight","truth_social_reviews")
p = feed[0]
assert p["id"] == meta["latest_post_id"] == "117875578860643972"
initial = {"post_id":p["id"],"content_sha256":post_content_hash(p),"text_status":"pending","media_status":"not_applicable",
           "reviewer":None,"reviewed_at":None,"note":"Acquired as a research lead; not verification of claims."}
assert not any((r["post_id"],r["content_sha256"]) == (p["id"],initial["content_sha256"]) for r in reviews)
reviews.append({**initial,"text_status":"reviewed","reviewer":REVIEWER,"reviewed_at":THROUGH,"note":POST_NOTE,"revisions":[initial]})
release["truth_social_inspection"] = {"new_posts":1,"new_text_reviewed":1,"new_text_not_recorded":0,"new_media_reviewed":0,
    "new_media_pending":0,"new_media_unavailable":0,"counts":{"text_reviewed":1},
    **{k:meta[k] for k in ("checked_at_utc","checked_at_eastern","latest_post_id","latest_post_at_utc","latest_post_at_eastern")},"note":POST_NOTE}

notes=[]
developments=[]
for eid in release["new_entry_ids"]:
    e=by_id[eid]
    old = public.get(eid)
    fresh = UPDATES.get(eid)
    v = old_notes.get(eid, {})
    summary = fresh["summary"] if fresh else v["summary"]
    note = "Facts, significance, response and Maybe / Therefore reviewed separately. Cutoff does not establish future implementation." if fresh else v["note"]
    fields = sorted(f for f in set(e)|set(old or {}) if e.get(f) != (old or {}).get(f))
    notes.append({"entry_id":eid,"kind":"material_refresh" if old else "added","summary":summary,"note":note,
                  "previous_sha256":digest(canonical_bytes(old)) if old else None,"exact_changed_fields":fields,
                  "prior_version_history_rows":len((old or {}).get("version_history",[]))})
    d = old_developments.get(eid,{})
    kind = "published_development" if not fresh else ("material_refresh" if old else "added")
    developments.append({"change_id":f"{VERSION}:{eid}:{kind}","entry_id":eid,"kind":kind,"release_version":VERSION,
        "as_of_utc":THROUGH if fresh else d["as_of_utc"],"timestamp_precision":"second" if fresh else d["timestamp_precision"],
        "summary":summary,"note":note})
pn=f"editorial_change_notes/{VERSION}"
sha=write(pn,{"version":VERSION,"window":release["research_window"],"changes":notes})
state["developments"].extend({**d,"provenance_path":f"data/{pn}.json","provenance_sha256":sha} for d in developments)

write("current_entries", entries, True)
write("editorial_state",state, True)
write("source_ledger",ledger)
write("release",release)
write("archive_registry",archives)
write("research_queue",queue)
write("truth_social_reviews",reviews)
for n in ("truth_social_seed","truth_social_feed_meta"):
    path=Path(f"data/{n}.json")
    (ROOT/path).write_bytes((TOP/"baseline"/path).read_bytes())
print(f"Staged {VERSION}, cutoff {THROUGH}; existing public boundary unchanged until a validated release is deployed.")
