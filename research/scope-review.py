from pathlib import Path
import json, zipfile, hashlib, collections, csv, re
work=Path(__file__).resolve().parent
data=work/'paired-3efb23b'/'cold'
full=data/'full'
research=work/'measurement-index'/'research'
l=json.loads((data/'registry.json').read_bytes())['result']['decisions']
inputs, r, c, f=[json.loads((full/x).read_bytes()) for x in ('inputs','resolution','branches','references')]
h=lambda raw:hashlib.sha256(raw).hexdigest()
def digest(x):
    return h((json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode())
if not __debug__:
    raise SystemExit('Run without optimization')
assert h((data/'registry.json').read_bytes())=='bb334ec03a4470b34c407f97a50cecfc0f8da7a9d2a45bf11081f13e480554c5'
assert digest(inputs)==r['inputs']=='1bbe1bd43ace400e41e416259bef41c74aaaff497d821ba42520412a539595ad'
assert digest(c)==r['branches']=='f0ecfafd2418688ea11c913e16c542121feb5e641f5e5f5b5e2b105c2518ab25'
assert digest(f)==r['references']=='edbd620e691bf7f6e1a832adde110fc2e024e411719f557e29ba9d9c24158e46'
assert digest(r)=='78244d15a2bdb1569f90d833f254c148fa0bff68e47a72063191cb98673a6e09'
assert h((full/'candidate').read_bytes())=='815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b'
branches=set('supported counterexample missing malformed unsupported unauthorized'.split())
def table(name):
    return csv.DictReader((research/(name+'.psv')).read_text(encoding='utf-8').splitlines(),delimiter='|')
def refs(text):
    parts=re.split(r'[^0-9A-Za-z\u2013]+',text)
    out=set()
    for part in parts:
        if re.fullmatch('[A-Z]|[0-9]{2}',part):
            out.add(part)
        elif '\u2013' in part:
            a,b=map(int,part.split('\u2013'))
            out.update('%02d'%k for k in range(a,b+1))
    return out
base={}
for line in (research/'charter.md').read_text(encoding='utf-8').splitlines():
    if re.match(r'^\| (?:[A-Z]|[0-9]{2}) \u00b7 ',line):
        key=line.split()[1]
        base[key]=refs(line.split('|')[2]) if key.isalpha() else set()
for line in (research/'reconciliation.md').read_text(encoding='utf-8').splitlines():
    if re.match(r'^\| [0-9]+ ',line):
        base['gap/'+line.split()[1]]=refs(line.split('|')[2])
for row in table('search'):
    base['search/'+row['id']]=refs(row['premises'])
for row in table('operations'):
    for op in row['members'].split():
        base['op/'+op]=set(row['requires'].split())
        for b in branches:
            base['op/'+op+'/'+b]={'op/'+op}
for row in table('references'):
    base['ref/'+row['key']]=set(row['premises'].split())|{'op/'+k for k in row['operations'].split()}
assert base=={k:set(row['premises']) for k,row in l.items()}
parents={k:v.copy() for k,v in base.items()}

for k,row in l.items():
    if k.startswith('ref/'):
        for p in row['premises']:
            if p.startswith('op/'):
                parents[k].update(p+'/'+b for b in branches)
assert len(parents)==584 and all(v<=parents.keys() for v in parents.values())
def close(seeds):
    seen=set(seeds)
    assert seen<=parents.keys()
    while True:
        extra={n for n,ps in parents.items() if ps&seen}-seen
        if not extra:
            return seen
        seen.update(extra)
def typ(k):
    return ('branch' if k.count('/')==2 else k.split('/')[0] if '/' in k else 'subject')
def report(label,nodes):
    print(label,len(nodes),digest(sorted(nodes)),sorted(collections.Counter(map(typ,nodes)).items()))
narrow={(ref,path) for ref,row in f['references'].items() for path,use in row['uses'].items() if use['decision']=='narrow'}
assert len(narrow)==20 and narrow=={(u['reference'],path) for path,row in r['claims'].items() for u in row['uses'] if u.get('decision')=='narrow'}
seed={k for k,_ in narrow}
assert len(r['withheld'])==35
for u in r['withheld']:
    if 'subject' in u:
        seed.add(u['subject'])
    else:
        seed.add(u['operation'])
        if u.get('branch') in branches:
            seed.add(u['operation']+'/'+u['branch'])
        else:
            assert u.get('branch')=='conflict' or u['role']=='opening'
print('changed roots', sorted(seed))
challenge=close({'21'})
amend=close({'08','I'})
usage=close(seed)
report('challenge',challenge)
report('amend',amend)
report('direct',seed)
report('usage',usage)
report('union',usage|challenge)
report('overlap',usage&challenge)
report('remaining',parents.keys()-usage-challenge)
report('old closures affected',{k for k in usage if l[k].get('basis')})
snap=json.loads((data/'registry.json').read_bytes())['result']['snapshots']
with zipfile.ZipFile(full/'candidate') as z:
    body={row['selector']:row for row in [json.loads(z.read(k)) for k in z.namelist() if k.startswith('measurement/records/')]}
assert len(body)==116
bindings=body['specification']['bindings']
for k in ('08','I'):
    previous=l[k]['basis']
    assert body[k]['previous_basis']==previous
    assert h(body[k]['finding'].encode())==r['revisions'][k]['proposed']
    expected=digest(dict(previous=previous,resolution=digest(r),finding=r['revisions'][k]['proposed'],claims=r['slots'][k]))
    assert expected==body[k]['basis']
    print(k,previous,expected)
for k in ('I','D','M','S'):
    assert snap[k]['parents']['08']==l['08']['basis']!=body['08']['basis']
assert set(bindings)==set(r['claims'])
positions={(path,u['original_index']) for path,v in bindings.items() for u in v['uses']}
withheld={(u['path'],u['original_index']) for u in r['withheld']}
assert len(positions)==2359 and len(withheld)==35 and not positions&withheld
assert positions|withheld=={(path,j) for path,v in inputs['claims'].items() for j in range(len(v['uses']))}
for path,v in bindings.items():
    for u in v['uses']:
        before=inputs['claims'][path]['uses'][u['original_index']]
        if 'subject' in u:
            s=u['subject']
            assert before['subject']==s and u['basis']==body[s]['basis']
        elif 'reference' in u:
            ref=u['reference']
            assert u['prior_definition']==before['definition']==body[ref]['prior']['canonical']
            assert u['definition']==body[ref]['sha256']
        else:
            assert before['control']==u['control'] and before['role']==u['role']
diagnostics={c['controls'][k]['operation']+'/'+c['controls'][k]['branch'] for k in c['diagnostics']}
assert len(diagnostics)==30 and all(d['agreement']=='class-only' and d['release_decision'] is None for d in c['diagnostics'].values())
report('diagnostic targets',diagnostics)
report('diagnostic closure',close(diagnostics))
print('diagnostic references', sorted(x for x in close(diagnostics) if x.startswith('ref/')))
disagreements=[(k,t) for k,v in f['references'].items() for t,row in v['cases'].items() if not row['match']]
assert disagreements==[('ref/duration','d6')]
print('old decisions affected',sorted(k for k in usage if l[k].get('basis')))
print('remaining outside all screens',len(parents.keys()-usage-challenge-close(diagnostics)))
assert len(c['operations'])==70 and len(c['controls'])==573
controls=set()
for name, entry in c['operations'].items():
    assert set(entry['premises'])==base[name]
    assert set(entry['branches'])==branches | (set() if entry['supplement'] else {'conflict'})
    for key,rows in entry['branches'].items():
        assert rows and len(set(rows))==len(rows) and not controls.intersection(rows)
        for t in rows:
            assert c['controls'][t]['operation']==name and c['controls'][t]['branch']==key
            assert r['controls'][t]==body[name]['controls'][t]
        controls.update(rows)
assert controls==set(c['controls'])==set(r['controls'])
print('controls without retained role',collections.Counter(row['branch'] for row in r['controls'].values() if not any(row['roles'].values())))
