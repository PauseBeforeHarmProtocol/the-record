"""Consolidate reviewed December 31 evidence without claiming publication."""
import copy
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from noon_records import R, S

repo=Path('repo')
sys.path.insert(0,str(repo/'scripts'))
from editorial_state import append_entry_history, canonical_bytes, entry_content_hash, matching_review, post_content_hash

seen=sys.argv[1]
local=datetime.fromisoformat(seen.replace('Z','+00:00')).astimezone(ZoneInfo('America/Indiana/Indianapolis'))
checked=local.strftime('%Y-%m-%d %-I:%M %p %Z')
checked_secs=local.strftime('%Y-%m-%d %-I:%M:%S %p %Z')
version='10.319.0'
prior='10.318.0'
start='2026-12-31T05:06:24Z'
public_start='2026-12-26T05:14:40Z'
def load(rel, ref='retained-midnight'):
    return json.loads(subprocess.check_output(['git','-C','repo','show',f'{ref}:{rel}']))
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def put(rel, value, compact=False):
    p=repo/rel
    p.write_text(json.dumps(value,ensure_ascii=False,indent=None if compact else 2,separators=(',',':') if compact else None)+'\n',encoding='utf-8')
    return sha(p.read_bytes())
def extend(xs,x):
    if x not in xs: xs.append(x)

release=load('data/release.json')
assert release['version']==prior and release['research_window']['through_utc']==start
ledger=load('data/source_ledger.json')
entries=load('data/current_entries.json')
by_id={x['id']:x for x in entries}
base={x['id']:x for x in load('data/current_entries.json','main')}
state=load('data/editorial_state.json')
prior_notes={x['entry_id']:x for x in load(f'data/editorial_change_notes/{prior}.json')['changes']}
prior_devs={x['entry_id']:x for x in state['developments'] if x['release_version']==prior}
sid={}
digests={}
for label,(publisher,kind,date,url,file) in S.items():
    sid[label]=next((k for k,v in ledger.items() if v['url'].rstrip('/')==url.rstrip('/')),f'noon_20261231_{label}')
    digests[label]=sha((Path('evidence')/file).read_bytes())
    if sid[label] not in ledger:
        ledger[sid[label]]={'name':f'{publisher} — {kind}: {label.replace("_"," ")}', 'publisher':publisher,'type':kind,'date':date,'url':url}

added=[]
refreshed=[]
for eid,rec in R.items():
    if eid in by_id:
        old=by_id[eid]
        e=copy.deepcopy(old)
        e['version_history']=append_entry_history(old,seen,prior)
        review=matching_review(old,ledger,state)
        assert review and len(review['claims'])==len(e['facts']),eid
        claims=copy.deepcopy(review['claims'])
        for n,fact in rec.get('qualify',{}).items():
            e['facts'][n]=fact
            claims[n]['fact_sha256']=sha(fact.encode())
        entries[entries.index(old)]=e
        refreshed.append(eid)
    else:
        e={'id':eid,'scope':'national','date':rec['date'],'display_date':'December 30, 2026',
           'facts':[],'sources':[],'institutions':rec['institutions'],'tags':rec['tags'],
           'pack_filename':eid+'.zip','pack_path':f'artifacts/entries/{eid}.zip'}
        claims=[]
        entries.append(e)
        added.append(eid)
    by_id[eid]=e
    for fact,labels,locator,status in rec['facts']:
        claims.append({'fact_index':len(e['facts']),'fact_sha256':sha(fact.encode()),'relies_on_unnamed_sources':False,
          'supports':[{'source_id':sid[k],'locator':locator,'inspected_at':seen,'document_sha256':digests[k],
                       'origin_group':S[k][0],'evidence_status':status} for k in labels]})
        e['facts'].append(fact)
        for label in labels: extend(e['sources'],sid[label])
    for field in ('title','dek','significance','goalpost','maybe_therefore','evidence'):
        e[field]=rec[field]
    e.update(checked_at=checked,review_status='current-standard-reviewed')
    content_hash=entry_content_hash(e,ledger)
    review_notes={'significance':'Separately reviewed consequence and scope without claiming unmeasured outcomes.',
                  'goalpost':'Separately reviewed strongest relevant administration response against cited source records.',
                  'maybe_therefore':'Separately reviewed plausible alternative interpretation and evidence needed to test it.'}
    state['reviews'].append({'entry_id':eid,'review_id':f'{version}:{eid}:{content_hash[:12]}','content_sha256':content_hash,
        'reviewed_at':seen,'reviewer':{'name':'OpenAI Codex editorial maintenance','kind':'ai_assisted'},'claims':claims,
        'reasoning_review':[{'field':k,'text_sha256':sha(e[k].encode()),'review_note':v} for k,v in review_notes.items()],
        'unresolved_questions':[e['maybe_therefore'].split('Therefore ',1)[1]]})

