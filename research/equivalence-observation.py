"""Read-only evidence check for the pinned local pair. Optional --cold tests only phase one."""
import sys
if not __debug__:
    raise SystemExit('Run without optimization')
if sys.argv[1:] not in ([], ['--cold']):
    raise SystemExit('Optional --cold only')
partial = bool(sys.argv[1:])
import json, pathlib, hashlib, zipfile, io
P = pathlib.Path(__file__).resolve().parent / 'paired-3efb23b'

def unique(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)

def read(p):
    return json.loads(p.read_bytes(), object_pairs_hook=unique)

def h(b):
    return hashlib.sha256(b).hexdigest()

def enc(x):
    return (json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':')) + '\n').encode()

def pin(x):
    return h(enc(x))

# Independently transcribed from integrated_shadow.OUTPUTS and scoped_review.ARCHIVE.
pins = dict(
    branches='f0ecfafd2418688ea11c913e16c542121feb5e641f5e5f5b5e2b105c2518ab25',
    candidate='815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b',
    comparison='e78ef2ba23fa871eeeecd1c07a0f78f6634d6a367acf2b6d0b81768a8ebd252c',
    consumer='a949f8b0cce79bbb5d8a42c5732f2a86a8b51ac7725aac0ef68a299fa3fbbea6',
    inputs='1bbe1bd43ace400e41e416259bef41c74aaaff497d821ba42520412a539595ad',
    plan='18db2a5f86ca000cc62657f8ad1be0fd0dd0bdbbdedd2cee4ed7298424296109',
    previous='45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c',
    receipt='a914d0f5d3fd399ac6238accef90eaa8cc33b13ed264816c8b01c48b1c7c534e',
    references='edbd620e691bf7f6e1a832adde110fc2e024e411719f557e29ba9d9c24158e46',
    resolution='78244d15a2bdb1569f90d833f254c148fa0bff68e47a72063191cb98673a6e09',
    review='13e80ce6801ca1a7a8d84a7eb08fd7657db860d8475d32cea4e264595153fee8'
)
chain = dict(authorization=None)

def sp(x):
    return h((json.dumps(x, sort_keys=True, ensure_ascii=False, indent=2) + '\n').encode())

def names(p):
    return {f.name for f in p.iterdir()}
required = set('previous candidate consumer inputs plan branches references resolution receipt comparison review'.split())
if not partial:
    assert names(P) == {'cold', 'warm', 'complete.json'}
