# Detached rehearsal review

I found no change to the scientific mappings or operation definitions and no mismatch in the 28 unqualified examples. This decision covers the detached inventory and example correspondence only. It grants no authorization.

The SCES report c63d2e0aed0f49c8b51863d5b689153594e62ccf3e9ff858a05505babf01bffa covers a rehearsal at 4ad97537b5922c5293682274a81641e8ec163481. I checked the report, payload, 438 verification hashes, and disposition targets for all 219 claim revisions. Match dispositions by target, since file revision numbers can point to supersession of earlier claims. The 218 existing claims equal the specification's embedded claims. Their projection status changes from provisional to supported. The added claim describes the inventory generated for 8bd483d45fe58bd89d847dac1fd64039a762a69c. The preserved inventory is in the later report source tree.

Against op-144, all 116 bodies match byte for byte. All 934 field maps retain the same substantive references, 305 with additional evidence and 629 structural only. All 510 ordered links and seven query definitions agree. I checked all 40 operation participants, seven method hashes, routing and archive bindings. The routing predecessor is a separate pin in the manifest. It is not the op-144 archive hash.

## Qualification concerns

SCES section 1 permits describing this representation. The claim supports which identifiers, pins, fields and links were recorded. The same argument covers the stated minimum revision comparison when reporting how the fixed query is defined. The minimum comes from the caller. No additional ranking, threshold or selection preference appeared. The seven authority claims govern generic query semantics. The inventory cannot justify choosing a prerequisite, treating revision as scientific quality, endorsing a method, asserting conflict resolution from a digest or granting permission. A binding on a field such as finding describes the mapping only. Its substantive merits still require separate review.

The pinned operational-foundation.md and reviewed-foundation.md still describe a structural policy entry. This package removes that entry and cites a supported description everywhere it previously appeared. The explicit limitations, absent approval and unqualified outputs keep the rehearsal bounded. Before qualification reconcile the guides and evidence roles, retain any actual discretionary policy separately, and review the revised exact pins. A supported inventory cannot remove a policy dependency by itself. The four case labels per operation include ordinary successful reads and extreme inputs. They do not establish actual conflict, withdrawal, ambiguity, cycle or missing evidence behavior. ACTION_REVIEW_1 and docs/governance.md still require wider challenges and independent authorization. I did not authenticate private captures, repeat the original science, validate external rights or issue a release decision.

## Reproduction

From work/measurement-index run the following as stdin to ../mi-env/Scripts/python.exe -I -B -. Uses only the local Git tree, detached files and standard library. The expected results are reconstructed directly without executing either archive. Expect 28 examples, 438 matching verification hashes, 218 equal embedded claims, seven matching methods, zero field revision mismatches and matching rule and schema hashes.

