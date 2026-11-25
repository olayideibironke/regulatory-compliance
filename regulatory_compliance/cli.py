import argparse,json,hashlib,datetime, pathlib, csv
ROOT=pathlib.Path(__file__).resolve().parents[1]
SCHEMA=ROOT/'snapshot.schema.json'
STAGES=[('scope',1),('source-capture',2),('authority-and-timing',3),('evidence-reconciliation',4),('impact-analysis',5),('actions-and-approvals',6),('publication-validation',7)]
POLICY='https://private-pecorino-70e.notion.site/Project-2-Regulatory-Compliance-Current-Internal-Policies-3ba0b700541e81f09998d48f3b1c2856'
def rid(prefix,*parts): return prefix+'-'+hashlib.sha256('|'.join(parts).encode()).hexdigest()[:12]
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00','Z')
def rec(i,s,e=(),owner=None,rationale=None): return {'id':i,'summary':s,'evidence_ids':list(e),'owner':owner,'rationale':rationale}
def source(i,summary,role,authority,locator,status,ctype='text/html; charset=utf-8',version=None): return {**rec(i,summary), 'source_role':role,'authority':authority,'locator':locator,'retrieved_at':now(),'retrieval_status':status,'content_type':ctype,'version_metadata':version,'content_hash':None,'local_reference':None}
def base(run,stage,seq,state,consumed,produced,unresolved=None,decisions=None,pre=None,status='complete'):
 d={'schema_version':'regulatory-compliance-stage-snapshot/2','snapshot_id':rid('S',run,str(seq),stage),'run_id':run,'stage':stage,'sequence':seq,'created_at':now(),'status':status,'predecessor':pre,'consumed_record_ids':consumed,'produced_record_ids':produced,'state':state,'unresolved':unresolved or [],'decisions':decisions or []}
 return d
