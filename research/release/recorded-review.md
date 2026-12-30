# Independent recorded-use review

I compared mi-traces-147.json (9d017cada6fe71eacc5ef80dabf773a0a4824e753c7d6c146fc6f92cdee65aae) and mi-traces-147b.json (ed1e16166a138aefefa5c610dfd2b73a9773e4deb8b148c2d9f9df507173aac0) with mi-combined-146c. Its four files equal 146b byte for byte. The previous combined-review.md calculation of all 28 values therefore applies. The newer trace adds the host and library digests, binds their combined installation digest into each scope and recomputes each scope digest. This reconstruction reproduced the complete new byte stream.

All 28 reads were unqualified. All four searches independently matched the case-folded literal substrings and field positions over 116 records each. The engine reports the rule and matching record evidence only. The population audit separately retains evidence for nonmatches. The old trace keys aggregate-allocation, predicate-conjunction, predicate-conjunction-input and sensitivity-units are still supported in the detached registry. None appears in the current field maps or common evidence inventory. This is a selection difference. No adverse finding about those claims follows.

All 42 changes to structural or operation authority withheld values with the expected conflicting or unresolved status. All 29 challenges matched, including unexpected keys, unsupported kinds, insufficient authority, ambiguous alias, literal star, cycle, external references and unknown revision. Seven missing-authority challenges duplicate the insufficient state. Malformed means one extra argument per operation. These counts do not imply complete grammar or failure coverage.

All 28 host attempts withheld results, seven for absent receipts and 21 for discretionary choices. The latest recorded.py (405ad2576cc5272cb0c585367c9d8f31cf2a69f2a7a64ee6d36ff4337be81cd2) binds installation and rechecks scope, decision and basis. It rejects extra or mismatched trace identities. The library contains matching expression.py and quantity_access.py bytes. Four tests in tests/test_recorded.py (e6aa0d5e6d7a2bb9cee2db22b2337b54fd1ad7076c48216d1d01223d43af493b) passed via ../mi-env/Scripts/python.exe -B -m unittest discover -s tests -p test_recorded.py.

Limits remain. Tests simulate approvals and cover changed installation but lack direct checks of the new mixed-source trace rejection. The three rejected choices per operation share the same scope and reason. Only the wrapper key distinguishes the actual rejected basis. The scope records the required basis. A trusted refresh must authenticate the actual installation and classify purpose independently. A digest format check cannot perform those duties. The detached inputs provide no actual approval. This review grants none.

## Independent reproduction

Run the following from work/measurement-index as stdin to ../mi-env/Scripts/python.exe -I -B -. Recompute case values first using combined-review.md. Reconstruct the challenges from research/common_challenges.py input definitions. Compare structured responses exactly and diagnostics by phase, category and significant substring. This script does not invoke the engine.

