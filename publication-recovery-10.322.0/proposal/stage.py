"""Consolidate January 2 review without claiming publication."""
import copy
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from jan2_records import R, S

repo=Path('repo')
sys.path.insert(0,str(repo/'scripts'))
from editorial_state import append_entry_history, canonical_bytes, entry_content_hash, matching_review, post_content_hash

seen=sys.argv[1]
local=datetime.fromisoformat(seen.replace('Z','+00:00')).astimezone(ZoneInfo('America/Indiana/Indianapolis'))
checked=local.strftime('%Y-%m-%d %-I:%M %p %Z')
checked_secs=local.strftime('%Y-%m-%d %-I:%M:%S %p %Z')
version='10.322.0'
prior='10.321.0'
start='2027-01-01T17:11:51Z'
public_start='2026-12-26T05:14:40Z'
def load(rel, ref='retained-jan2'):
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
    sid[label]=next((k for k,v in ledger.items() if v['url'].rstrip('/')==url.rstrip('/')),f'jan02_2027_{label}')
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
release['retained_stages'].append({'version':prior,'source_commit':'0751f5efc9ef24dc294aacc6214f282e47b086f9',
    'research_through_utc':start,'reason':'Exact tree recovered from immutable remote bundle. Twenty-four gates passed; the credential scan timed out. Not published.'})
release.update(version=version,checked_at=checked,release_iso=local.date().isoformat(),release_human=local.strftime('%B %-d, %Y'),
 window_ended_at=seen,week_start=(local.date()-timedelta(days=6)).isoformat(),week_end=local.date().isoformat())
