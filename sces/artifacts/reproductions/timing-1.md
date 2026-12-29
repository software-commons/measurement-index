# Independent reconstruction of timing-procedure-1

The [JCGM 200:2012 PDF](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf)
at printed page 18 distinguishes a method (2.5) from a procedure (2.6).
The latter specifies how to measure, including the model and calculations.
Note 1 describes usual documentation practice. It imposes no universal
documentation requirement. The English entry allows a single principle.
The [working group](https://www.bipm.org/en/committees/jc/jcgm/wg/jcgm-wg2-vim)
identifies 2012 as the corrected third edition. A BIPM search for JCGM
200:2012 corrections, errata, 2.6 and VIM4 found no change contradicting
that reading in this edition. Context and premise share one authority.

## Revision 1 results

* **Events.** Label consecutive gaps p, q, r. The procedures produce
  p+q and q+r ms. Agreement requires exactly p=r. Traces (0,2,5,7)
  and (0,1,5,7) keep A at 5 and move B from 5 to 6. If a domain forced
  equal outside gaps the functions would coincide there. The specified
  strict ordering permits either sign of their difference.
* **Origin.** Convert each recoded coordinate separately into ms.
  The first shifts from sx by sb/a, the second from sy by sc/a.
  Equal duration requires equal shifts, equivalent to b=c by positivity.
  Even tied inputs can separate under unequal shifts. With x=y=0,
  a=1/7, s=3, b=0 and c=1 the new span is 21 ms. Swapping these offsets
  reverses the readings and leaves the allowed domain.
* **Resolution.** Let k be the indicated tick difference. From a start
  in cell i and end in cell i+k, the separation is strictly between
  (k-1)h and (k+1)h because the right cell edges are excluded. This
  also holds for negative cell indices. With integer n>1, start at
  -h and end at -h/n to hide (1-1/n)h. Start at -h/n and end at zero
  to show h for a span h/n. Thus either sign can approach a full step
  in magnitude without reaching it. No independence assumption is needed.

The proofs apply only to the stipulated models. A numerical span does
not convey the full information contemplated by VIM 2.9. These checks
do not establish accuracy or interchangeability for instruments.

## Exact Python replay

```python
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from collections import Counter

def spans(a,b,c,d):
    return c-a, d-b

print([spans(*t) for t in [(5,45,105,145),(5,45,105,146)]])
events = Counter()
for a,b,c,d in combinations(range(12),4):
    u,v = spans(a,b,c,d)
    assert u-v == (b-a)-(d-c)
    events[(u>v)-(u<v)] += 1
print(sorted(events.items()))

def span(x,y,s,a,b,c):
    p,q = a*x+b,a*y+c
    if q >= p:
        return q*(s/a)-p*(s/a)

print([str(span(5,105,1,F(2),3,c)) for c in [3,5]])
offsets = Counter()
points = [F(i,3) for i in range(-4,5)]
for x,y in combinations_with_replacement(points,2):
    for a,s,b,c in product([F(1,7),F(5,2)],[F(2,3),F(3)],points,points):
        z = span(x,y,s,a,b,c)
        if z is None:
            offsets['excluded'] += 1
            continue
        delta = z-s*(y-x)
        assert (delta == 0) == (b == c)
        assert delta*a == s*(c-b)
        offsets['preserved' if not delta else 'changed'] += 1
print(sorted(offsets.items()))

def shown(x,y,h):
    return (y//h - x//h)*h

print(shown(F(1,4),F(3,4),1))
for h in [F(1),F(2,5),F(11,3)]:
    errors = []
    hidden = 0
    for x,y in combinations_with_replacement([h*i/37 for i in range(-74,75)],2):
        z = shown(x,y,h)
        errors.append((z-(y-x))/h)
        hidden += z == 0 and y>x
    assert -1 < min(errors) <= max(errors) < 1
    print(h,len(errors),hidden,min(errors),max(errors))
```

The event counts use the sign of A minus B. The last three rows give h,
pairs examined, positive spans hidden, and the minimum and maximum signed
errors in grid steps. Reversed recodings are counted separately.

```text
[(100, 100), (100, 101)]
[(-1, 200), (0, 95), (1, 200)]
['100', '101']
[('changed', 8688), ('excluded', 4272), ('preserved', 1620)]
0
1 11175 2664 -36/37 36/37
2/5 11175 2664 -36/37 36/37
11/3 11175 2664 -36/37 36/37
```