```python
from pathlib import Path as P
import json,hashlib,zipfile
h=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda o:(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
j=json.loads
d=P('../mi-combined-146c')
f=zipfile.ZipFile(d/'foundation.zip')
k=j(f.read('knowledge.json'))
r=j((d/'routing.json').read_bytes())
a=j((d/'cases.json').read_bytes())
raw=P('../mi-traces-147.json').read_bytes()
t=j(raw)
from copy import deepcopy
assert h(raw)=='9d017cada6fe71eacc5ef80dabf773a0a4824e753c7d6c146fc6f92cdee65aae' and enc(t)==raw
assert t['archive']==h((d/'foundation.zip').read_bytes()) and t['document']==h(enc(k)) and t['cases']==h(enc(a)) and t['authority'] is None
ident=r['common']['candidate'];ops=k['rules']['operations'];D={o['id']:o for o in k['records']}
prior=P('research/trace-expected.json').read_bytes()
assert t['original_oracle']==h(prior)
lost=set().union(*(set(z['evidence']) for z in j(prior)))-set(k['evidence'])
print(lost)
prof=j(f.read('measurement/profile.json'))
assert not lost.intersection(key for row in prof['records'].values() for uses in row['evidence'].values() for key in uses)
def checkresp(doc,name,arg,resp,refs,status,val,unknown=[]):
 rule=doc['rules']['operations'][name]
 identity=dict(ident,sha256=h(enc(doc)),rules_sha256=h(enc(doc['rules'])))
 expected=dict(identity=identity,explanation=rule['explanation'],operation=name,input_sha256=h(enc(arg)),operation_sha256=h(enc(rule)),status=status,value=val,unknown=unknown,trace=[dict(identity=identity,evidence={z:doc['evidence'][z] for z in refs})])
 assert enc(resp)==enc(expected),(name,[u for u in resp if resp[u]!=expected.get(u)])
for w,v,old in zip(a,t['runs'],j(prior),strict=True):
 assert w==v['case']
 name=w['operation'];arg=w['inputs'];rule=ops[name];ans=w['expect']['value']
 pop=None
 ids=[arg['id']] if 'id' in arg else []
 if name=='find':
  pop={}
  for i,row in D.items():
   fields=[i,row['label'],*row['aliases']]
   pop[i]=dict(fields=fields,matches=[u for u,z in enumerate(fields) if arg['query'].casefold() in z.casefold()],evidence=row['evidence'])
  ids=sorted([i for i,z in pop.items() if z['matches']],key=lambda i:(D[i]['label'].casefold(),i))
  assert ids==ans
 if name=='direct':ids.extend(z['id'] for z in D[arg['id']]['links'])
 if name=='closure':ids.extend(ans)
 if name=='compare':ids=list(arg.values())
 if name=='select':ids=list(D)
 refs=set(rule['evidence']).union(*(D[i]['evidence'] for i in ids))
 assert pop==v['population']
 checkresp(k,name,arg,v['response'],refs,'unqualified',ans)
 inventory=set(rule['evidence']).union(*(o['evidence'] for o in D.values())) if pop else refs
 assert inventory==set(v['independent_trace']['evidence'])=={'mi-structural-map' if z=='mi-local-structure' else z for z in old['evidence'] if z not in lost}
 assert v['independent_trace']['unknown']==[] and v['independent_trace']['explanation']==rule['explanation']
print('runs ok')
pos={w['operation']:w for w in a if w['case']=='positive'}
for key,v in t['changes'].items():
 name,z,state=key.split('/');doc=deepcopy(k);doc['evidence'][z]['status']=state
 assert v['state']==state and v['evidence']==z and v['document']==h(enc(doc))
 checkresp(doc,name,pos[name]['inputs'],v['response'],ops[name]['evidence'],'conflicting' if state=='conflicting' else 'unresolved',None)
for key,v in t['guards'].items():
 name,basis=key.split('/')
 scope=dict(basis='recorded-values-only',profile='measurement/recorded-use/1',identity=ident,purpose='inventory',operation=name,inputs=h(enc(pos[name]['inputs'])))
 assert v==dict(admission='withheld',result=None,start=dict(decision=None,scope=scope,scope_sha256=h(enc(scope)),reason='no-receipt' if basis=='recorded-values-only' else 'unestablished-or-discretionary-basis'))
print('changes and guards ok')
for key,v in t['challenges'].items():
 name,kind=key.split('/');doc=deepcopy(k);rows={o['id']:o for o in doc['records']};rule=doc['rules']['operations'][name]
 arg=pos[name]['inputs'].copy();val=None;gaps=[];refs=set(rule['evidence']);status='unresolved';phase=None
 if kind=='missing':doc['evidence']['authority-'+rule['kind']]['status']='insufficient'
 elif kind=='malformed':arg['unexpected']=True;phase='run';status='invalid';needle='unexpected'
 elif kind=='unsupported':
  doc['requires']=sorted(set(doc['requires'])-{rule['kind']}|{'unfamiliar'})
  rule['kind']='unfamiliar';phase='open';status='unsupported';needle='unfamiliar'
 elif name=='lookup':
  for i in sorted(rows)[:2]:rows[i]['aliases'].append('duplicate')
  arg['id']='duplicate';phase='run';status='invalid';needle='ambiguous'
 elif name=='closure':
  spec,=[o for o in rows.values() if not o['aliases']]
  spec['links'].append(dict(id=arg['id'],relation='needs',evidence=['mi-local-structure']))
  phase='open';status='invalid';needle='cyclic'
 elif name=='find':arg['query']='*';val=[];status='unqualified'
 elif name=='direct':
  o=rows[arg['id']];link,=o['links'];link['external']=dict(dataset='external',digest='a'*64,edition='1.0.0')
  if kind=='external':
   link['relation']=rule['relation']='remote';val=[dict(link=link,resolved=False)];gaps=[dict(id=o['id'],field='remote')];refs.update(o['evidence'])
  else:phase='open';status='invalid';needle='requires local'
 else:
  i=arg.get('right',arg.get('id',min(rows)));rows[i]['facts']['revision']['value']=None;gaps=[dict(id=i,field='revision')]
  ids=[i]
  if name=='compare':
   val=deepcopy(pos[name]['expect']['value']);val['revision'].update(right=None,equal=None);ids.append(arg['left'])
  if name=='select':val=dict(matched=sorted(rows)[1:],unresolved=[i],excluded=[]);ids=list(rows)
  for u in ids:refs.update(rows[u]['evidence'])
 assert v['document']==h(enc(doc)) and v['operation']==name and arg==v['inputs'],key
 resp=v['response']
 if phase:assert resp['phase']==phase and resp['status']==status and needle in resp['diagnostic'] and resp['value'] is None and not resp['unknown']
 else:checkresp(doc,name,arg,resp,refs,status,val,gaps)
print('challenges ok')
new=P('../mi-traces-147b.json').read_bytes()
assert h(new)=='ed1e16166a138aefefa5c610dfd2b73a9773e4deb8b148c2d9f9df507173aac0'
inst=dict(host=h(P('measurement/recorded.py').read_bytes()),library=h((d/'library.zip').read_bytes()))
for v in t['guards'].values():
 start=v['start'];start['scope']['installation']=h(enc(inst));start['scope_sha256']=h(enc(start['scope']))
assert enc(dict(t,**inst))==new
print('147b exact')
```

