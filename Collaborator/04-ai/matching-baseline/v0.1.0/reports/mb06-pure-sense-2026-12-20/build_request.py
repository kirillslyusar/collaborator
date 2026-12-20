"""Reproduce the scoped real request from D52 CSVs and the manual review manifest.
This script does not authenticate evidence or make new QA decisions."""
import csv, json, hashlib, sys
from pathlib import Path
here=Path(__file__).resolve().parent
engine=here.parents[1]
research=engine.parents[2]/'02-research'/'data'/'structured-profiles'
expected={'projects':'2f4de8d7485bf831e958f85fcf1bfd0982b501b8','attributes':'bba37e969e3fb704508c6a328018c6d55c341488','evidence':'33d24dae0f7b3fdb9f93df47194815ca0aeeca44','taxonomy':'bf74eae4fc63a6679331dc6d14d16b3404b4c076','segments':'65ff977bafd6792dfd873a506bdc5ed0db8e6942'}
def read(name):
    p=research/(name+'.csv'); raw=p.read_bytes()
    assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==expected[name],name
    return list(csv.DictReader(p.open(encoding='utf-8-sig')))
projects=read('projects'); attrs=read('attributes'); ev={x['evidence_id']:x for x in read('evidence')}
tax=read('taxonomy'); seg=read('segments')
checks=list(csv.DictReader((here/'source-review.tsv').open(),delimiter='\t'))
checked_at=sys.argv[1]
req=json.loads((engine/'examples/synthetic-mb05-6/request.json').read_text())
ctx=req['input']['context']
for key in ctx:
    if isinstance(ctx[key],list):ctx[key]=[]
snapshot='real-d52-pure-sense-2026-12-20-v1'
req.update(run_id=snapshot)
req['version'].update(dataset_mode='real',input_snapshot_id=snapshot,taxonomy_version='v0.2-pilot',segment_version='v1')
ctx['snapshot_id']=snapshot
req['input'].update(requester_id='COL-0012',candidate_ids=sorted(p['project_id'] for p in projects if p['project_id']!='COL-0012'),mode='exploration')
ctx['taxonomy_entries']=[dict(kind=x['kind'],code=x['code'],status='pilot' if x['status'] in ('pilot_proposed','pilot_agent_created','pilot_reconciled') else x['status']) for x in tax if x['status'] in ('pilot_proposed','pilot_agent_created','pilot_reconciled','active','deprecated')]
ctx['segment_codes']=[x['segment_code'] for x in seg]
byid={a['attribute_id']:a for a in attrs}
assert len({x['claim_id'] for x in checks})==len(checks)
for c in checks:
    a=byid[c['claim_id']]; aid=a['attribute_id']; pid=a['project_id']; e=ev[a['evidence_id']]
    assert a['classification_status']=='ready_for_owner_review' and a['partner_availability']=='not_confirmed'
    eid=aid+'-fresh-evidence'; sid=aid+'-fresh-source'
    ctx['claims'].append(dict(claim_id=aid,project_id=pid,kind=a['kind'],code=a['code'],label=a['label'],value=a['original_text'],knowledge='known',nature='fact',origin='real',verification='verified',temporal='current',classification_status='active',qa=dict(status='PASS',method='self_check',issues=[]),evidence_ids=[eid],partner_availability='not_confirmed',availability_claim_id=None,constraints=[a['constraints']] if a['constraints'] else [],legacy_status=a['evidence_status'],taxonomy_proposal_id=None))
    ctx['sources'].append(dict(source_id=sid,origin='real',type=c['source_type'],uri=c['url'],name=c['url'],legacy_source_type=e['source_type']))
    ctx['evidence'].append(dict(evidence_id=eid,claim_id=aid,project_id=pid,source_id=sid,locator=c['locator'],relation='supports',observed_at=None,checked_at=checked_at,legacy_status=e['evidence_status'],limitations=['Публичное описание; фактическое наличие на дату и партнёрская доступность не установлены.','Самопроверка извлечённого веб-представления, не независимая QA.','Legacy evidence '+e['evidence_id']+'; исходная дата '+e['checked_at']+'; исходная ссылка '+e['source_url']]))
for p in projects:
    pid=p['project_id']; claims=[a['claim_id'] for a in ctx['claims'] if a['project_id']==pid]
    assert p['owner_review_status']=='Принято' and claims
    v='D52-accepted-'+expected['attributes']+'-'+pid
    status=p['classification_qa_status']
    issues=[] if status=='PASS' else [dict(code='LEGACY_QA_NEEDS_REVIEW',message='Остаточная проверка полноты/семантики исходного профиля не завершена; свежая QA только перечисленных фактов.',severity='warning',object_refs=[pid])]
    ctx['profiles'].append(dict(project_id=pid,snapshot_id=v,origin='real',identity_status='confirmed',qa=dict(status=status,method='self_check',issues=issues),gate=dict(review=dict(review_id='D52-'+pid,project_id=pid,stage='structured_profiles',subject_version=v,decision='approved',reviewed_at=None,comment='D52 18.12.2026; принят исходный профиль, сверены blob SHA; неизменённые утверждения в ограниченной проекции; точное время неизвестно.',actor='owner'),current_version=v,technical_equivalence=None),claim_ids=claims,network_assessment_id=None,research_readiness=None,icp=None))
def save(name,v):
    (here/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
save('request.json',req)
save('review-coverage.json',dict(checked_at=checked_at,accepted_source_blobs=expected,reviewed_claim_ids=[x['claim_id'] for x in checks],excluded_from_projection=[a['attribute_id'] for a in attrs if a['attribute_id'] not in {x['claim_id'] for x in checks}],note='Excluded from this run only: not evidence of absence; legacy status unchanged. Identity matched by official pages or host institution and accepted project IDs.'))
