"""Run python -I -B fifth-verify.py in work/. No producer imports."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from collections import defaultdict
from graphlib import TopologicalSorter
from subprocess import check_output
import json
assert __debug__
commit='8523dbcdb303cbdc5560b31328c685b524479894'
engine='a86b40ced8a6c064b47033a14bcfcbd16f16a35f'
base=Path('mi-projection-five')
out=Path('mi-map-five/sces/artifacts/structural')
def h(x):return sha256(x).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def parse(x):
    v=json.loads(x)
    assert enc(v)==x
    return v
def files(path):
    with ZipFile(path) as a:
        assert len(set(a.namelist()))==len(a.namelist())
        return {name:a.read(name) for name in a.namelist()}
def frozen(paths,repo='measurement-index',ref=commit):
    paths=sorted(set(paths))
    raw=check_output(['git','-C',repo,'cat-file','--batch'],input=''.join(ref+':'+k+'\n' for k in paths).encode())
    pos=0
    for key in paths:
        line=raw.index(b'\n',pos)
        assert len(raw[pos:line].split())==3,key; _,kind,n=raw[pos:line].split()
        assert kind==b'blob',key
        pos=line+int(n)+2
        yield key,raw[line+1:pos-1]
    assert pos==len(raw)
def path(ref):return "sces/records/{kind}/{id}--{revision}.json".format(**ref)
previous=Path('ledger-third.zip')
pred=h(previous.read_bytes())
assert pred=='815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b'
old=files(previous)
new=files(base/'foundation.zip')
lib=files(base/'library.zip')
d=parse(new['knowledge.json'])
p=parse(new['measurement/profile.json'])
ancestor=parse(old['knowledge.json'])
assert set(old)==set(new)==set(d['attachments'])|{'knowledge.json'}
assert d['source']==commit and d['edition']==d['schema']['edition']==d['rules']['edition']=='1.0.0-candidate.5'
assert d['schema']['fields']==ancestor['schema']['fields']
assert d['attachments']=={k:h(v) for k,v in new.items() if k!='knowledge.json'}
b={k[20:-5]:parse(v) for k,v in new.items() if k.startswith('measurement/records/')}
specid,=[k for k,v in b.items() if v['kind']=='specification']
spec=b[specid]
specfile='measurement/records/'+specid+'.json'
prior=parse(old[specfile])
assert {k for k in old if old[k]!=new[k]}=={'knowledge.json','measurement/profile.json',specfile}
assert {k for k in spec if spec[k]!=prior[k]}=={'evidence','verification','bindings','artifacts','resolution'}
ledger=parse((base/'resolution.json').read_bytes())
assert ledger['predecessor']==prior['resolution'] and len(ledger['links'])==29
assert h(enc(ledger))==spec['resolution']=='6f32f8258f15378d905b92c84239f04c73f35ea3a27537bf8a3b70f72cfea04b'
extra=['research/release/restatement.py','research/scoped_review.py','research/foundation.py']
local={}
foreign={}
for k in lib:
    if k.startswith('commons_engine/'):
        foreign[k]=k.split('/')[-1] if k in ['commons_engine/LICENSE','commons_engine/NOTICE'] else k
    elif k!='library.json':
        local[k]='research/release/legacy/'+Path(k).name+'.txt' if k in ['docs/covariance.md','docs/quantity-methods.md','measurement/covariance.py'] else k
git=dict(frozen([*local.values(),*extra,*spec['evidence'],*spec['verification'],*spec['artifacts'],*(l['supersession'] for l in ledger['links'])]))
ext=dict(frozen(foreign.values(),'engine',engine))
for k,f in local.items():assert lib[k]==git[f],k
for k,f in foreign.items():assert lib[k]==ext[f],k
assert pred.encode() in git[extra[1]]
assert spec['resolution'].encode() in git[extra[0]]
for k,v in spec['evidence'].items():assert git[k]==v.encode(),k
for k,v in spec['verification'].items():assert h(git[k])==v,k
for k,v in spec['artifacts'].items():assert h(git[k])==v['sha256'] and len(git[k])==v['size'],k
changed=set()
for l in ledger['links']:
    a,c=l['previous'],l['current']
    before=json.loads(prior['evidence'][a])
    after=json.loads(spec['evidence'][c])
    event=json.loads(git[l['supersession']])
    assert path(event['target'])==a and path(event['successor'])==c and event['evidence']=='superseded'
    assert before['revision']==1 and before['statement']!=after['statement'] and before|dict(revision=2,statement=after['statement'])==after
    assert after['id'].encode() in git[extra[0]]
    changed.add(c)
    rows=[]
    for u in prior['bindings'][a]['uses']:
        nxt=u|dict(use=after['statement']) if u.get('use')==before['statement'] else u
        rows.append(dict(index=u['original_index'],before=h(enc(u)),after=h(enc(nxt))))
    assert rows==l['occurrences'] and [r['after'] for r in rows]==[h(enc(u)) for u in spec['bindings'][c]['uses']]
assert len(changed)==29 and changed==spec['bindings'].keys()-prior['bindings'].keys()
for k in spec['bindings'].keys()&prior['bindings'].keys():assert spec['bindings'][k]==prior['bindings'][k]
policy='mi-local-structure'
uses=defaultdict(dict)
for file,entry in spec['bindings'].items():
    claim=json.loads(git[file])
    assert file==path(claim)
    name=claim['id']
    revision=str(claim['revision'])
    assert d['evidence'][name]['revision']==revision
    assert path(json.loads(git[entry['disposition']])['target'])==file
    for dep in entry['dependencies']:assert path(json.loads(git[dep])['claim'])==file
    uses['specification'][name]=revision
    for u in entry['uses']:
        key,=[u[k] for k in ('reference','operation','subject') if k in u]
        uses[key][name]=revision
assert len(uses['specification'])==len(spec['bindings'])==218
assert set(d['evidence'])==set(uses['specification'])|{policy} and d['evidence'][policy]['revision']=='5'
owner='software-commons/measurement-index'
def feature(f,rev=1):
    raw=lib[f] if f in lib else prior['schemas'][f].encode()
    if f in spec['schemas']:assert raw==spec['schemas'][f].encode()
    return dict(id=owner+'/'+f,revision=rev,sha256=h(raw))
guide='docs/reference-reader.md'
rule='docs/operational-foundation.md'
sem=[feature(rule),feature(guide),feature('schemas/domain/reviewed-record.schema.json',3),feature('schemas/domain/product.schema.json')]
implementation=feature('library.json')
ops=['calculate-reference','compare-reference-design']
targets={}
methods={}
for k,v in b.items():
    if v['kind']=='reference':
        key=v['selector'].split('/')[1]
        targets[key]=k
        methods[key]=h(v['definition'].encode())
        assert methods[key]==v['sha256'] and methods[key].encode() in lib['measurement/'+('elapsed' if key=='duration' else 'finite')+'.py']
assert len(targets)==7
assert parse(lib['library.json'])==dict(engine=engine,version='1.1.1',contract=guide,rule=rule,operations=ops,methods=methods,files={k:h(v) for k,v in lib.items() if k!='library.json'})
orig={v['id']:v for v in ancestor['records']}
assert len(orig)==len(d['records'])==len(b)==116 and set(orig)==set(b)==set(p['records'])
graph={k:[x['id'] for x in r['links']] for k,r in orig.items()}
closure={}
for k in TopologicalSorter(graph).static_order():
    assert len(graph[k])==len(set(graph[k]))
    closure[k]={k}.union(*(closure[t] for t in graph[k]))
participants=set.union(*(closure[k] for k in targets.values()))
assert len(participants)==40 and sum(map(len,graph.values()))==510
route=dict(implementation=implementation,predecessor=pred,participants=sorted(participants),targets=targets,semantics=sem)
fields={'specification':{'bindings','comparison_guide','evidence','guides','methods'},
        'theory':{'task','finding'},'operation':{'branches','controls','task'},'reference':{'definition','design'}}
assert set(uses)=={v['selector'] for v in b.values()}
rows={}
aliases=set()
for r in d['records']:
    k=r['id']
    assert k not in rows
    body=b[k]
    slot=body['selector']
    kind=body['kind']
    assert r['aliases']==orig[k]['aliases']==([] if k==specid else [slot])
    assert not (set(r['aliases']) & (aliases|set(b)))
    aliases.update(r['aliases'])
    assert r['label']==orig[k]['label'] and r['label'].strip()
    assert r['links']==orig[k]['links']==[dict(id=t,evidence=[policy],relation='needs') for t in graph[k]]
    edges=[dict(id=t,dependency=True,external=None,role='needs',revision=5,kind=b[t]['kind'],namespace=b[t]['kind']) for t in graph[k]]
    metadata=dict(kind=kind,namespace=kind,revision=5)
    facts=dict(**metadata,body_sha256=h(enc(body)))
    assert enc(r['facts'])==enc({f:dict(value=v,evidence=[policy]) for f,v in facts.items()})
    claims=sorted(uses[slot])
    assert r['evidence']==[policy]+claims
    assignments={f:uses[slot] if f in fields[kind] else {} for f in body}
    full={f:{policy:'5',**m} for f,m in assignments.items()}
    actions={'inspect':dict(required=[sem[3]],optional=[],computation=[])}
    if k in participants:
        for op in ops:actions[op]=dict(required=[sem[3],sem[1]],optional=[],computation=[implementation])
    common=dict(links=edges,operations=actions,rule=sem[0],schema=sem[2])
    assert enc(p['records'][k])==enc(dict(**common,**metadata,evidence=full)),slot
    rows[k]=dict(**common,label=orig[k]['label'],aliases=orig[k]['aliases'],facts=facts,claims=claims,bindings=assignments)
assert len(aliases)==115
rules={}
for op,v in ancestor['rules']['operations'].items():
    rule=v.copy()
    assert rule.pop('evidence')==[policy,'authority-'+rule['kind']]
    assert rule['explanation'].encode() in git[extra[2]]
    rules[op]=rule
assert len(rules)==7 and d['rules']['operations']==ancestor['rules']['operations']
assert d['requires']==sorted(v['kind'] for v in rules.values())
summary=dict(profile='measurement/product/1',projection='identity-only',owner=owner,namespaces=sorted(fields),limits=dict(depth=32,edges=4096,records=4096))
assert all(p[k]==v for k,v in summary.items())
assert d['schema']['id']==summary['profile']
expected=dict(**summary,fields=ancestor['schema']['fields'],records=rows,rules=rules,routing=route)
replay=enc(expected)
assert h(replay).encode() in git[extra[0]]
assert replay==(base/'structure.json').read_bytes()==(out/'mi-projection-five.json').read_bytes()
citation=json.loads((out.parents[1]/'records/dependency/mi-structural-map-inventory--2.json').read_bytes())['citation']
assert citation['start']==0 and citation['end']==len(replay) and citation['sha256']==h(replay)
claim=json.loads((out.parents[1]/'records/claim/mi-structural-map--2.json').read_bytes())
src=json.loads((out.parents[1]/'records/source/mi-projection-five--1.json').read_bytes())
assert claim['scope']==src['scope'] and claim['scope']['commit']==commit and claim['scope']['target']==claim['value']==h(replay)
assert src['locator']=='urn:sha256:'+h(replay) and src['artifact']['sha256']==src['captured_sha256']==h(replay)
tests={}
def challenge(name,change):
    candidate=json.loads(replay)
    change(candidate)
    assert enc(candidate)!=replay
    tests[name]=h(enc(candidate))
k=next(k for k in rows if len(graph[k])>1)
j=next(j for j in rows if j!=k and j!=specid)
challenge('alias collision',lambda x:x['records'][k].update(aliases=rows[j]['aliases']))
challenge('change label',lambda x:x['records'][k].update(label=rows[j]['label']))
challenge('reorder prerequisites',lambda x:x['records'][k]['links'].reverse())
challenge('edge revision four',lambda x:x['records'][k]['links'][0].update(revision=4))
challenge('wrong body',lambda x:x['records'][k]['facts'].update(body_sha256=rows[j]['facts']['body_sha256']))
challenge('retain prior claim revision',lambda x:x['records'][specid]['bindings']['methods'].update({'authority-search':'1'}))
challenge('insert structural policy',lambda x:x['records'][specid]['bindings']['state'].update({policy:'5'}))
challenge('wrong comparison order',lambda x:x['rules']['compare']['fields'].reverse())
challenge('alter minimum',lambda x:x['rules']['select']['expression']['lte'].reverse())
challenge('omit shared prerequisite',lambda x:x['routing']['participants'].remove(specid))
challenge('wrong method target',lambda x:x['routing']['targets'].update(duration=targets['proportion']))
challenge('extraneous capability',lambda x:x['records'][next(i for i in sorted(rows) if i not in participants)].update(operations=rows[specid]['operations']))
challenge('wrong computation pin',lambda x:x['routing']['implementation'].update(sha256=sem[1]['sha256']))
report=dict(source=commit,engine=engine,script_sha256=h(Path(__file__).read_bytes()),
  inputs={f.name:h(f.read_bytes()) for f in [previous,base/'foundation.zip',base/'library.zip',base/'resolution.json']},
  reconstruction='Read the pinned third archive for labels, link sequence, embedded record schema and common queries. Group specification uses by selector, assign claim revisions by body field, and recompute facts from canonical bytes. Derive capabilities by topological union of prerequisite sets. Check implementation and registry inputs against Git blobs. Compare sorted compact UTF-8 JSON with one LF against the complete citation.',
  counts=dict(records=len(rows),aliases=len(aliases),links=sum(map(len,graph.values())),participants=len(participants),queries=len(rules),targets=len(targets),claims=len(spec['bindings']),successors=len(changed),uses=sum(len(v['uses']) for v in spec['bindings'].values()),fields=sum(len(v['bindings']) for v in rows.values()),field_claim_pairs=sum(len(m) for v in rows.values() for m in v['bindings'].values())),
  exact_bytes=len(replay),sha256=h(replay),sections={k:h(enc(v)) for k,v in expected.items()},inclusive_closures={name:sorted(closure[k]) for name,k in targets.items()},
  challenges='Each deliberate change produced different canonical bytes. These comparisons do not exercise the reader or validate release behavior.',
  modified_sha256=tests)
print(report['counts'],h(replay),len(tests))
(out/'mi-structural-map-five-replay.json').write_bytes((json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