## Final 147c delta

The updated host 80d095d1297b12ad8cb3efb5ddd6ce7fea0f630562a5952cb079eaef13403021 records assessed_basis separately from the required basis. All 28 guards match their labels and still withhold results. Replacing the host digest, deriving installation and scope digests again and adding the assessment reproduces 147c byte for byte. No other result changed.

All six tests passed using the preceding unittest command with -v. Test file SHA-256 fe1053b507c4c20b88782fc6d41383788532716d1cdc506d2f5529a180fd9be7 adds a foreign trace, withdrawal, expiry exactly at the end and a changed but still valid interval. This resolves the earlier direct mixed-source test and rejected-basis reporting gaps. Trusted refresh remains a prerequisite. No release authorization follows.

For the preceding historical 147b reproduction substitute the original literal host digest 405ad2576cc5272cb0c585367c9d8f31cf2a69f2a7a64ee6d36ff4337be81cd2 for the live recorded.py hash in inst. Then run the following in the same Python process.

```python
previous=P('../mi-traces-147b.json').read_bytes()
latest=P('../mi-traces-147c.json').read_bytes()
assert h(previous)=='ed1e16166a138aefefa5c610dfd2b73a9773e4deb8b148c2d9f9df507173aac0'
assert h(latest)=='a85baa15d4512738b276e6b2b05e0c37341bf7850c165692bf290bea194feeaa'
z=j(previous)
z['host']=h(P('measurement/recorded.py').read_bytes())
print(z['host'])
for key,v in z['guards'].items():
 start=v['start']
 start['assessed_basis']=key.split('/')[1]
 start['scope']['installation']=h(enc(dict(host=z['host'],library=z['library'])))
 start['scope_sha256']=h(enc(start['scope']))
assert enc(z)==latest
print('147c exact')
```
