"""From measurement-index run ../mi-env/Scripts/python.exe -B ../control-reexecution.py"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import sys, json, subprocess

assert sys.dont_write_bytecode and __debug__
sys.path.insert(0, str(Path.cwd()))
import commons_engine as engine

pins = {'.':'aedd48afebb54520401f9c501927f84f1857f50f',
        '../engine':'a86b40ced8a6c064b47033a14bcfcbd16f16a35f',
        '../sces':'ab26f278422772f2d9e5d4dd016407d14372a710',
        '../commons-policy':'efaa64cf272f219f03ea78433f0db3d05182d8a3'}
for checkout, pin in pins.items():
    git = ['git','--no-optional-locks','-C',checkout]
    assert subprocess.check_output(git+['rev-parse','HEAD']).decode().strip()==pin
    assert not subprocess.check_output(git+['status','--porcelain'])
    print(checkout,pin)
def modules(directory):
    return {p.relative_to(directory):p.read_bytes() for p in directory.rglob('*.py')}
installed = Path(engine.__file__).parent
assert engine.VERSION=='1.1.1' and installed.is_relative_to(Path('../mi-env').resolve())
assert modules(installed)==modules(Path('../engine/commons_engine'))
print(installed,engine.VERSION,len(modules(installed)))

from research import operation_reconciliation as rec, conflict_replay
run = rec.operation_briefs.report()
reports = rec.packets(run, rec.assess(rec.ROOT.parent, Path('../sces')))
register = rec.reconcile(run,reports)
extra = conflict_replay.report()

def canonical(obj):
    return (json.dumps(obj,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def compare(obj, path=None):
    raw = canonical(obj)
    fingerprint = sha256(raw).hexdigest()
    print(path or 'supplement',len(raw),fingerprint)
    if path:
        assert raw==Path(path).read_bytes()
    return fingerprint
for name,obj in dict(briefs=run,**reports).items():
    compare(obj, '../proposal-baseline/'+name+'.json')
doc = Path('research/operation-reconciliation.md').read_text(encoding='utf8')
assert compare(register,'../operation-reconciliation.json') in doc
assert compare(extra) in doc and len(canonical(extra)) == 28001
print('tested failed ungraded',run['tested'],run['failed'],run['ungraded'])
controls = register['controls']
operations = register['operations']
regular = set('supported counterexample missing malformed unsupported unauthorized'.split())
assert set(operations)==set(run['briefs'])
inventory = {}
for family,report in reports.items():
    rows = report['raw']['controls'] if family=='common' else report['receipts']
    assigned = {k:v for k,v in controls.items() if v['family']==family}
    assert rows.keys()==assigned.keys()
    for key,row in rows.items():
        assert row['matched'] is True and sha256(canonical(row)).hexdigest()==assigned[key]['receipt']
    subjects = {v['operation'] for v in assigned.values()}
    pairs = {(v['operation'],v['branch']) for v in assigned.values() if v['branch']!='conflict'}
    assert pairs=={(op,b) for op in subjects for b in regular}
    inventory[family]=(len(subjects),len(pairs),len(rows))
    print(family,inventory[family])
assert inventory==dict(common=(7,42,49),sample=(8,48,80),scalar=(15,90,136),series=(28,168,224),coordinate=(12,72,84))
assert len(operations)==70 and len(controls)==573
assert {v['operation'] for v in controls.values()}==operations.keys()
conflicts = Counter(v['operation'] for v in controls.values() if v['branch']=='conflict')
assert len(conflicts)==56 and sum(conflicts.values())==57
print('direct',conflicts.most_common(1))
assert operations.keys()-conflicts.keys()=={'op/'+k for k in extra['cases']}
print('supplement',Counter((x['boundary'],x['actual']['status']) for x in extra['cases'].values()))
print('lossy',extra['cases']['count']['isolated']['value'])
print('origins',Counter(v['origin'] for v in controls.values()))
print('branches',Counter(v['branch'] for v in controls.values()))
print('boundary',Counter(v['boundary'] for v in controls.values()).most_common(4))
assert register['discrepancies'].keys()=={k for k,v in controls.items() if v['origin']=='developer'}
print('discrepancies',Counter((d['agreement'],d['observed_path'],d['predicted_path']) for d in register['discrepancies'].values()))
print('selections approvals',register['selected_branches'],register['approved_operations'])
