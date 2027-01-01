"""Consolidate January 1 noon review without claiming publication."""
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
version='10.321.0'
prior='10.320.0'
start='2027-01-01T05:06:25Z'
public_start='2026-12-26T05:14:40Z'
def load(rel, ref='retained-jan'):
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
    sid[label]=next((k for k,v in ledger.items() if v['url'].rstrip('/')==url.rstrip('/')),f'jan01_noon_2027_{label}')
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
release['retained_stages'].append({'version':prior,'source_commit':'6727020afbc3ad957bb1b98b3bf073643cbf8fb9',
    'research_through_utc':start,'reason':'Exact tree restored from sealed remote recovery bundle; 27 local gates passed. Not published.'})
release.update(version=version,checked_at=checked,release_iso=local.date().isoformat(),release_human=local.strftime('%B %-d, %Y'),
 window_ended_at=seen,week_start=(local.date()-timedelta(days=6)).isoformat(),week_end=local.date().isoformat())
release['week_label']=f"{release['week_start']} through {release['week_end']}"
release['research_window'].update(through_utc=seen,note=f'Fresh source review from retained {prior} boundary {start}. The combined release starts at verified published {public_start}. The NASA and water-resource signings are expressly dated year-end catch-up; these do not close the separate November 20–December 3 gap.')
release['editorial_notes']='Five source-bound developments: tariff effectiveness (refined copper and AGOA), independent reporting on the intelligence letter about Cuba, and two December 30 authorization signings reviewed in selected catch-up. The White House and a committee attribute different signature dates to H.R. 11424; both confirm signing, and the dated White House notice supplies the recorded date. No new IN-6 record or legacy correction. The November 20–December 3 gap remains disclosed.'
release['legacy_quality']={'checked_at_utc':seen,'result':'no_material_change','summary':'Reviewed the three automated same-date heading pairs (LEG-004656/004657, LEG-004685/004687, LEG-004713/004714). Their canonical summaries describe different cases; no duplicate merged. The existing source-health and duplicate queues remain visible, with no unsupported historical edit.'}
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
release['rejected_candidates']=[x for x in release['rejected_candidates'] if x['title'] not in {
    'Other year-end bills in the White House signing notice','Separate automotive onshoring incentive and AGOA proclamation'}]
for q in queue:
    if q['candidate_id'] in {'candidate-2027-01-01-other-signings','candidate-2027-01-01-other-proclamations'}:
        previous={k:copy.deepcopy(v) for k,v in q.items() if k!='revisions'}
        q.setdefault('revisions',[]).append(previous)
        if q['candidate_id'].endswith('other-signings'):
            q.update(status='pending',reason='NASA and water resources scopes reviewed against the enrolled texts; proposed entries NAT-2026-12-30-008 and NAT-2026-12-30-009, not published.',
                     recheck_trigger='Await publication acceptance; monitor implementation as separate evidence.')
        else:
            q.update(reason='AGOA effectiveness independently corroborated for existing record NAT-2026-11-02-002; still withholding the separate automotive onshoring incentive pending an independent scope review.',
                     recheck_trigger='Obtain independent coverage that addresses the onshoring incentive itself, not only the separate Canadian tariff.')
    if q['candidate_id']=='candidate-2026-12-31-noon-chips':
        q.setdefault('revisions',[]).append({k:copy.deepcopy(v) for k,v in q.items() if k!='revisions'})
        q['reason']='GovInfo still lists December 21 presentment. January 1 Reuters coverage is expressly conditional and does not verify a veto, signature or enactment without signature.'
        extend(q['provenance'],'https://www.reuters.com/legal/government/us-chip-curbs-china-set-become-law-risking-renewed-trade-tensions-2027-01-01/')
for rejected in release['rejected_candidates']:
    if rejected['title']=='S. 6088 final disposition':
        rejected['reason']='GovInfo still lists December 21 presentment; January 1 Reuters coverage describes a possible later outcome, not authoritative final disposition.'
        extend(rejected['source_urls'],'https://www.reuters.com/legal/government/us-chip-curbs-china-set-become-law-risking-renewed-trade-tensions-2027-01-01/')
