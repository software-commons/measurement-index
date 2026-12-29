# Independent finite calculation checks

Reviewed at d5b2eed6d396d06b14f9f5ef45ed9fd76fc76660 against finite-support-1.
The English definition in JCGM 200:2012, printed page 18, section 2.6 gives
the procedural setting only. The following proofs concern exact local models.

## Distinct

Reinsert each position in every one- to four-report sequence over four IDs. Check retagging and an empty frame separately.

All 1,252 insertions preserved the count. Reports a,b,b resolve to two IDs. Replacing the last b by c gives three in the enlarged eligible set.

Adding an existing ID is idempotent under set union, so intersecting with the unchanged frame preserves cardinality. An empty frame admits only the empty eligible set and gives zero. Inconsistent duplicate labels require resolution before counting.

## Share

Compare every pair of subsets of four IDs with positive eligible size. Test containment separately from the ratio.

80 contained pairs satisfied the bound. 82 noncontained pairs also passed the numeric test. For example E={0,1}, Q={2} gives 1/2.

Inclusion injects Q into E. Hence its cardinality lies between zero and the positive denominator. Equal sizes of different singletons also give one. Empty E would leave 0/0 undetermined for empty Q. An in-range result cannot validate identity linkage.

## Union

Compare raw lengths against occupied unit slots and independently test every pair for strict overlap, including touching, nested and duplicate intervals.

3,362 of 3,616 lists had positive excess, exactly the lists with an overlapping pair. The proposed three intervals occupy four slots for six units of raw length.

Scaling by a common denominator gives integer endpoints. Each occupied slot contributes once to coverage and once per covering interval to raw length. Strict excess requires and suffices for a shared slot. Scaling back preserves the comparison. Overlap means coverage by at least two entries anywhere. Empty lists have zero length.

## Exposure

Place one distinct event at the first covered tick of each subject. Vary two intervals for A and one for B. Compare both rates and test excluded right endpoints.

462 rate ties and 2,913 smaller subject-time rates. For A [0,2), B [1,3), two events at 3/2 give 1/2 against 2/3. A cannot contribute an event at 2.

After within-subject union the denominator difference for two subjects is their shared length. A positive count and positive shared length suffice for different rates. Disjoint coverage or a zero count with positive denominators gives equality. Event ownership must be retained. Neither convention is prescribed.

## Center

Vary multiplicity, signs, fractional readings, positive slopes and offsets on interval coordinates. Challenge by collapsing ties and applying a nonlinear transformation.

2,040 affine comparisons agreed. Original readings average 3 and mapped readings average 11. Collapsing ties gives 13. Squaring 1 and 3 gives mean 5 versus 4 for the squared mean.

Deviations from the mean sum to zero. The deviations of mapped readings from the mapped mean equal the old deviations times the common slope and still sum to zero. Positive sample size makes that center unique. A shifted example needs an interval scale permitting the shift. Equal weights are stipulated separately.

## Independent enumeration

Python 3.13, standard library. Integer slots represent full half-open unit cells.
The exposure loop needs only the count because each subject has nonempty support.

```python
from fractions import Fraction as R
from itertools import product, combinations
from statistics import mean
F=set(range(4))
sets=[set(c) for n in range(5) for c in combinations(F,n)]
d=0
for n in range(1,5):
 for seq in product(F,repeat=n):
  for i in seq:
   assert len(set(seq+(i,)) & F)==len(set(seq)&F)
   d+=1
print('distinct',d)
valid=miss=0
for E,Q in product(sets,repeat=2):
 if not E: continue
 r=R(len(Q),len(E))
 if Q<=E:
  valid+=1
  assert 0<=r<=1
 elif r<=1: miss+=1
print('share',valid,miss)
I=list(combinations(range(-2,4),2))
def cover(seq):
 return set().union(*(range(a,b) for a,b in seq))
o=t=0
for n in range(4):
 for seq in product(I,repeat=n):
  excess=sum(b-a for a,b in seq)-len(cover(seq))
  pair=any(max(a,c)<min(b,d) for (a,b),(c,d) in combinations(seq,2))
  assert excess>=0 and (excess>0)==pair
  o+=pair
  t+=1
print('union',t,o)
same=diff=0
for x,y,z in product(I,repeat=3):
 A,B=cover((x,y)),cover((z,))
 p,q=R(2,len(A)+len(B)),R(2,len(A|B))
 assert (p<q)==bool(A&B)
 same+=p==q
 diff+=p<q
print('exposure',same,diff)
m=0
for n in range(1,5):
 for v in product([R(-2),R(1,3),R(3),R(5)],repeat=n):
  for a,b in product([R(1,2),R(3)],[-4,0,2]):
   assert mean(a*x+b for x in v)==a*mean(v)+b
   m+=1
print('center',m)
print('original',len(set('abb')),len(set('abc')),R(1,1),len(cover([(0,3),(1,2),(2,4)])),R(2,4),R(2,3),mean([7,7,19]),mean([7,19]))
```

Observed output

```text
distinct 1252
share 80 82
union 3616 3362
exposure 462 2913
center 2040
original 2 3 1 4 1/2 2/3 11 13
```