release['week_label']=f"{release['week_start']} through {release['week_end']}"
release['research_window'].update(through_utc=seen,note=f'Fresh bounded review of national developments from retained {prior} source boundary {start}. The combined release starts at verified published {public_start}; previous selected catch-up dates remain separate and do not close the November 20–December 3 gap.')
release['editorial_notes']='Three qualifying updates: independently corroborated renewed U.S.–Israeli strikes, a proposed House rules package for separate Iran and Cuba war-powers measures, and distinct state phases of federal Medicaid work requirements. No enactment of the proposed rules, verified casualty totals, or inferred nationwide Medicaid coverage losses. No historical or IN-6 editorial change.'
release['legacy_quality']={'checked_at_utc':seen,'result':'no_material_change','summary':'Inspected canonical source-health and duplicate-candidate outputs; no change to the unresolved queue or the prior three same-heading pair dispositions. No historical entry or revision was changed.'}
release['publication_transport_attempts']=[{'route':'Native Git','outcome':'Write dry run requires authentication; no mutation.'},{'route':'GitData','outcome':'Exact canonical JSON request exceeds 16 MiB preflight; candidate custody is not publication.'}]
changes=[]
for eid in release['new_entry_ids']:
    e=by_id[eid]; old=base.get(eid)
    if eid not in R:
        changes.append(prior_notes[eid]); continue
    changes.append({'entry_id':eid,'kind':'material_refresh' if old else 'added','summary':R[eid]['action'],
      'note':'Reviewed during the January 2 bounded run; prior action dates and intervening history retained.',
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
    if q['candidate_id']=='candidate-2027-01-01-medicaid-enforcement':
        previous={k:copy.deepcopy(v) for k,v in q.items() if k!='revisions'}
        q.setdefault('revisions',[]).append(previous)
        q.update(reason='West Virginia and Virginia primary notices support their distinct implementation schedules in proposed stable record NAT-2026-11-13-012. National or other state enrollment and medical-frailty effects remain unverified.',
                 recheck_trigger='Look for state-specific condition checks and measured enrollment changes.')
        for label in ('wv_medicaid_state','va_medicaid_state'): extend(q['provenance'],S[label][3])
    if q['candidate_id']=='candidate-2026-12-31-noon-chips':
        q.setdefault('revisions',[]).append({k:copy.deepcopy(v) for k,v in q.items() if k!='revisions'})
        q['reason']='Congress.gov and GovInfo still listed December 21 presentment at inspection. One later outlet reported enactment, but the official record or authoritative public-law text was not yet verified.'
        extend(q['provenance'],'https://www.congress.gov/bill/119th-congress/senate-bill/6088/all-actions')
for rejected in release['rejected_candidates']:
    if rejected['title']=='S. 6088 final disposition':
        rejected['reason']='Official actions still listed December 21 presentment; later reporting did not resolve the missing official disposition.'
        extend(rejected['source_urls'],'https://www.congress.gov/bill/119th-congress/senate-bill/6088/all-actions')
    if rejected['title']=='Medicaid work rules: state enforcement and medical-frailty effects':
        rejected['reason']='Separate Virginia and West Virginia implementation dates documented in the proposed stable record; withholding nationwide or medical-frailty effects until verified.'
held=[
 ('furniture','Actual January 1 tariff rates on covered furniture, cabinets and vanities','The original proclamation and some trade reporting schedule higher January 1 rates, but a separate report reads the current USITC tariff table as unchanged. Withhold operative tariff rates until the apparent conflict is resolved with authoritative tariff treatment or customs instructions.', ['https://www.govinfo.gov/content/pkg/CFR-2026-title3-vol1/xhtml/CFR-2026-title3-vol1-proc11000.html','https://www.carmnet.com/carmichael-compass-issue-26-055-december-17-2026/','https://tariffsimple.com/furniture-tariffs/']),
 ('iran-claims','Iran strike outcome and specific threat/casualty claims','The operation is independently corroborated; the underlying threat claims, casualty numbers, and declared success are not. A January 2 press conference was announced, not yet observed.', ['https://bnonews.com/whpool/9mRhNTfH','https://truthsocial.com/@realDonaldTrump/117889632457081462']),
 ('truth-media','Truth Social captionless January 1 video','Sampled silent frames show an address; original date, audio, transcript and policy content not verified. The other post’s oil graphic was inspected but is not an authoritative reserves or trade record.', ['https://truthsocial.com/@realDonaldTrump/117888015452800530','https://truthsocial.com/@realDonaldTrump/117888492347828514']),
]
for key,title,reason,urls in held:
    release['rejected_candidates'].append({'title':title,'reason':reason,'source_urls':urls})
    if not any(q['candidate_id']==f'candidate-2027-01-02-{key}' for q in queue):
        queue.append({'candidate_id':f'candidate-2027-01-02-{key}','title':title,'first_seen_at':seen,'timestamp_precision':'second',
         'status':'withheld','reason':reason,'provenance':urls,'canonical_id':None,'next_check_at':None,
         'recheck_trigger':'Revisit only upon a distinct independently documented action.'})
put('data/research_queue.json',queue)

startup=Path('startup/data')
meta=json.loads((startup/'truth_social_feed_meta.json').read_text())
feed=json.loads((startup/'truth_social_seed.json').read_text())
pending=load('data/truth_social_reviews.json')
from update_truth_social_feed import pending_reviews
reviews=pending_reviews(feed,pending)
posts={
 '117889632457081462':('not_applicable','Text reviewed: January 2 press conference announced, not held at review; nothing inferred about what presenters will substantiate.'),
 '117889134011222781':('not_applicable','Text reviewed; separate reporting corroborates that the operation occurred, not the president’s threat, casualty or effectiveness claims.'),
 '117888492347828514':('reviewed','Inspected the oil-reserves graphic itself. It attributes its translation to an AI tool and does not establish the stated reserve estimates, any trade bloc or a new action.'),
 '117888015452800530':('unavailable','Text absent; sampled silent frames show Trump speaking. No audio/captions, original date or claim reviewed. Recheck when a verified transcript or matching official clip is located.'),
}
rows={row['id']:row for row in feed if row['id'] in posts}
assert len(rows)==4
matched=set()
for i,p in enumerate(reviews):
    pid=p['post_id']
    if pid in rows and p['content_sha256']==post_content_hash(rows[pid]):
        pending_row=copy.deepcopy(p)
        media,note=posts[pid]
        reviews[i]={**p,'text_status':'reviewed' if pid!='117888015452800530' else p['text_status'],'media_status':media,'reviewed_at':seen,'reviewer':'OpenAI Codex editorial maintenance',
         'note':note,'revisions':[pending_row]}
        matched.add(pid)
assert matched==set(posts)
for f in ['truth_social_feed_meta.json','truth_social_seed.json']:
    (repo/'data'/f).write_bytes((startup/f).read_bytes())
put('data/truth_social_reviews.json',reviews)
release['truth_social_inspection']={'new_posts':4,'new_text_reviewed':3,'new_text_not_recorded':0,'new_media_reviewed':1,'new_media_pending':0,
 'new_media_unavailable':1,'counts':{'text_reviewed':3,'text_not_present':1,'media_reviewed':1,'media_unavailable':1},**{k:meta[k] for k in ('checked_at_utc','checked_at_eastern','latest_post_id','latest_post_at_utc','latest_post_at_eastern')},
 'note':'Four posts newer than retained 10.321.0; three text bodies, one image, and silent video frames inspected. Video speech remains unavailable. January 1 U.S. action independently corroborated; statement claims were not adopted as proof. The separate fallback retains the raw posts.'}

tv=release['trump_tv_monitoring']
tv.update(checked_at_utc=seen,checked_at_eastern=checked_secs,inspection_status='Official Trump TV, Live, Videos, Remarks, releases and linked YouTube player metadata inspected. No verified Trump TV footage or captions.',
 summary='No qualifying new item located in the material reviewed. The player and three featured listings match the prior check, including the New Year’s Eve clip already cataloged. The White House press-pool Iran statement was independently evaluated as a separate primary lead, not attributed to Trump TV.',
 gaps=['No verified Trump TV playback or captions; no new channel-cost, staffing, contracts or oversight findings in material reviewed. Last successful broadcast-content boundary stays unchanged.'])
tv['inspected_items']=['Trump TV and Live: unchanged official embed A4gNgHfZ-v4, player metadata flagged live; no playback verification','Dated Videos and sgWqsvuknOc clip page: same January 1 7:33:39 a.m. EST posting metadata, not airtime; repeated Year in Review and Shield of the Americas listings','Remarks and releases checked, no matching Trump TV transcript retrieved; separate official press-pool statement and future briefing lead are not Trump TV airtime evidence']
extend(tv['sources'],'https://www.whitehouse.gov/briefings-statements/')

registry=load('data/archive_registry.json')
values={'trump_archive.total_items':16809,'trump_archive.truth_social_posts':13928}
pages={'trump_archive':'https://trump-archive.com/archive','undotrump':'https://www.undotrump.com/','immigration_policy_tracking_project':'https://immpolicytracking.org/policies/','record47':'https://record47.org/'}
for a in registry['archives']:
    key=a['archive_id']
    a['check_history'].append(copy.deepcopy(a['last_check']))
    status='verified_changed' if key=='trump_archive' else ('access_gap_prior_measurement_retained' if key=='record47' else 'verified_unchanged')
    a['last_check']={'checked_at':seen,'state':status,'verification_pages':[pages[key]],
      'note':{'trump_archive':'Same scopes observed: 16,809 total indexed items, 13,928 Truth Social posts, and unchanged 2,186 speeches/transcripts.',
              'undotrump':'Direct heading still displays 1,264 actions; prior scopes retained.',
              'immigration_policy_tracking_project':'Policy browse page still displays 1,870 actions.',
              'record47':'Primary page checked. No fresh equivalent measurement verified.'}[key]}
    for m in a['measurements']:
        if m['metric_id'] in values and m['value']!=values[m['metric_id']]:
            a['measurement_history'].append(copy.deepcopy(m))
            m.update(value=values[m['metric_id']],observed_at=seen,note='Observed at the primary index; scope, unit, and source retained; no canonical imports.')
put('data/archive_registry.json',registry)
release['external_archive_inspection']={'checked_at':checked,'checked_at_utc':seen,'summary':'All four primary project pages checked. Two equivalent Trump Archive metrics refreshed; no canonical imports.',
 'updated_archives':['trump_archive'],'unchanged_archives':['undotrump','immigration_policy_tracking_project'],'scope_reconciliation_archives':[],'observed_changed_archives':['trump_archive'],
 'access_gap_archives':['record47']}
put('data/current_entries.json',entries,True)
put('data/source_ledger.json',ledger)
put('data/editorial_state.json',state,True)
put('data/release.json',release)
print(version,seen,added,refreshed)