for eid in added:
    extend(release['added_entry_ids'],eid)
    extend(release['new_entry_ids'],eid)
for eid in refreshed:
    if eid not in release['added_entry_ids']: extend(release['refreshed_entry_ids'],eid)
    extend(release['new_entry_ids'],eid)
release['run_changes']={'added_entry_ids':added,'refreshed_entry_ids':refreshed,
    'retained_entry_ids':[eid for eid in prior_devs if eid not in R]}
release['retained_stages'].append({'version':prior,'source_commit':'c4096e804920f6c4ddfd9591363f82b0369068cb',
    'research_through_utc':start,'reason':'Exact tree restored from sealed remote recovery bundle; 27 local gates passed. Not published.'})
release.update(version=version,checked_at=checked,release_iso=local.date().isoformat(),release_human=local.strftime('%B %-d, %Y'),
 window_ended_at=seen,week_start=(local.date()-timedelta(days=6)).isoformat(),week_end=local.date().isoformat())
release['week_label']=f"{release['week_start']} through {release['week_end']}"
release['research_window'].update(through_utc=seen,note=f'Fresh source review from retained 10.318.0 boundary {start}. The combined release starts at verified published {public_start}. Earlier December 29–30 notices and orders found now are selected catch-up, not new occurrence dates; the separate November 20–December 3 gap remains disclosed.')
release['editorial_notes']='Four source-bound developments. Selected catch-up documents the dated Cuba war-powers notice and year-end orders, not exhaustive review of earlier days. No new legacy correction or IN-6 record.'
release['legacy_quality']={'checked_at_utc':seen,'result':'no_material_change','summary':'Reviewed comparisons for the selected measures; existing source-health and legacy duplicate queues remain visible.'}
release['publication_transport_attempts']=[{'route':'Native Git','outcome':'Write dry run requires authentication; no mutation.'},{'route':'GitData','outcome':'Exact canonical JSON request exceeds 16 MiB preflight; candidate custody is not publication.'}]
changes=[]
for eid in release['new_entry_ids']:
    e=by_id[eid]; old=base.get(eid)
    if eid not in R:
        changes.append(prior_notes[eid]); continue
    changes.append({'entry_id':eid,'kind':'material_refresh' if old else 'added','summary':R[eid]['action'],
      'note':'Reviewed during the December 31 bounded run; prior action dates and any intervening history retained.',
      'previous_sha256':sha(canonical_bytes(old)) if old else None,
      'exact_changed_fields':sorted(k for k in set(e)|set(old or {}) if e.get(k)!=(old or {}).get(k)),
      'prior_version_history_rows':len((old or {}).get('version_history',[]))})
path=f'data/editorial_change_notes/{version}.json'
notes_sha=put(path,{'changes':changes,'version':version,'window':release['research_window']})
for note in changes:
    eid=note['entry_id']; kind=('added' if eid in added else 'material_refresh') if eid in R else prior_devs[eid]['kind']
    state['developments'].append({'change_id':f'{version}:{eid}:{kind}','entry_id':eid,'kind':kind,
       'release_version':version,'as_of_utc':seen if eid in R else prior_devs[eid]['as_of_utc'],'timestamp_precision':'second',
       'summary':note['summary'],'note':'New content-bound review in this run.' if eid in R else 'Inherited from earlier reviewed, unpublished candidate; original evidence window retained.',
       'provenance_path':path,'provenance_sha256':notes_sha})

queue=load('data/research_queue.json')
held=[
 ('ncpc-votes','Possible December 31 NCPC votes','The special meeting was scheduled and reported underway; no authenticated project-by-project final vote verified during this review. The schedule itself is not an approval.', ['https://www.ncpc.gov/docs/final_agendas/FinalAgenda_December312026.pdf','https://www.reuters.com/world/us/trumps-washington-makeover-faces-new-years-eve-showdown-2026-12-31/']),
 ('cuba-intel','Claims about nonpublic Cuba intelligence or a private next step','The consequential assessments in the Reuters analysis are attributed to unnamed sources. No second independent origin verifies the assessments or a new decision.', ['https://www.reuters.com/world/us/trumps-cuba-strikes-open-new-chapter-with-no-clear-endgame-2026-12-31/']),
 ('vehicles','Reported H.R. 8730 signature','AP and Reuters reported signing, but authoritative public disposition was not verified in this pass. Enrolled text alone is not proof of signature; retain for source follow-up.', ['https://www.govinfo.gov/app/details/BILLS-119hr8730enr','https://apnews.com/article/c5a9fdb08871ad61013e6ed2a78d191d']),
 ('chips','S. 6088 final disposition','GovInfo bill status continued to list December 21 presentment as latest. No authoritative signature, veto or enactment verified.', ['https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119s6088.xml']),
]
for key,title,reason,urls in held:
    release['rejected_candidates'].append({'title':title,'reason':reason,'source_urls':urls})
    queue.append({'candidate_id':f'candidate-2026-12-31-noon-{key}','title':title,'first_seen_at':seen,'timestamp_precision':'second',
     'status':'withheld','reason':reason,'provenance':urls,'canonical_id':None,'next_check_at':None,
     'recheck_trigger':'Look for the official docket, decision or published disposition, or a second independent origin.'})