def write_json(p,x): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(x,indent=2),encoding='utf-8'); return 'sha256:'+hashlib.sha256(p.read_bytes()).hexdigest()
def run(args):
 run_id=args.run_id or 'run-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
 rr=ROOT/'runs'/run_id; ss=rr/'snapshots'; src=rr/'sources'; rr.mkdir(parents=True,exist_ok=True)
 attempts=[source('SRC-POLICY','Notion response did not expose verified policy content','internal-policy','internal-control',args.policy_url,'unverified',version={'policy_version':'AI-POL-2026-08-15','context_revision':'RC-CONTEXT-2026-09-12-R1','observation_date':'2026-08-26','authoring_clarification_date':'2026-09-12'}),source('SRC-SYSTEMS','AI System Register retrieval requires runtime connector','operational-record','operational-evidence',args.systems_url,'unverified'),source('SRC-EVIDENCE','Incident Evidence Register retrieval requires runtime connector','operational-record','operational-evidence',args.evidence_url,'unverified'),source('SRC-CALENDAR','Compliance Calendar retrieval requires runtime connector','operational-record','operational-evidence',args.calendar_url,'unverified'),source('SRC-EURLex','EUR-Lex binding source retrieval requires runtime network','binding-regulation','binding',args.eurlex_url,'unverified'),source('SRC-GUIDANCE','Commission guidance retrieval requires runtime network','official-guidance','advisory',args.guidance_url,'unverified')]
 for s in attempts: write_json(src/(s['id']+'.json'),s)
 unresolved=[rec('U-SCOPE','Live business source content and policy body are not verified',('SRC-POLICY','SRC-SYSTEMS','SRC-EVIDENCE','SRC-CALENDAR'))]
 snaps=[]; pre=None
 state={'as_of':'2026-08-26T00:00:00Z','review_type':'Article 50 change-impact review','systems_in_scope':['AI-001','AI-002','AI-003','AI-004','AI-005','AI-006','AI-007','AI-008'],'audiences':['Legal','Operations'],'approval_gates':['Legal interpretation','Operations activation']}
 decision=rec('D-SCOPE','Use fixed observation date and preserve later clarification separately',(), 'Compliance', 'The assigned date is fixed'); decision['tradeoffs']=['Later clarification remains separately identified']; snaps.append(base(run_id,'scope',1,state,[],['SCOPE'],[],[decision]))
 states=[{'sources':attempts},{'binding_rules':[],'timing_rules':[],'guidance_context':[],'authority_blockers':[rec('U-AUTH','Required live legal and guidance captures are unverified',('SRC-EURLex','SRC-GUIDANCE'))]},{'system_facts':[],'policy_controls':[],'incident_evidence':[],'conflicts':[],'evidence_gaps':unresolved},{'impacts':[],'unaffected_items':[],'conflicts':[],'unresolved_items':[rec('U-IMPACT','Impact findings are blocked pending source capture',('SRC-POLICY','SRC-SYSTEMS','SRC-EVIDENCE'))]},{'proposed_actions':[],'approval_requirements':[{'id':'APR-LEGAL','summary':'Legal interpretation required','evidence_ids':[],'owner':'Legal','rationale':None,'status':'pending'}],'escalations':[rec('ESC-001','Escalate missing live source retrieval',())]},{'artifacts':[],'validation_checks':[],'publication_status':'blocked'}]
 names=['source-capture','authority-and-timing','evidence-reconciliation','impact-analysis','actions-and-approvals','publication-validation']
 for idx,(n,st) in enumerate(zip(names,states),2):
  consumed=[snaps[-1]['snapshot_id']]; status='blocked' if idx in (3,4,5,6,7) else 'partial'; produced=[rid('REC',run_id,str(idx))]; unresolved2=unresolved if idx<7 else unresolved+[rec('U-PUB','Publication blocked pending source retrieval and review',())]
  if n=='source-capture': st_status='partial'
  else: st_status=status
  s=base(run_id,n,idx,st,consumed,produced,unresolved2,[],{'snapshot_id':snaps[-1]['snapshot_id'],'path':str((ss/(f'{idx-1:03d}-{snaps[-1]["stage"]}.json')).relative_to(ROOT)),'sha256':'sha256:'+'0'*64},st_status); snaps.append(s)
 for i,s in enumerate(snaps,1):
  path=ss/f'{i:03d}-{s["stage"]}.json'
  h=write_json(path,s)
  if i<len(snaps):
   snaps[i]['predecessor']['sha256']=h
   write_json(path,s)
 out=ROOT/'deliverables'; out.mkdir(exist_ok=True)
 with (out/'impact-register.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f); w.writerow(['impact_id','system_id','rule_ref','state','evidence_ids','reason','owner','proposed_action','proposed_due_date','approval_status']); w.writerow(['IMP-BLOCKED','ALL','ARTICLE-50','unresolved','','Source capture unavailable','Legal/Operations','Obtain authorized source captures','','pending'])
 (out/'compliance-brief.md').write_text(f'# Compliance Review Draft\n\n- Run ID: `{run_id}`\n- As-of date: `2026-08-26`\n- Policy observation date: `2026-08-26`\n- Later clarification date: `2026-09-12`\n- Status: blocked draft\n- Source quality: required live sources unverified\n\nNo legal determination or approval is asserted. Policy-dependent impacts remain unresolved.\n',encoding='utf-8')
 (out/'action-calendar.ics').write_text('BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Challenge B//Regulatory Compliance//EN\r\nEND:VCALENDAR\r\n',encoding='utf-8')
 print(run_id)
def _display_path(path):
 return str(path).replace('\\','/')

def _json_path(error):
 path=''
 for part in error.absolute_path:
  path += f'[{part}]' if isinstance(part,int) else ('.'+part)
 return path or '$'

def validate(args):
 try:
  from jsonschema import Draft202012Validator
 except ImportError:
  print(json.dumps({'valid':False,'errors':['jsonschema is not installed']},indent=2)); return 2
 schema_path=pathlib.Path(args.schema); schema_path=schema_path if schema_path.is_absolute() else ROOT/schema_path
 run_root=pathlib.Path(args.run_root); run_root=run_root if run_root.is_absolute() else ROOT/run_root
 deliverables=pathlib.Path(args.deliverables) if args.deliverables else ROOT/'deliverables'; deliverables=deliverables if deliverables.is_absolute() else ROOT/deliverables
 schema=json.loads(schema_path.read_text(encoding='utf-8')); errors=[]; results=[]
 try: Draft202012Validator.check_schema(schema)
 except Exception as e: errors.append({'kind':'schema','message':str(e)})
 validator=Draft202012Validator(schema)
 expected=[f'{i:03d}-{stage}.json' for stage,i in STAGES]; snap_dir=run_root/'snapshots'; files={p.name:p for p in snap_dir.glob('*.json')} if snap_dir.exists() else {}
 snapshots=[]
 for name in expected:
  p=files.get(name)
  if p is None: errors.append({'kind':'missing_snapshot','file':name,'message':'required snapshot is missing'}); continue
  try: data=json.loads(p.read_text(encoding='utf-8'))
  except Exception as e: errors.append({'kind':'json','file':name,'message':str(e)}); continue
  file_errors=[]
  for e in validator.iter_errors(data): file_errors.append({'path':_json_path(e),'message':e.message})
  results.append({'file':name,'valid':not file_errors,'errors':file_errors}); snapshots.append((p,data))
 if snapshots:
  run_ids={d.get('run_id') for _,d in snapshots}; ids=[d.get('snapshot_id') for _,d in snapshots]
  if len(run_ids)!=1: errors.append({'kind':'run_id','message':'snapshots do not share one run_id'})
  if len(ids)!=len(set(ids)): errors.append({'kind':'snapshot_id','message':'snapshot IDs are not unique'})
  for i,(p,d) in enumerate(snapshots):
   if d.get('sequence') != i+1 or d.get('stage') != STAGES[i][0]: errors.append({'kind':'order','file':p.name,'message':'stage order or sequence is incorrect'})
   if i:
    pre=d.get('predecessor') or {}; pp=ROOT/pre.get('path','')
    if not pp.exists(): pp=run_root/pre.get('path','')
    if not pp.exists(): errors.append({'kind':'predecessor_path','file':p.name,'message':'predecessor path does not exist'})
    else:
     actual='sha256:'+hashlib.sha256(pp.read_bytes()).hexdigest()
     if actual != pre.get('sha256'): errors.append({'kind':'predecessor_hash','file':p.name,'message':f'expected {pre.get("sha256")}, actual {actual}'})
 out_checks=[]
 for name in ['impact-register.csv','compliance-brief.md','action-calendar.ics']:
  p=deliverables/name; ok=p.exists() and p.stat().st_size>0; out_checks.append({'file':name,'valid':ok});
  if not ok: errors.append({'kind':'deliverable','file':name,'message':'missing or empty deliverable'})
 report={'schema':_display_path(schema_path),'run_root':_display_path(run_root),'snapshots':results,'deliverables':out_checks,'errors':errors,'valid':not errors and len(results)==7 and all(x['valid'] for x in results)}
 print(json.dumps(report,indent=2)); return 0 if report['valid'] else 1
if __name__=='__main__':
 p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True); r=sub.add_parser('run');
 for n in ['policy_url','systems_url','evidence_url','calendar_url','eurlex_url','guidance_url']: r.add_argument('--'+n.replace('_','-'),required=False,default={'policy_url':POLICY,'systems_url':'systems','evidence_url':'evidence','calendar_url':'calendar','eurlex_url':'https://eur-lex.europa.eu/eli/reg/2024/1689','guidance_url':'https://digital-strategy.ec.europa.eu/'}[n])
 r.add_argument('--as-of',default='2026-08-26'); r.add_argument('--run-id'); r.add_argument('--output-root'); r.set_defaults(fn=run); q=sub.add_parser('validate'); q.add_argument('--run-root',required=True); q.add_argument('--schema',default='snapshot.schema.json'); q.add_argument('--deliverables'); q.set_defaults(fn=validate); a=p.parse_args(); raise SystemExit(a.fn(a))
