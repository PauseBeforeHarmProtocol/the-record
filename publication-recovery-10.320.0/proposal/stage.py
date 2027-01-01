"""Consolidate January 1 review without claiming publication."""
import copy
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from jan_records import R, S

repo=Path('repo')
sys.path.insert(0,str(repo/'scripts'))
from editorial_state import append_entry_history, canonical_bytes, entry_content_hash, matching_review, post_content_hash

seen=sys.argv[1]
local=datetime.fromisoformat(seen.replace('Z','+00:00')).astimezone(ZoneInfo('America/Indiana/Indianapolis'))
checked=local.strftime('%Y-%m-%d %-I:%M %p %Z')
checked_secs=local.strftime('%Y-%m-%d %-I:%M:%S %p %Z')
version='10.320.0'
prior='10.319.0'
start='2026-12-31T17:02:19Z'
public_start='2026-12-26T05:14:40Z'
def load(rel, ref='retained-noon'):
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
    sid[label]=next((k for k,v in ledger.items() if v['url'].rstrip('/')==url.rstrip('/')),f'jan01_2027_{label}')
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
        e={'id':eid,'scope':'national','date':rec['date'],'display_date':datetime.fromisoformat(rec['date']).strftime('%B %-d, %Y'),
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
release['retained_stages'].append({'version':prior,'source_commit':'9424d4e09f13e9f87b850052673808a90469ff00',
    'research_through_utc':start,'reason':'Exact tree restored from sealed remote recovery bundle; 27 local gates passed. Not published.'})
release.update(version=version,checked_at=checked,release_iso=local.date().isoformat(),release_human=local.strftime('%B %-d, %Y'),
 window_ended_at=seen,week_start=(local.date()-timedelta(days=6)).isoformat(),week_end=local.date().isoformat())
release['week_label']=f"{release['week_start']} through {release['week_end']}"
release['research_window'].update(through_utc=seen,note=f'Fresh source review from retained 10.319.0 boundary {start}. The combined release starts at verified published {public_start}. Dated year-end actions and dispositions do not close the separate November 20–December 3 gap.')
release['editorial_notes']='Six source-bound developments: four additions and two stable-record updates. The H.R. 8730 signature lead was resolved by the dated White House notice. No new legacy correction or IN-6 record. The November 20–December 3 gap remains disclosed.'
release['legacy_quality']={'checked_at_utc':seen,'result':'no_material_change','summary':'Reviewed comparisons for the selected measures; existing source-health and legacy duplicate queues remain visible.'}
release['publication_transport_attempts']=[{'route':'Native Git','outcome':'Write dry run requires authentication; no mutation.'},{'route':'GitData','outcome':'Exact canonical JSON request exceeds 16 MiB preflight; candidate custody is not publication.'}]
changes=[]
for eid in release['new_entry_ids']:
    e=by_id[eid]; old=base.get(eid)
    if eid not in R:
        changes.append(prior_notes[eid]); continue
    changes.append({'entry_id':eid,'kind':'material_refresh' if old else 'added','summary':R[eid]['action'],
      'note':'Reviewed during the January 1 bounded run; prior action dates and any intervening history retained.',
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
for q in queue:
    if q['candidate_id']=='candidate-2026-12-31-noon-vehicles':
        q.setdefault('revisions',[])
        previous={k:copy.deepcopy(v) for k,v in q.items() if k!='revisions'}
        q['revisions'].append(previous)
        q.update(status='pending',canonical_id='NAT-2026-12-30-007',reason='Evidence gap resolved by December 31 White House signing notice; proposed canonical entry, not published.',
                 recheck_trigger='Await publication acceptance; recheck implementing regulations separately.')
release['rejected_candidates']=[x for x in release['rejected_candidates'] if x['title']!='Reported H.R. 8730 signature' and x['title']!='Possible December 31 NCPC votes']
for q in queue:
    if q['candidate_id']=='candidate-2026-12-31-noon-ncpc-votes':
        previous={k:copy.deepcopy(v) for k,v in q.items() if k!='revisions'}
        q.setdefault('revisions',[]).append(previous)
        q.update(status='pending',reason='Golf and promenade votes resolved in the candidate through two independent accounts; formal decision text and the other agenda items remain to be checked.',
                 recheck_trigger='Locate project-by-project adopted action records and separate construction authority.')
held=[
 ('ncpc-tidal','Tidal Basin and Eisenhower votes / Garden of Heroes scope','The available reports describe the Tidal Basin vote differently, especially whether the garden was in the plan. Retrieve adopted item-level decisions before attributing a specific project approval.', ['https://www.ncpc.gov/docs/final_agendas/FinalAgenda_December312026.pdf','https://apnews.com/article/983b58e2c0804322a55a67d811a949cb']),
 ('truth-casualties','Truth Social comparative military casualty chart','The posted graphic does not disclose consistent casualty definitions or comparable date windows; the president’s assertion is not independently verified in this review.', ['https://truthsocial.com/@realDonaldTrump/117882536901441330']),
 ('truth-media','Captionless evening Truth Social video','Video content and audio were not verified; no underlying action can be established using the attachment metadata alone.', ['https://truthsocial.com/@realDonaldTrump/117884249988458670']),
 ('other-signings','Other year-end bills in the White House signing notice','The notice establishes signing. The NASA and water-resources authorizations still need an enrolled-text scope and stable-record duplicate check before writing additional entries.', ['https://www.whitehouse.gov/briefings-statements/2026/12/president-trump-signed-7-congressional-bills-into-law/']),
 ('other-proclamations','Separate automotive onshoring incentive and AGOA proclamation','Original White House text located. Separate rules, implementation dates, applicable country/product scope, and appropriate independent sources still need review; not combined with the Canadian duty increase.', ['https://www.whitehouse.gov/presidential-actions/2026/12/further-strengthening-american-automotive-manufacturing-and-adjusting-imports-of-automobiles-and-automobile-parts-into-the-united-states/','https://www.whitehouse.gov/presidential-actions/2026/12/to-take-certain-actions-under-the-african-growth-and-opportunity-act-and-for-other-purposes/']),
]
for key,title,reason,urls in held:
    release['rejected_candidates'].append({'title':title,'reason':reason,'source_urls':urls})
    queue.append({'candidate_id':f'candidate-2027-01-01-{key}','title':title,'first_seen_at':seen,'timestamp_precision':'second',
     'status':'withheld','reason':reason,'provenance':urls,'canonical_id':None,'next_check_at':None,
     'recheck_trigger':'Look for the official docket, decision or published disposition, or a second independent origin.'})
put('data/research_queue.json',queue)

startup=Path('startup/data')
meta=json.loads((startup/'truth_social_feed_meta.json').read_text())
feed=json.loads((startup/'truth_social_seed.json').read_text())
pending=load('data/truth_social_reviews.json')
from update_truth_social_feed import pending_reviews
reviews=pending_reviews(feed,pending)
posts={
 '117882336072961049':('reviewed','Reviewed posted military deaths graphic; figures and comparison scope not verified.'),
 '117882337545287492':('reviewed','Reviewed a screenshot of commentary about past U.S. military operations. Not independent evidence of a current action.'),
 '117882535897213269':('reviewed','Reviewed photograph of Trump walking indoors. No new government action identified.'),
 '117882536901441330':('reviewed','Reviewed repeated military deaths graphic and the attached post disputing media reporting. No independent validation of the casualty comparison.'),
 '117882955905792965':('not_applicable','Reviewed text; independently checked the announced dual EPA / U.N. role.'),
 '117883591863130778':('not_applicable','Reviewed text; checked the independently published memorandum and reporting.'),
 '117884249988458670':('unavailable','Captionless video attachment; audiovisual content was not verified. Kept raw and queued for source follow-up.'),
}
rows={row['id']:row for row in feed if row['id'] in posts}
assert len(rows)==7
matched=set()
for i,p in enumerate(reviews):
    pid=p['post_id']
    if pid in rows and p['content_sha256']==post_content_hash(rows[pid]):
        pending_row=copy.deepcopy(p)
        media,note=posts[pid]
        reviews[i]={**p,'text_status':'reviewed','media_status':media,'reviewed_at':seen,'reviewer':'OpenAI Codex editorial maintenance',
         'note':note,'revisions':[pending_row]}
        matched.add(pid)
assert matched==set(posts)
for f in ['truth_social_feed_meta.json','truth_social_seed.json']:
    (repo/'data'/f).write_bytes((startup/f).read_bytes())
put('data/truth_social_reviews.json',reviews)
release['truth_social_inspection']={'new_posts':7,'new_text_reviewed':7,'new_text_not_recorded':0,'new_media_reviewed':4,'new_media_pending':0,
 'new_media_unavailable':1,'counts':{'text_reviewed':7,'media_reviewed':4,'media_unavailable':1},**{k:meta[k] for k in ('checked_at_utc','checked_at_eastern','latest_post_id','latest_post_at_utc','latest_post_at_eastern')},
 'note':'Seven new posts relative to retained 10.319.0. Four stills inspected, one video content not verified. The underlying Cuba memorandum and U.N. assignment were separately corroborated; other posts remain in the feed.'}

tv=release['trump_tv_monitoring']
tv.update(checked_at_utc=seen,checked_at_eastern=checked_secs,inspection_status='Official Trump TV, Live, Videos, Remarks, releases and linked player metadata reviewed. No verified footage or captions.',
 summary='No qualifying new item located in the material reviewed. Same embedded player; newly observed year-in-review edited listing and repeated Shield of the Americas, veterans signing and Cuba edited clips. No new action inferred from the listings.',
 gaps=['No verified caption or playable footage review; no verified new channel costs, staffing, or oversight records in the materials reviewed. Last successful broadcast-content boundary remains unknown.'])
tv['inspected_items']=['Official Trump TV and Live page embeds identified A4gNgHfZ-v4','Dated Videos metadata and repeat items','Remarks, releases and presidential actions checked separately; not a full transcript feed']
tv['items'].append({'title':'2026 Year in Review','url':'https://www.whitehouse.gov/videos/2026-year-in-review/','video_id':'9a-pyUII-Xs','event_date':None,
 'listed_date':'2026-12-31','posted_or_broadcast_time':'2026-12-31 8:49:23 a.m. EST (official library upload metadata, not verified airtime)',
 'format':'Edited year-in-review listing, 2:55; original events not dated','inspection':'Official listing and embed metadata only. No footage or transcript verified.',
 'disposition':'No qualifying new item identified from the metadata.'})

registry=load('data/archive_registry.json')
values={'trump_archive.total_items':16803,'trump_archive.truth_social_posts':13923,'trump_archive.speeches_transcripts':2185}
pages={'trump_archive':'https://trump-archive.com/archive','undotrump':'https://www.undotrump.com/','immigration_policy_tracking_project':'https://immpolicytracking.org/policies/','record47':'https://record47.org/'}
for a in registry['archives']:
    key=a['archive_id']
    a['check_history'].append(copy.deepcopy(a['last_check']))
    status='verified_changed' if key=='trump_archive' else ('access_gap_prior_measurement_retained' if key=='record47' else 'verified_unchanged')
    a['last_check']={'checked_at':seen,'state':status,'verification_pages':[pages[key]],
      'note':{'trump_archive':'Same scope: 16,803 total items, 13,923 Truth Social posts, and 2,185 speeches/transcripts.',
              'undotrump':'Direct heading still displays 1,264 actions; prior scopes retained.',
              'immigration_policy_tracking_project':'Policy browse page still displays 1,870 actions.',
              'record47':'Primary page checked. No fresh equivalent measurement verified.'}[key]}
    for m in a['measurements']:
        if m['metric_id'] in values and m['value']!=values[m['metric_id']]:
            a['measurement_history'].append(copy.deepcopy(m))
            m.update(value=values[m['metric_id']],observed_at=seen,note='Observed at the primary index; scope, unit, and source retained; no canonical imports.')
put('data/archive_registry.json',registry)
release['external_archive_inspection']={'checked_at':checked,'checked_at_utc':seen,'summary':'All four primary project pages checked. Three equivalent Trump Archive metrics refreshed; no canonical imports.',
 'updated_archives':['trump_archive'],'unchanged_archives':['undotrump','immigration_policy_tracking_project'],'scope_reconciliation_archives':[],'observed_changed_archives':['trump_archive'],
 'access_gap_archives':['record47']}
put('data/current_entries.json',entries,True)
put('data/source_ledger.json',ledger)
put('data/editorial_state.json',state,True)
put('data/release.json',release)
print(version,seen,added,refreshed)