```python
from pathlib import Path as P
import zipfile,json,hashlib,collections
d=P('../mi-combined-146'); s=P('../mi-lab-146b/sces')
f,l,p=[zipfile.ZipFile(i) for i in [d/'foundation.zip',d/'library.zip',P('../op-144/foundation.zip')]]
j=json.loads
h=lambda b:hashlib.sha256(b).hexdigest()
c=j((d/'cases.json').read_bytes())
r=j((d/'routing.json').read_bytes())
a,q=[j(next(s.rglob(k+'.json')).read_bytes()) for k in ['claims','qualification']]
k,b=[j(z.read('knowledge.json')) for z in [f,p]]
m=next(x['claim'] for x in a if x['claim']['id']=='mi-structural-map')
x=j((s/'artifacts/structural/mi-projection-four.json').read_bytes()); y,t=[j(z.read('measurement/profile.json')) for z in [f,p]]
import subprocess
raw=lambda rev,path:subprocess.check_output(['git','show',rev+':'+path])
canonical=lambda obj:(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
assert h(next(s.rglob('qualification.json')).read_bytes())==r['common']['report_sha256']=='c63d2e0aed0f49c8b51863d5b689153594e62ccf3e9ff858a05505babf01bffa'
assert h(next(s.rglob('claims.json')).read_bytes())==q['artifacts'][0]['sha256']
assert h((s/'artifacts/structural/mi-projection-four.json').read_bytes())==m['value']==r['structure']
assert h(raw(k['source'],'sces/artifacts/structural/mi-projection-four.json'))==m['value']
assert q['source_commit']==k['source'] and q['dataset_version']==k['edition']
assert h(P(f.filename).read_bytes())==r['archive'] and h(P(l.filename).read_bytes())==r['library'] and h((d/'cases.json').read_bytes())==r['common']['cases_sha256']
assert h(f.read('knowledge.json'))==r['knowledge']
for z,manifest,name in [(f,k['attachments'],'knowledge.json'),(l,j(l.read('library.json'))['files'],'library.json')]:
 assert len(z.namelist())==len(manifest)+1 and all(h(z.read(path))==sha for path,sha in manifest.items())
assert all(r[u]==v for u,v in x['routing'].items())
for ref in r['semantics']+[r['implementation']]:
 path=ref['id'].split('/',2)[2]
 assert h(l.read(path) if path in l.namelist() else j(f.read('measurement/records/d4e0cdac9e5d427a89481a5521905b06.json'))['schemas'][path].encode())==ref['sha256']
print('hashes')
N='mi-structural-map'; O='mi-local-structure'
assert len(a)==len(k['evidence'])==len(q['claims'])==219
assert k['evidence']=={w['claim']['id']:dict(locator='sces:claim/'+w['claim']['id'],revision=str(w['claim']['revision']),status='supported') for w in a}
assert q['claims']==[{u:w['claim'][u] for u in ('kind','id','revision')} for w in a]
assert all(w['claim']==j((s/'records/claim'/(w['claim']['id']+'--'+str(w['claim']['revision'])+'.json')).read_bytes()) for w in a)
assert {i:v for i,v in k['evidence'].items() if i!=N}=={i:dict(v,status='supported') for i,v in b['evidence'].items() if i!=O}
assert k['records']==j(json.dumps(b['records']).replace(O,N)) and k['rules']['operations']==j(json.dumps(b['rules']['operations']).replace(O,N))
assert x['rules']=={i:{u:v for u,v in op.items() if u!='evidence'} for i,op in k['rules']['operations'].items()}
assert k['schema']['fields']==x['fields']
assert all(x[key]==y[key] for key in ('projection','namespaces','owner','profile','limits'))
print('selection')
D={o['id']:o for o in k['records']}
assert len(D)==len(k['records'])==len(x['records'])==len(y['records'])==116
for i,v in x['records'].items():
 u=y['records'][i];old=t['records'][i];o=D[i]
 path='measurement/records/'+i+'.json'
 assert p.read(path)==f.read(path) and h(f.read(path))==v['facts']['body_sha256']
 assert set(j(f.read(path)))==set(v['bindings'])
 assert u==dict(old,evidence={a1:{N:'1',**{a2:b2 for a2,b2 in z.items() if a2!=O}} for a1,z in old['evidence'].items()})
 assert u['evidence']=={a1:{N:'1',**z} for a1,z in v['bindings'].items()}
 assert all(u[w]==v[w] for w in ('links','operations','schema','rule')) and all(u[w]==v['facts'][w] for w in ('revision','kind','namespace'))
 assert o==dict(id=i,label=v['label'],aliases=v['aliases'],evidence=[N]+v['claims'],facts={key:dict(value=val,evidence=[N]) for key,val in v['facts'].items()},links=[dict(id=w['id'],relation=w['role'],evidence=[N]) for w in v['links']])
print('records',sum(len(v['bindings']) for v in x['records'].values()),sum(len(v['links']) for v in x['records'].values()))
for w in c:
 i=w['inputs'].get('id'); op=w['operation']; arg=w['inputs']
 if op=='lookup':answer=D[i]
 if op=='find':answer=sorted([u for u,o in D.items() if any(arg['query'].casefold() in term.casefold() for term in [u,o['label'],*o['aliases']])],key=lambda u:(D[u]['label'].casefold(),u))
 if op=='compare':
  answer={}
  for key in x['fields']:
   left,right=[x['records'][arg[side]]['facts'][key] for side in ('left','right')]
   answer[key]=dict(left=left,right=right,equal=left==right)
 if op=='direct':answer=[dict(label=D[g['id']]['label'],link=g,resolved=True) for g in D[i]['links']]
 if op=='closure':
  answer=[]
  def visit(u):
   for z in sorted(v['id'] for v in D[u]['links']):
    if z not in answer:visit(z);answer.append(z)
  visit(i)
 if op=='select':answer=dict(matched=sorted(D) if arg['minimum']<=4 else [],excluded=sorted(D) if arg['minimum']>4 else [],unresolved=[])
 if op=='check':answer=arg['minimum']<=4
 assert w['expect']==dict(value=answer,status='unqualified')
print('examples',len(c))
print('participants',len([u for u,v in y['records'].items() if len(v['operations'])>1]))
print('verifications',len(q['verifications']))
print(sum(h((s/'records/verification'/(z['record']['id']+'--'+str(z['record']['revision'])+'.json')).read_bytes())==z['record_sha256'] for z in q['verifications']))
print(str(j((s/'records/disposition/mi-structural-map--1.json').read_bytes()))[:450])

spec=j(f.read('measurement/records/d4e0cdac9e5d427a89481a5521905b06.json'))
print('spec',len(spec['bindings']),len(spec['evidence']),len(spec['verification']))
print('claims equal',sum(j(spec['evidence']['sces/records/claim/'+w['claim']['id']+'--'+str(w['claim']['revision'])+'.json'])==w['claim'] for w in a if w['claim']['id']!=N))
print('refs',[(name,j(f.read('measurement/records/'+u+'.json'))['sha256']==j(l.read('library.json'))['methods'][name]) for name,u in r['targets'].items()])
assert sorted(u for u,v in y['records'].items() if len(v['operations'])>1)==r['participants']
assert sorted((z['target']['id'],z['target']['revision']) for z in [j(path.read_bytes()) for path in (s/'records/disposition').glob('*.json')] if z['target'] in q['claims'] and z['evidence']=='supported' and z['verification']=='independently-reviewed')==sorted((g['id'],g['revision']) for g in q['claims'])
print('dispositions ok')
print('field mismatches',sum(any(k['evidence'][e]['revision']!=rev for z in u['evidence'].values() for e,rev in z.items()) for u in y['records'].values()))
print('rule-digests',[(h(canonical(k[key])),r['common']['candidate'][key+'_sha256']) for key in ('rules','schema')])
print('other',sum(1 for v in x['records'].values() for z in v['bindings'].values() if z))
```

