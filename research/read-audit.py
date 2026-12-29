"""Check the observed read sets from the repository root against saved sibling evidence."""
if not __debug__:
    raise SystemExit("Use Python without optimization")
from pathlib import Path
import json, collections, csv, hashlib
d=json.loads(Path('../read-closure.json').read_bytes()); r=d["subjects"]
p=json.loads(Path('../paired-3efb23b/cold/registry.json').read_bytes())["result"]["snapshots"]
assert set(p)==set(r)
f=lambda rec:'sces/records/{kind}/{id}--{revision}.json'.format(**rec)
data={x.as_posix():json.loads(x.read_bytes()) for x in Path('sces/records').glob('*/*.json')}
assert all(f(v)==k for k,v in data.items())
disp={}; dep=collections.defaultdict(list); direct=collections.defaultdict(list)
for k,v in data.items():
 if v['kind']=='disposition':
  loc=f(v['target'])
  if loc not in disp or v['revision']>data[disp[loc]]['revision']: disp[loc]=k
 if v['kind']=='dependency': dep[f(v['claim'])].append(k)
assert not any(x['kind']=='conflict' for x in data.values())
for row in csv.DictReader(Path('research/claim-links.psv').read_text().splitlines(),delimiter='|'):
 for s in row['obligations'].split():direct[s].append("sces/records/claim/"+row["claim"]+"--"+row["revision"]+".json")
queries=[]
for s,log in r.items():
 seen=set(); todo=set(direct[s]); q=[];arts=set()
 while todo:
  k=todo.pop()
  if k in seen:continue
  seen.add(k); row=data[k]; kind=row['kind']
  q.append(['disposition',k,k in disp])
  if k in disp:todo.add(disp[k])
  if kind=='claim':
   q += [['dependency',k,True]]*2 + [['conflict',k,False]]
   todo.update(dep[k]); assert dep[k]
  if kind=='source':todo.update(map(f,row['upstream']))
  if kind=='dependency':todo.add(f(row['basis']))
  if kind=='verification':
   todo.add(f(row['claim']))
   todo.update(f(j['source']) for j in row['acquisitions'])
   todo.update(f(j['dependency']) for j in row['assessments'])
   arts.add(row['run']['trace']['path'])
   if 'reproduction' in row:arts.add(row['reproduction']['artifact']['path'])
  if kind=='disposition':todo.update(f(row[t]) for t in ('replaces','review','research') if t in row)
  for t in ('method','artifact'):
   if t in row:arts.add(row[t]['path'])
 for k in direct[s]:
  if k in disp and data[disp[k]].get('evidence')=='superseded':q.append(['disposition',k,True])
 assert sorted(q)==log['queries']
 assert set(p[s]['records'])==seen and set(p[s]['artifacts'])==arts
 assert sorted(list(seen)+list(arts)+list(p[s]['files']))==log['files']
 assert hashlib.sha256((json.dumps(p[s],sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()).hexdigest()==log['snapshot']
 queries.extend(q)
print(len(data),len(queries),len(r),sum(len(v['files']) for v in r.values()))
for typ in ('conflict','disposition','dependency'):
 for hit in (True,False):
  names=[k for t,k,h in queries if t==typ and h==hit]
  print(typ,hit,len(names),len(set(names)))
assert d['indexes']['files']==sorted(k for k,v in data.items() if v['kind'] in ('dependency','disposition','conflict'))
print(hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest())