allfiles = {}
for i, phase in enumerate(['cold'] if partial else ['cold', 'warm']):
    p = P / phase
    assert names(p) == {'full', 'trial', 'registry.json', 'summary.json'}
    r = read(p / 'registry.json')
    s = read(p / 'summary.json')
    res = r['result']
    m = r['inputs']
    g = r['snapshot_graph']
    t = r['shadow']
    print(phase, h((p / 'registry.json').read_bytes()), h((p / 'summary.json').read_bytes()), s['instant'], s['registry'])
    assert res['ok'] and enc(res) == enc(r['alternate']) and (pin(res) == s['registry'] == r['sha256'])
    assert pin(m) == s['manifest'] and s['base'] == r['context']['base'] and (s['instant'] == res['time']) and (s['authorization'] == None)
    assert s['head'] == '3efb23b72535e749b7c943a9307903136ab147fe'
    chain[phase] = pin(s)
    assert enc(s) == (p / 'summary.json').read_bytes()
    assert s['log'] == h((p / 'registry.json').read_bytes()) and s['environment'] == pin(r['context'])
    assert s['base'] == 'c167f41ed328cf33d6c3343db29cd1a3e18cf30b'
    assert r['context']['policy'] == '14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce'
    assert r['context']['validator'] == 'd9cc54c045722a9449f9dcdecfa0c1a73f15e7cf14a27e8b79b56cce6157822f'
    assert s['history'] == 1440 and s['paths'] == 1336 and (s['calls'] == 2672) and (s['hits'] == 2672 * i)
    assert 'fallback' not in t and 'fallback' not in r['full'] and (not r['full']['witnesses'])
    assert r['prior_graph'] == (g if i else None)
    assert s['full_registry_ns'] == r['full']['ns'] and s['trial_registry_ns'] == t['ns']
    assert len(res['history']) == len(dict(res['history'])) == s['batch'] == t['batch'] == 1440
    for mapping in [dict(res['history']), res['files'], res['inputs']]:
        assert all((m[k] == v for k, v in mapping.items()))
    for folder in ('measurement', 'research'):
        assert all((m[folder + '/' + k] == v for k, v in s['runtime'][folder].items()))
    assert all((m['research/' + k] == v for k, v in r['context']['reader'].items()))
    rec = {k: v for k, v in m.items() if k.startswith('sces/records/') and k.endswith('.json')}
    assert len(rec) == 1336 and rec == res['inputs'] and (t['witnesses'] == (rec if i else {})) and (s['schemas'] == len(t['witnesses']))
    assert res['schema'] == ([['adoption', 'sces/adoption.json']] + [[k.split('/')[2], k] for k in sorted(rec)]) * 2
    assert bool(i) == r['exercised'] and bool(r['changed']) != bool(i)
    order = [k.split('/')[1] for k in res['checks'] if k.startswith('investigation/')]
    assert res['checks'] == ['registry', 'history-and-publication', 'eligible', 'edition-screen', 'coverage', 'decision-basis'] + ['investigation/' + k for k in order]
    assert r['changed'] == ([] if i else sorted(['context', 'policy', 'membership', 'registry', *rec, *('schema/' + k for k in rec)]))
    for lane in ['full', 'shadow']:
        calls = []
        for j, stage in enumerate(['registry', 'eligible']):
            for ordinal, k in enumerate(sorted(rec), 2 + j * (len(rec) + 1)):
                calls.append(dict(registry=stage, ordinal=ordinal, path=k, kind=k.split('/')[2], sha256=rec[k], action='reuse' if i and lane == 'shadow' else 'check'))
        assert enc(calls) == enc(r[lane]['calls'])
    # Rebuild dependency certificates in the observed topological order.
    cert = {}
    shared = {k: v for k, v in m.items() if k.startswith(('sces/', '.github/')) or '/' not in k or (k.startswith('research/') and k.endswith('.py')) or (k in ('docs/governance.md', 'research/claim-links.psv'))}
    common = sp(dict(files=shared, context=r['context'], layout=1))
    assert len(order) == len(g) == 37 and set(order) == g.keys() == res['snapshots'].keys()
    for k in order:
        n = g[k]
        x = res['snapshots'][k]
        assert n['common'] == common and sp(x) == n['expected'] == res['decisions'][k]['basis']
        assert n['parents'] == res['coverage'][k]['premises'] and x['question'] == res['coverage'][k]
        assert x['assignments'] == {a: row['premises'] for a, row in res['coverage'].items() if a.startswith(('search/', 'gap/')) and k in row['premises']}
        assert x['files'] == n['files'] and x['subject'] == k
        assert all((sp(x[a]) == n[a] for a in ('question', 'assignments')))
        assert all((m[a] == b for f in ('files', 'records') for a, b in x[f].items()))
        assert all((m[a] == b['sha256'] for a, b in x['artifacts'].items()))
        cert[k] = sp(dict(node=n, parents={a: cert[a] for a in n['parents']}))
    cold = dict(invalidated=sorted(g), rebuilt=order, reused={})
    assert r['full']['investigations'] == cold
    assert t['investigations'] == (dict(invalidated=[], rebuilt=[], reused=cert) if i else cold)
    assert s['rebuilt'] == t['investigations']['rebuilt'] and s['reused'] == sorted(t['investigations']['reused'])
    out = {k: v for k, v in res.items() if k != 'time'}
    assert s['semantic'] == h(json.dumps(out, sort_keys=True, separators=(',', ':')).encode())
    print('semantic', s['semantic'], 'manifest', s['manifest'], 'coverage', len(res['coverage']), 'eligible', len(res['eligible']))
    print('common semantic', pin(out), 'runtime', pin(s['runtime']), 'durations', s['full_registry_ns'], s['trial_registry_ns'], s['full']['ns'], s['trial']['ns'])
    # Compare every result field except assessment time across the two phases.
    scope = enc([out, m, g, r['context'], s['runtime']])
    if not i:
        baseline = scope
    assert scope == baseline
    for lane in ('full', 'trial'):
        f = p / lane
        assert names(f) == required | {'summary.json'}
        u = read(f / 'summary.json')
        assert u == s[lane] and u['error'] == None and (u['outputs'].keys() == required)
        assert enc(u) == (f / 'summary.json').read_bytes() and u['outputs'] == pins
        for a in required:
            raw = (f / a).read_bytes()
            assert h(raw) == u['outputs'][a] and allfiles.setdefault(a, raw) == raw
            if a in ('candidate', 'previous', 'consumer'):
                z = zipfile.ZipFile(io.BytesIO(raw))
                d = json.loads(z.read('knowledge.json'), object_pairs_hook=unique)
                assert len(z.namelist()) == 1 + len(d['attachments']) and set(z.namelist()) == set(d['attachments']) | {'knowledge.json'}
                assert all((h(z.read(k)) == v for k, v in d['attachments'].items()))
                if a == 'candidate':
                    rc = read(f / 'receipt')
                    assert h(raw) == rc['archive'] and len(raw) == rc['size'] and (h(z.read('knowledge.json')) == rc['knowledge'])
                    assert d['edition'] == rc['edition'] and d['source'] == rc['source'] and (rc['resolution'] == u['outputs']['resolution'])
            else:
                read(f / a)
if not partial:
    assert enc(chain) == (P / 'complete.json').read_bytes()
    print('marker', pin(chain))
else:
    print('COLD ONLY')
print('verified', len(allfiles), pin(s['full']['outputs']))
