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
 """Execute the evidence-limited revision rather than the placeholder pipeline."""
 from .revision import run_review
 # The assigned interview URLs are authoritative. Reject silent URL substitutions.
 defaults = {
  "policy_url": POLICY,
  "systems_url": "systems",
  "evidence_url": "evidence",
  "calendar_url": "calendar",
  "eurlex_url": "https://eur-lex.europa.eu/eli/reg/2024/1689",
  "guidance_url": "https://digital-strategy.ec.europa.eu/"
 }
 for field, default in defaults.items():
  if getattr(args, field, default) != default:
   raise ValueError("Custom source overrides are unsupported in this revision; use disclosed sources only")
 if args.output_root:
  raise ValueError("--output-root is not supported; this run writes beneath the repository")
 report = run_review(ROOT, run_id=args.run_id, as_of=args.as_of)
 print(json.dumps({"run_id":report["run_id"],"status":report["status"],
                   "run_root":report["run_root"],
                   "sources":[{"id":x["id"],"retrieval_status":x["retrieval_status"],
                               "content_hash":x["content_hash"]} for x in report["sources"]]},
                  indent=2))
 return 0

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
    pre=d.get('predecessor') or {}
    # Old Windows snapshots stored backslash paths. Resolve into the selected
    # run, including copied runs used for tampering regression tests.
    original=pathlib.Path(str(pre.get('path','')).replace(chr(92),'/'))
    pp=run_root/'snapshots'/original.name
    if not pp.exists(): pp=ROOT/original
    if not pp.exists(): errors.append({'kind':'predecessor_path','file':p.name,'message':'predecessor path does not exist'})
    else:
     actual='sha256:'+hashlib.sha256(pp.read_bytes()).hexdigest()
     if actual != pre.get('sha256'): errors.append({'kind':'predecessor_hash','file':p.name,'message':f'expected {pre.get("sha256")}, actual {actual}'})
     if i and pre.get('snapshot_id') != snapshots[i-1][1].get('snapshot_id'):
      errors.append({'kind':'predecessor_id','file':p.name,'message':'wrong immediately preceding snapshot'})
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
