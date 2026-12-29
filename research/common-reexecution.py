from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json, zipfile, subprocess
import commons_engine as ce
root=Path(__file__).resolve().parent
def pin(name, digest):
    path=root/name
    assert sha256(path.read_bytes()).hexdigest()==digest
    return path
baseline=json.loads(pin('proposal-baseline/common.json','db56fa4f5bff1fbc64a7d12c96b33a65a7f70bcc9a0309664e0de1e0dec47059').read_bytes())['raw']
pin('projection-adverse.md','caa75d1d13b03d10aeafbdad78350fa0972560b6df08461d716664a968e166e1')
pin('commons-policy/docs/standards/INTERPRETATION_1.md','05f84195ba676192d8f8932dfe0b6d80e96176a9313fb92b5f3261a883e4ba5b')
archive=pin('mi-candidate-second.zip','45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c')
doc=json.loads(zipfile.ZipFile(archive).read('knowledge.json'))
cases=json.loads(pin('second-cases.json','f36035c920fb19c405182ca8f3ce31ff9cf30d786a4acd956f4ea0da0730f9c4').read_bytes())
requests=json.loads(pin('common-inputs.json',baseline['inputs_sha256']).read_bytes())
assert ce.VERSION==baseline['engine']=='1.1.1'
assert subprocess.check_output(['git','-C',root/'engine','rev-parse','HEAD']).decode().strip()==baseline['required_engine_commit']
def sources(p):
    return {f.name:f.read_bytes() for f in sorted(p.glob('*.py'))}
src=sources(root/'engine/commons_engine')
assert src==sources(Path(ce.__file__).parent)
assert sha256(b''.join(src.values())).hexdigest()=='0398babd32a421797ae123ac137804df4b9a866f562eff4faca1437a523d826d'
def run(document,operation,arguments):
    try:
        phase='open'
        engine=ce.Engine(document)
        phase='run'
        return engine.run(operation,**arguments)
    except (ce.DataError,ce.UnsupportedOperation) as err:
        return dict(diagnostic=str(err),phase=phase,status='unsupported' if isinstance(err,ce.UnsupportedOperation) else 'invalid',unknown=[],value=None)
inputs={}
results={}
for case in cases:
    if case['case']!='positive': continue
    op=case['operation']
    for variant in ['extra','insufficient','unsupported','special']+(['remote'] if op=='direct' else []):
        k=deepcopy(doc)
        args=case['inputs'].copy()
        definition=k['rules']['operations'][op]
        kind=definition['kind']
        rows={r['id']:r for r in k['records']}
        if variant=='extra': args['unexpected']=True
        elif variant=='insufficient': k['evidence']['authority-'+kind]['status']='insufficient'
        elif variant=='unsupported':
            k['requires'][k['requires'].index(kind)]=definition['kind']='unfamiliar'
            k['requires'].sort()
        elif op=='lookup':
            args['id']='duplicate'
            for row in k['records'][:2]: row['aliases'].append('duplicate')
        elif op=='find': args['query']='*'
        elif op=='direct':
            link=rows[args['id']]['links'][0]
            link['external']=dict(dataset='external',edition='1.0.0',digest='a'*64)
            if variant=='remote': link['relation']=definition['relation']='remote'
        elif op=='closure':
            start=rows[args['id']]
            assert any(x['id']=='d4e0cdac9e5d427a89481a5521905b06' for x in start['links'])
            rows['d4e0cdac9e5d427a89481a5521905b06']['links'].append(dict(id=start['id'],relation='needs',evidence=['mi-local-structure']))
        else:
            target={'compare':args.get('right'),'select':k['records'][0]['id'],'check':args.get('id')}[op]
            rows[target]['facts']['revision']['value']=None
        inputs[op,variant]=(ce.digest(ce.encode(k)),args)
        results[op,variant]=run(k,op,args)
raw={name:run(**request) for name,request in requests.items()}
assert len(results)==29 and len(raw)==49

controls=baseline['controls']
def equal(a,b): return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)
for name,v in raw.items():
    assert equal(v,controls[name]['actual']),name
    if name.startswith('op/compare') and v.get('value'):
        assert list(v['value'])==requests[name]['document']['rules']['operations'][requests[name]['operation']]['fields']
challenges=json.loads(pin('common-challenges.json','92613f5db9255d8bb7053f40ba1269d043fd15c33265ff0d1074f1033de278b2').read_bytes())['runs']
for name,row in challenges.items():
    key=row['operation'],dict(counterexample='special',malformed='extra',missing='insufficient',unsupported='unsupported',external='remote')[name.split('/')[-1]]
    v=results[key]

    assert inputs[key]==(row['document'],row['inputs']),name
    assert equal(v,row['response']),name
assert len(challenges)==29
assert list(results['compare','special']['value'])==doc['rules']['operations']['compare']['fields']
for v in [*raw.values(),*results.values()]:
    if 'identity' in v: assert v['identity']['approval'] is None
for group in [raw,results]:
    print(len(group), 'matched',sum('phase' in v for v in group.values()),'refusals')
for key in [('check','special'),('select','special'),('direct','remote'),('lookup','insufficient')]:
    v=results[key]
    print(key,str(v['value'])[-230:],str(v['unknown'])[:180])
