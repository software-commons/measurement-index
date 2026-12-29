# Independent calculation review of aggregation-1

At 826100d1d222f33ec6f1c1e74eb656b233f86693 run the block with Python 3.13.5
and assertions enabled. Tuple positions stand for distinct IDs in ascending
order. Invalid examples deliberately use arithmetic outside the accepted
frame to test why the conditions matter. No empirical inputs are inferred.

```python
from fractions import Fraction as F
from itertools import product
from statistics import mean

def weighted(xs, ws):
    mass = sum(ws)
    if not mass:
        return None
    return sum(x * F(w, mass) for x, w in zip(xs, ws, strict=True))

def affine(x):
    return F(3, 7)*x - F(2, 5)

def winners(xs):
    ids = range(len(xs))
    return min(ids, key=xs.__getitem__), max(ids, key=xs.__getitem__)

nw = np = ne = 0
for xs in product((-2, F(1, 2), 5), repeat=4):
    for ws in product((0, F(1, 3), 2), repeat=4):
        m = weighted(xs, ws)
        if not sum(ws):
            assert m is None
            continue
        assert weighted(list(map(affine, xs)), ws) == affine(m)
        assert weighted(xs, [F(5, 9)*w for w in ws]) == m
        nw += 1
    for assignment in product((0, 1), repeat=4):
        if len(set(assignment)) < 2:
            continue
        groups = [[x for x, g in zip(xs, assignment) if g == k] for k in (0, 1)]
        assert weighted(list(map(mean, groups)), list(map(len, groups))) == mean(xs)
        np += 1
    assert winners(xs) == winners([x**3 for x in xs])
    ne += 1
assert [weighted([0,6], w) for w in [(1,1),(2,1)]] == [3,2]
assert weighted([6,1],[1,4]) == 2 != mean([6,1]) == F(7,2)
assert weighted([mean([0,6]),mean([6,0])],[2,2]) == 3 != mean([0,6,0]) == 2
assert winners([2,1]) == (1,0) and winners([1,2]) == (0,1)
assert winners([0,0]) == (0,0) and winners([3]) == (0,0)
print(nw, np, ne)

def components(xs, rows):
    return [sum(x*f for x,f in zip(xs, row, strict=True)) for row in rows]

na = 0
for xs in product((0, 12, F(5, 7)), repeat=2):
    for left in product((0, F(1,3), F(2,3), 1), repeat=2):
        right = [1-f for f in left]
        assert sum(components(xs,[left,right])) == sum(xs)
        for j in range(2):
            extra = [F(i==j, 4) for i in range(2)]
            excess = sum(components(xs,[left,right,extra])) - sum(xs)
            assert excess == F(xs[j],4) and (excess > 0) == (xs[j] > 0)
            na += 1
assert components([12],[[F(1,3)],[F(2,3)]]) == [4,8]
assert sum(components([12],[[1],[1]])) == 24
assert sum(components([12,12],[[1,0],[1,0]])) == 24
assert components([],[]) == []
print(na)
```

Observed output

```text
6480 1134 81
288
```

The first line counts positive-mass weighted cases, ordered two-group
partitions across reading tuples and extrema tests. The second counts
single-charge perturbations of complete allocations. A zero charge masks
the perturbation. Duplicating one charge while omitting another equal
charge can also preserve the total, so reconciliation must check shares
for each elementary ID. The finite examples supplement the proofs in
the review records.