held=[
 ('other-proclamations','Separate automotive onshoring incentive','Primary proclamation and fact sheet inspected; independent coverage located for the different Canadian auto duty is not corroboration of the expansion-plan measure or company-level implementation.', ['https://www.whitehouse.gov/presidential-actions/2026/12/further-strengthening-american-automotive-manufacturing-and-adjusting-imports-of-automobiles-and-automobile-parts-into-the-united-states/']),
 ('truth-newyear','January 1 Truth Social greeting and claims','Text-only greeting with unsupported general assertions, not a documented new underlying action.', ['https://truthsocial.com/@realDonaldTrump/117887045851457218']),
 ('medicaid-enforcement','Medicaid work rules: state enforcement and medical-frailty effects','January 1 implementation deadline and optional hold-harmless pathway are already recorded. Coverage reviewed does not verify specific new CMS approvals or establish nationwide denials or disenrollments.', ['https://www.cms.gov/newsroom/fact-sheets/medicaid-community-engagement-requirement-certain-individuals-interim-final-rule-comment-period-cms','https://www.axios.com/2027/01/01/medicaid-work-rules-illness-stress-test']),
 ('cuba-missiles','Separate claim about intelligence on Cuban missiles','Independent reporting about the signed drone-program letter does not corroborate the different anonymous-sourced claim about what U.S. intelligence had concluded on missiles. No new verified independent primary record on that point.', ['https://www.reuters.com/business/aerospace-defense/us-intelligence-has-not-found-that-cuba-is-developing-missiles-cited-by-trump-2026-12-31/']),
]
for key,title,reason,urls in held:
    release['rejected_candidates'].append({'title':title,'reason':reason,'source_urls':urls})
    if not any(q['candidate_id']==f'candidate-2027-01-01-{key}' for q in queue):
        queue.append({'candidate_id':f'candidate-2027-01-01-{key}','title':title,'first_seen_at':seen,'timestamp_precision':'second',
         'status':'withheld','reason':reason,'provenance':urls,'canonical_id':None,'next_check_at':None,
         'recheck_trigger':'Revisit only upon a distinct independently documented action.'})
put('data/research_queue.json',queue)

startup=Path('startup/data')
meta=json.loads((startup/'truth_social_feed_meta.json').read_text())
feed=json.loads((startup/'truth_social_seed.json').read_text())
pending=load('data/truth_social_reviews.json')
from update_truth_social_feed import pending_reviews
reviews=pending_reviews(feed,pending)
posts={'117887045851457218':('not_applicable','Text-only New Year greeting and general claims; no new qualifying action verified.')}
rows={row['id']:row for row in feed if row['id'] in posts}
assert len(rows)==1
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
release['truth_social_inspection']={'new_posts':1,'new_text_reviewed':1,'new_text_not_recorded':0,'new_media_reviewed':0,'new_media_pending':0,
 'new_media_unavailable':0,'counts':{'text_reviewed':1,'media_reviewed':0,'media_unavailable':0},**{k:meta[k] for k in ('checked_at_utc','checked_at_eastern','latest_post_id','latest_post_at_utc','latest_post_at_eastern')},
 'note':'One new post relative to retained 10.320.0: text-only New Year greeting and general assertions. No underlying action independently established. The separate fallback retains the raw post.'}

tv=release['trump_tv_monitoring']
tv.update(checked_at_utc=seen,checked_at_eastern=checked_secs,inspection_status='Official Trump TV, Live, Videos, Remarks, releases and the linked YouTube player metadata inspected. No verified footage or captions.',
 summary='No qualifying new item located in the material reviewed. Same embedded player; a newly posted New Year’s Eve clip is cataloged separately from repeat year-in-review and Shield of the Americas footage listings. No new action inferred from a replay.',
 gaps=['No verified captions or playback review; no verified new channel costs, contracts, staffing, distribution or oversight in the material reviewed. Last successful broadcast-content boundary stays unchanged.'])
tv['inspected_items']=['Trump TV and Live: official embed A4gNgHfZ-v4; linked YouTube page title The Essentials Station, player metadata labeled live (no playback verified)','Dated Videos: New Year’s Eve clip and repeat listings for Year in Review and Shield of the Americas','Remarks and releases: no matching new transcript retrieved; listing is not a comprehensive transcript feed']
tv['items'].append({'title':'President Trump Attends a New Year’s Eve Celebration','url':'https://www.whitehouse.gov/videos/president-trump-attends-a-new-years-eve-celebration/','video_id':'sgWqsvuknOc','event_date':None,
 'listed_date':'2027-01-01','posted_or_broadcast_time':'2027-01-01 7:33:39 a.m. EST (official library posting time, not independently verified broadcast time)',
 'format':'Posted 4:37 clip; title refers to New Year’s Eve but original event timing was not independently verified.','inspection':'Official listing and embed metadata only. No footage or transcript verified.',
 'disposition':'No qualifying new item identified from the metadata.'})

registry=load('data/archive_registry.json')
values={'trump_archive.total_items':16805,'trump_archive.truth_social_posts':13924,'trump_archive.speeches_transcripts':2186}
pages={'trump_archive':'https://trump-archive.com/archive','undotrump':'https://www.undotrump.com/','immigration_policy_tracking_project':'https://immpolicytracking.org/policies/','record47':'https://record47.org/'}
for a in registry['archives']:
    key=a['archive_id']
    a['check_history'].append(copy.deepcopy(a['last_check']))
    status='verified_changed' if key=='trump_archive' else ('access_gap_prior_measurement_retained' if key=='record47' else 'verified_unchanged')
    a['last_check']={'checked_at':seen,'state':status,'verification_pages':[pages[key]],
      'note':{'trump_archive':'Same scopes: 16,805 total indexed items, 13,924 Truth Social posts, and 2,186 speeches/transcripts.',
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