put('data/research_queue.json',queue)

startup=Path('startup/data')
meta=json.loads((startup/'truth_social_feed_meta.json').read_text())
feed=json.loads((startup/'truth_social_seed.json').read_text())
pending=load('data/truth_social_reviews.json')
from update_truth_social_feed import pending_reviews
reviews=pending_reviews(feed,pending)
row=feed[0]
assert row['id']=='117881302998171390' and not row['content']
for i,p in enumerate(reviews):
    if p['post_id']==row['id'] and p['content_sha256']==post_content_hash(row):
        pending_row=copy.deepcopy(p)
        reviews[i]={**p,'text_status':'reviewed','media_status':'reviewed','reviewed_at':seen,'reviewer':'OpenAI Codex editorial maintenance',
         'note':'Captionless still visually reviewed: it depicts a person swinging a golf club. No authenticated capture time or underlying national action established.', 'revisions':[pending_row]}
        break
else: raise AssertionError('Missing new post inspection state')
for f in ['truth_social_feed_meta.json','truth_social_seed.json']:
    (repo/'data'/f).write_bytes((startup/f).read_bytes())
put('data/truth_social_reviews.json',reviews)
release['truth_social_inspection']={'new_posts':1,'new_text_reviewed':1,'new_text_not_recorded':0,'new_media_reviewed':1,'new_media_pending':0,
 'new_media_unavailable':0,'counts':{'text_reviewed':1,'media_reviewed':1},**{k:meta[k] for k in ('checked_at_utc','checked_at_eastern','latest_post_id','latest_post_at_utc','latest_post_at_eastern')},
 'note':'One new captionless golf photograph relative to retained 10.318.0. Visually inspected; no qualifying action or claim. Earlier inspection states remain preserved.'}

tv=release['trump_tv_monitoring']
tv.update(checked_at_utc=seen,checked_at_eastern=checked_secs,inspection_status='Official Trump TV, Live, Videos, Remarks, releases and linked player metadata reviewed. No verified footage or captions.',
 summary='No qualifying new item located in the material reviewed. Same embedded player and repeated Shield of the Americas, veterans signing and Cuba edited clips; no new action inferred from prior listings.',
 gaps=['No verified caption or playable footage review; no verified new channel costs, staffing, or oversight records in the materials reviewed. Last successful broadcast-content boundary remains unknown.'])
tv['inspected_items']=['Official Trump TV and Live page embeds identified A4gNgHfZ-v4','Dated Videos metadata and repeat items','Remarks, releases and presidential actions checked separately; not a full transcript feed']

registry=load('data/archive_registry.json')
values={'trump_archive.total_items':16789,'trump_archive.truth_social_posts':13915}
pages={'trump_archive':'https://trump-archive.com/archive','undotrump':'https://www.undotrump.com/','immigration_policy_tracking_project':'https://immpolicytracking.org/policies/','record47':'https://record47.org/'}
for a in registry['archives']:
    key=a['archive_id']
    a['check_history'].append(copy.deepcopy(a['last_check']))
    status='verified_changed' if key=='trump_archive' else 'access_gap_prior_measurement_retained'
    a['last_check']={'checked_at':seen,'state':status,'verification_pages':[pages[key]],
      'note':'Same scope: 16,789 total items, 13,915 Truth Social posts and 2,182 speeches/transcripts (unchanged).' if key=='trump_archive' else 'Primary project page rechecked; no new same-scope measurement was verified. Prior observation retained.'}
    for m in a['measurements']:
        if m['metric_id'] in values and m['value']!=values[m['metric_id']]:
            a['measurement_history'].append(copy.deepcopy(m))
            m.update(value=values[m['metric_id']],observed_at=seen,note='Observed at the primary index; scope, unit, and source retained; no canonical imports.')
put('data/archive_registry.json',registry)
release['external_archive_inspection']={'checked_at':checked,'checked_at_utc':seen,'summary':'All four primary project pages checked. Two equivalent Trump Archive index metrics refreshed; others preserved. No canonical imports.',
 'updated_archives':['trump_archive'],'unchanged_archives':[],'scope_reconciliation_archives':[],'observed_changed_archives':['trump_archive'],
 'access_gap_archives':['undotrump','immigration_policy_tracking_project','record47']}
put('data/current_entries.json',entries,True)
put('data/source_ledger.json',ledger)
put('data/editorial_state.json',state,True)
put('data/release.json',release)
print(version,seen,added,refreshed)
