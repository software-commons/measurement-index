# Independent scalar diagnostic check

Synthetic local behavior only. I read AGENTS.md, docs/scalar-diagnostics.md, docs/expressions.md and schemas/domain/{expression,rational}.schema.json before measurement/expression.py. I reconstructed arities from the three schema groups and locations and classes from the candidate convention. I used the reader source for the exact legacy wording and call signature. The probe uses no reader arity table, pointer helper, repository fixture or message parser.

Measurement Index 46de9a0c5f229c45d74f7615546122dc07117daf changes only docs/scalar-diagnostics.md relative to 7ca5f7fd6901d022f89816cdfb5f533a55badb5c. The Engine checkout at a86b40ced8a6c064b47033a14bcfcbd16f16a35f matches .github/workflows/domain.yml. Both trees were clean at initial inspection. Python 3.13.5 loaded commons_engine from the sibling engine checkout. This is a bounded regression check without external research, publication qualification or governance decisions.

## Findings

246 calls passed. Each failure matched the exact exception class and entire string. Three placements covered the result, argument 2 of a true conditional, and the target of a dependency with key "a: b~/q".

- 90 wrong-length arrays (one short and one long per operator and placement) and 45 overlong arrays with an unfamiliar first literal all reported DataError at the operator. The latter establish precedence over child compilation.
- 45 correct-length arrays with unfamiliar first literal and 3 standalone unfamiliar literals reported UnsupportedOperation at the payload. For example the referenced operator yielded "/definitions/a: b~0~1q/args/0/literal: type novel: type".
- 45 valid calls returned known status. The valid conditional controls omitted the unselected node from visited.
- 18 boundary controls retained distinctions for malformed Boolean payload, blank name, missing args, non-array args, unfamiliar operator and extra field.

The convention is defensible for the two checks once reached. The operation determines the required count, while args holds the supplied list. An unsupported declaration precludes interpreting the payload. The sibling type identifies the unsupported name. A malformed known Boolean can report the very same payload path with a different class and message. A colon and space inside a key or name prevent reliable delimiter parsing.

The schema excludes unfamiliar types. Here a well-formed name means a nonblank identifier within the reader's byte bound. These probes directly exercise the reader without a schema prefilter. The table should be read subject to earlier validation. For example an extra field on an otherwise recognized wrong-length operation triggers the exact-fields error first. No inference extends to arbitrary simultaneous faults, runtime failures, other versions or automatic edits.

## Replay

Run from work/measurement-index in PowerShell with the checkouts above.

```powershell
$env:PYTHONPATH='../engine'
@"
import json, sys, commons_engine
from commons_engine import DataError as D, UnsupportedOperation as U
from measurement.expression import evaluate

print(sys.version, commons_engine.__file__)
K = "a: b~/q"
T = dict(type="boolean", literal=True)
Q = dict(type="rational", literal=dict(numerator="1", denominator="1"))
X = dict(type="novel: type", literal=True)
arities = {1:"abs not", 2:"add subtract multiply divide power eq lt le gt ge and or", 3:"if"}
def check(node, cls, suffix, good=T):
    for path, result, defs in [
        ("/result", node, {}),
        ("/result/args/2", dict(op="if", args=[T,good,node]), {}),
        ("/definitions/a: b~0~1q", dict(dependency=K), {K:node})]:
        program = dict(profile="measurement/expression-scalar/1", parameters={},
                       definitions=defs, result=result)
        try:
            value = evaluate(json.dumps(program).encode(), b"{}")
        except Exception as e:
            assert type(e) is cls and str(e)==path+suffix, (program, cls, path+suffix, repr(e))
        else:
            assert cls is None and value["status"]=="known", (program,value)
            if path.endswith("/2"):
                assert path not in value["visited"]
        counts[suffix] = counts.get(suffix,0)+1
counts = {}
for n, names in arities.items():
    for op in names.split():
        a = [T if op in ("if","and","or","not") else Q]*n
        good = Q if op in "abs add subtract multiply divide power".split() else T
        for args in (a[:-1], a+[a[0]], [X]+a):
            check(dict(op=op,args=args), D, ": wrong arity", good)
        check(dict(op=op,args=[X]+a[1:]), U, "/args/0/literal: type novel: type", good)
        check(dict(op=op,args=a), None, "accepted", good)
check(X, U, "/literal: type novel: type")
check(dict(type="boolean",literal=1), D, "/literal: expected boolean")
check(dict(type=" ",literal=True), D, "/type: expected nonempty identifier")
check(dict(op="not"), D, ": expected exactly op, args")
check(dict(op="not",args=None), D, "/args: expected array")
check(dict(op="novel",args=None), U, ": unsupported operator novel")
check(dict(op="not",args=[],extra=True), D, ": expected exactly op, args")
print(counts, sum(counts.values()))
"@ | ../mi-env/Scripts/python.exe -B -
```
