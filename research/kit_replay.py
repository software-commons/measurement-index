"""Reviewer replay adapted to explicit input paths and original source trees."""
from hashlib import sha256
import sys, subprocess, tempfile
if not __debug__:
    raise ValueError("disable optimization")
hashbytes=lambda raw:sha256(raw).hexdigest()
from pathlib import Path
from zipfile import ZipFile
import json, io

kit, archive, engine = [Path(p).resolve(strict=True) for p in sys.argv[1:]]
repo = Path(__file__).resolve().parents[1]
assert hashbytes(kit.read_bytes())=='a5ef96efb6f4ffa499ee966a9423f184d91cb971df079143ffc4b7db5997fbd2'
assert hashbytes(archive.read_bytes())=='815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b'
z=ZipFile(kit)
x=ZipFile(archive)
y=ZipFile(io.BytesIO(z.read('example/owner.zip')))
def unique(items):
    assert len(items)==len(dict(items))
    return dict(items)
def read(a,path):
    return json.loads(a.read(path),object_pairs_hook=unique)
def verify(arc,root,key):
    d=read(arc,root)
    inv=d[key]
    assert sorted(arc.namelist())==sorted([root,*inv])
    for path,pin in inv.items():
        assert hashbytes(arc.read(path))==pin
    return d
manifest=verify(z,'kit.json','files')
assert manifest['candidate']==hashbytes(archive.read_bytes())
assert manifest['stage']=='inspection-only'
catalog={}
identities={}
bodies={}
for a in (x,y):
    doc=verify(a,'knowledge.json','attachments')
    sha=hashbytes(a.read('knowledge.json'))
    profile=read(a,'measurement/profile.json')
    identities[sha]=dict(owner=profile['owner'],dataset=doc['dataset'],edition=doc['edition'],digest=sha)
    assert not profile['foundation'] if a is x else profile['foundation']==identities[foundation]
    if a is x:
        foundation=sha
    assert sorted(profile['records'])==sorted(row['id'] for row in doc['records'])
    for row in doc['records']:
        key=row['id']
        addr=sha+'/'+key
        item=profile['records'][key]
        catalog[addr]=item
        path='measurement/records/'+key+'.json'
        assert row['facts']['body_sha256']['value']==hashbytes(a.read(path))
        if a is x:
            b=read(a,path)
            assert b['selector'] not in bodies
            bodies[b['selector']]=b
assert len(catalog)==117 and len(bodies)==116
assert sum(len(r['links']) for r in catalog.values())==511
claims=bodies['specification']['bindings']
assert len(claims)==218
assert sum(len(v['uses']) for v in claims.values())==2359
refs=sorted(k for k,v in bodies.items() if v['kind']=='reference')
assert len(refs)==7
pending=sorted(k for k,v in bodies.items() if v['kind']=='theory' and v['basis'] is None)
assert pending==['21']
root,=[addr for addr in catalog if not addr.startswith(foundation+'/')]
calls={}
edges=0
def visit(addr,ancestors):
    global edges
    assert addr not in ancestors
    if addr in calls: return
    item=catalog[addr]
    calls[addr]=sorted(item['operations']) if addr==root else ['inspect']
    assert set(calls[addr])<=item['operations'].keys()
    for link in item['links']:
        edges+=1
        target=addr.split('/')[0]
        if link['external']:
            target=link['external']['digest']
            assert identities[target]==link['external']
        dest=target+'/'+link['id']
        assert all(link[k]==catalog[dest][k] for k in ('namespace','kind','revision'))
        if link['dependency']:
            visit(dest,ancestors | {addr})
visit(root,set())
plan=read(z,'example/plan.json')
assert plan['calls']==calls and plan['root']==root and len(calls)==19 and edges==43
assert calls[root]==['lab-duration-range']
print('catalog',len(catalog),'closure',len(calls),edges,'references',refs,'pending',pending)
with tempfile.TemporaryDirectory() as tmp:
    cmd=[sys.executable,'-I','-B','-S',str(kit),str(archive)]
    outputs=[subprocess.check_output(cmd,cwd=tmp) for _ in range(2)]
    assert outputs[0]==outputs[1]
    expected=dict(candidate=manifest['candidate'],foundation=foundation,owner=sha,
                  status='unqualified',admission='withheld',outcome='unauthorized',
                  missing=dict(semantics='unsupported-interpretation',computations='unsupported-computation'),
                  records=116,references=refs,claims=218,uses=2359,pending=pending,
                  plan=hashbytes(z.read('example/plan.json')),calls=calls,edges=edges)
    assert json.loads(outputs[0],object_pairs_hook=unique)==expected
    print('verified',hashbytes(outputs[0]))
    assert not list(Path(tmp).iterdir())

import re,posixpath

for line in z.read("sources.psv").decode().splitlines()[1:]:
    path,pin=line.split("|")
    upstream = engine if path.startswith("commons_engine/") or path in ("NOTICE", "LICENSE") else repo
    raw = (upstream / path).read_bytes()
    if path in ("NOTICE","LICENSE"):
        path="commons_engine/"+path
    assert hashbytes(raw)==pin
    if raw!=z.read(path):
        assert path.startswith("docs/") and path.endswith(".md")
def local(name):
    return re.findall(r'\]\(([^)]*)\)',z.read(name).decode())
for name in z.namelist():
    if name.endswith(".md"):
        for link in local(name):
            if ":" not in link and not link.startswith("#"):
                assert posixpath.normpath(posixpath.join(posixpath.dirname(name),link.split("#")[0])) in z.namelist(), (name,link)
print("sources and offline links checked")