## Follow-up on corrected detached package

The missing policy entry identified above is restored for archive a11770666fc6f1f15dbf25e25d6d7c7f2bc34d00801afa8d091a030bb9190d87. The exact 219 supported claim bindings remain unchanged. Entry 220 is the original mi-local-structure revision 4 policy, excluded from the SCES selection. The only other knowledge change is two additional limitations. The sidecar marks reliance on allocation, prerequisite and routing choices unqualified. The operational guide reserves projection and routing choices for policy. The reviewed guide restricts that role to structure and keeps scientific authority separate. The restored entry and limits agree with both for this detached use.

The full comparison below transfers the preceding mapping and example checks by byte equality for every attachment, library and case file and object equality for all records, rules and selected evidence. The report and source pins are unchanged. Use the new digest even though both rehearsals share the same edition.

One qualification concern remains. The policy is a separate inventory and routing declaration. No common query or field now cites it as a decision premise. In the packaged commons_engine/runtime.py finish method, only referenced evidence statuses enter the decision. A policy entry alone cannot enforce withholding if a future approved operation depends on these choices. Reporting a recorded link or evaluating the supplied minimum on recorded revisions stays within description. Treating that link as a required scientific prerequisite would exceed it. Require explicit enforcement and adverse tests for such reliance before any approval. No approval is present or granted. The other review limitations above remain.

Append this block to the preceding Python check and run both in the same process.

```python
e=P('../mi-combined-146b')
g=zipfile.ZipFile(e/'foundation.zip')
w=j(g.read('knowledge.json'))
rr=j((e/'routing.json').read_bytes())
assert h((e/'foundation.zip').read_bytes())==rr['archive']=='a11770666fc6f1f15dbf25e25d6d7c7f2bc34d00801afa8d091a030bb9190d87'
assert h((e/'routing.json').read_bytes())=='a903bf57c62d25e9a81c84b5f74b94124c4d1b0cdf78228232c5a91f8cc0315e'
assert all((e/i).read_bytes()==(d/i).read_bytes() for i in ('library.zip','cases.json'))
assert g.namelist()==f.namelist()
assert [i for i in g.namelist() if g.read(i)!=f.read(i)]==['knowledge.json']
assert h(g.read('knowledge.json'))==rr['knowledge']==rr['common']['candidate']['sha256']
assert rr==dict(r,archive=rr['archive'],knowledge=rr['knowledge'],common=dict(r['common'],candidate=dict(r['common']['candidate'],sha256=rr['knowledge'])),policy=dict(admission='unqualified',applies_to=['allocation-choice','prerequisite-choice','routing-choice'],key=O,revision='4',status='policy'))
assert w['evidence']=={**k['evidence'],O:b['evidence'][O]}
assert w['evidence'][O]==dict(locator='docs/operational-foundation.md',revision='4',status='policy')
assert w==dict(k,coverage=dict(k['coverage'],limitations=w['coverage']['limitations']),evidence=w['evidence'])
limitations=w['coverage']['limitations']
assert limitations[:2]+limitations[4:]==k['coverage']['limitations']
assert limitations[2:4]==['mi-local-structure remains policy for choosing allocations, prerequisites and routes.', 'Queries report recorded values only. Withhold qualification for any reliance on those choices.']
assert rr['approval'] is rr['common']['candidate']['approval'] is None and rr['common']['published'] is False
print('corrected package matches',len(w['evidence']),rr['common']['selected_bindings'])
```
