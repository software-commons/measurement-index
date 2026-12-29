"""Independent pre-packet predictions, limited to the supplied cases."""
import json, hashlib
from pathlib import Path
from fractions import Fraction as F
from math import ceil
base=Path(__file__).resolve().parent
questions=json.loads((base/'reference-questions.json').read_bytes())
def number(x):
    return F(int(x['numerator']),int(x['denominator']))
def predict(k,raw):
    r=raw.get('request',raw)
    if k[0] in 'cp':
        frame=set(r['opportunities'])
        eligible=set(r['sets'][0]['included'])
        if not eligible<=frame: return 'invalid'
        if not r['closure']['closed']:return 'insufficient'
        if k.startswith('c'):return str(len(eligible))
        s=r['sets'][2]
        yes=set(s['included'])
        if not yes<=eligible:return 'invalid'
        if s['pending']:return 'insufficient'
        return str(F(len(yes),len(eligible))) if eligible else 'undefined'
    if k.startswith('d'):
        if not r['aligned']:return 'insufficient'
        if r['end'] is None:return 'censored >= '+str(number(r['censor'])-number(r['start']))
        span=number(r['end'])-number(r['start'])
        return 'invalid' if span<0 else str(span/(1000 if r['target']=='s' else 1))
    if k.startswith('e'):
        supports={s:[(number(i['start']),number(i['end'])) for i in v['intervals']] for s,v in r['subjects'].items()}
        exposure=F()
        for intervals in supports.values():
            edges=sorted({t for interval in intervals for t in interval})
            exposure+=sum(b-a for a,b in zip(edges,edges[1:]) if any(l<=a and b<=h for l,h in intervals))
        assert exposure==number(r['exposure'])
        for event in r['events']:
            if not any(l<=number(event['time'])<h for l,h in supports[event['subject']]):return 'invalid'
        if r['capture_gap']:return 'insufficient'
        return str(len({ev['id'] for ev in r['events']})/exposure) if exposure else 'undefined'
    if k.startswith('j'):
        left=r['left']
        codes=set(left['ratings'].values())
        if codes-set(raw['manual']['categories']):return 'invalid'
        if len(codes)>1:return 'conflict'
        if left['panel'].keys()!=left['ratings'].keys():return 'insufficient'
        return codes.pop()
    n=len(r['eligible'])
    if len(set(r['eligible']))!=n:return 'invalid'
    if not n:return 'undefined'
    if set(r['eligible'])!=r['values'].keys():return 'insufficient'
    seq=sorted((number(v),i) for i,v in r['values'].items())
    if k.startswith('m'):return str(sum(v for v,i in seq)/n)
    p=number(r['probability'])
    if not 0<=p<=1:return 'invalid'
    rank=max(1,ceil(n*p))
    v,i=seq[rank-1]
    return f'{v} rank {rank} id {i}'
predictions={k:predict(k,d['request']) for k,d in questions.items()}
assert len(predictions)==38
if __name__=='__main__':
    print(predictions)
# Post-prediction comparison
import sys,csv
sys.path.insert(0,str(Path.cwd()))
from research.reference_replay import replay
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def digest(x):return sha(canon(x))
raw=Path(__file__).read_bytes()
prefix=raw.split(b'# Post-prediction comparison')[0]
assert sha(prefix)=='2640e8e765eb0a0a5434336d6fb87e59f0e7d7635a7fd8056e5ab2afc87fc228'
assert sha((str(predictions)+'\r\n').encode())=='278df4a59bb256805efbfcd701fcb58d5161f91e16b20c3847c58f230626c3cb'
packet=(base/'reference-packet.json').read_bytes()
p=json.loads(packet)
assert canon(replay())==packet
assert p['scope']=='synthetic-only' and p['qualification'] is p['selection'] is None and not p['failed']
assert digest(p['candidates'])=='743817ced1c17341d89dc2d78dc555cba819e0035350b06cebd31d0d8826f5ca'
assert digest({k:v['request'] for k,v in questions.items()})=='ff9b27696f2b5862d86a7af4a9a50dfdb8412b2e3511b6d8aecaf3a2141b9cca'
files={}
def read(path):
    data=Path(path).read_bytes()
    files[str(path)]=sha(data)
    return data
for f in ['reference_replay.py','reference_inputs.py','references.psv','reference_inventory.py']:
    read('research/'+f)
answers=read('research/reference-predictions.psv')
assert sha(answers)==p['answers']
rows=list(csv.DictReader(answers.decode().splitlines(),delimiter='|'))
oracle={r['id']:r for r in rows}
assert questions.keys()==oracle.keys()==p['cases'].keys() and len(rows)==38
links=0
for name,info in p['candidates'].items():
    doc=json.loads(read(f'registry/candidates/reference/{name}.json'))
    assert doc['id']==name and digest(doc)==info['sha256'] and info['admission']=='inspection-only'
    assert all(info[k]==doc[k] for k in ['revision','operations','evidence'])
    for item in doc['evidence']:
        c=item['claim']
        data=read(f"sces/records/claim/{c['id']}--{c['revision']}.json")
        assert sha(data)==c['sha256']
        assert all(json.loads(data)[k]==c[k] for k in ['id','revision'])
        links+=1
results={}
for k,row in p['cases'].items():
    assert all(questions[k][f]==row[f] for f in questions[k])
    assert row['definition']==p['candidates'][row['reference']]['sha256']
    assert row['request_digest']==digest(row['request'])
    assert row['prediction']==oracle[k] and row['matched'] and oracle[k]['reason']
    r=row['result']
    outcome=r['status']
    if outcome=='conditional':
        outcome=r['value'] if k.startswith('j') else str(number(r['value']))
        assert oracle[k]['status']=='known' and (oracle[k]['value']==outcome if k.startswith('j') else F(oracle[k]['value'])==F(outcome))
        if k.startswith('q'):
            assert len(set(r['ranks']))==len(set(r['contributors']))==1
            outcome+=f" rank {r['ranks'][0]} id {r['contributors'][0]}"
    else:
        assert 'value' not in r and oracle[k]['status']==outcome and oracle[k]['value']=='-'
        if k=='d5':
            assert outcome=='insufficient'
            outcome='censored >= '+str(number(r['lower_bound']))
    results[k]=dict(predicted=predictions[k],observed=outcome,match=predictions[k]==outcome,request=row['request_digest'],result=digest(r),diagnostic=r.get('diagnostic'))
diff=[k for k,d in results.items() if not d['match']]
print(diff,links,len(files),sha(packet))
assert diff==['d6']
record=dict(scope='synthetic-only, pre-seal',frozen_script=sha(prefix),frozen_output=sha((str(predictions)+'\r\n').encode()),questions=sha((base/'reference-questions.json').read_bytes()),packet=sha(packet),files=files,links=links,cases=results,discrepancies=diff,byte_replay=True,selection=None,qualification=None)
(base/'reference-reexecution.json').write_bytes(canon(record))
