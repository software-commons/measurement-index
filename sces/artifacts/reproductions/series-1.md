# Independent checks of series-1

Review of revision 1 at 8d6fb2f904c06051a06c5c7d18bac2a50d8877a7.
The [publisher text](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf)
at English 2.6 and Note 1, printed page 18, supplies procedural terminology.
The proofs below depend on the local model in [series-1](../methods/series-1.md).

## series-conversion

A path yields an affine function with slope equal to the product of the edge slopes. Subtraction removes its intercept. For paths P and Q with common endpoints, Q inverse after P is a closed walk. Identity of this walk implies P equals Q by invertibility. Conversely each closed walk must agree with the empty path. Paths must share compatible endpoints and allow exact inverse traversal.

Compare two routes at two distinct inputs, which determine an affine map. Close the triangle by reversing the direct edge. Include equal slopes with different offsets. Of 729 triangles, 27 agreed and exactly those returned both inputs unchanged. Differences scaled correctly throughout. Reversing 4x+6 after 4x+5 sent zero to -1/4.

## series-membership

An element is guaranteed in A minus B when required in A and impossible in B. It is possible when allowed in A and optional or absent in B. For union and intersection, increasing either operand cannot remove an element. Choosing the appropriate two extremes together realizes each bound. Dependent choices can preserve enclosure while losing tightness.

Enumerate all pairs of lower and upper constraints on three elements, intersect and unite actual outcomes, and require attainment. Then force both operands to be identical. All 2187 comparisons attained both bounds. A repeated variable gave only empty differences where free pairs could give the entire universe.

## series-containment

Passing and failing points partition the nonempty input into its intersection with the allowed set and its relative complement. Either cell can be empty, never both. Touching leaves just one candidate point and each interval must admit it. The intervals enumerate possibilities without assigning probabilities.

Compare endpoint algebra with evaluation on every endpoint and one point in each intervening open cell. Include singletons and all touching directions. All 225 pairs agreed. For example [1,2] can pass or fail against [0,1], while (1,2] always fails.

## series-dominance

A universally strict coordinate plus weak improvement elsewhere suffices. Any weak violation extends to a full realization. Under universal weakness, lack of a fixed strict coordinate gives a tie pair per axis. Cartesian combination then contradicts universal dominance. This uses actual pairs even for open intervals and requires no attained extrema. All coordinate pairs must combine freely across axes and candidates.

Enumerate all two-axis candidate pairs with nonempty subsets of three values. Restrict one candidate to two linked alternatives and test the missing tie. All 2401 products agreed. Either (0,1) or (1,0) beats (1,1), yet each axis can tie. Completing the product admits a full tie.

## series-normalization

The two differences on one axis acquire the same positive factor, so division cancels it and the denominator stays positive. Multiplying unchanged ratios by unchanged weights preserves the sum term by term. Each axis requires strictly separated anchors transformed with the observation and fixed weights.

Recode two axes separately, including exterior values and unequal weights. Move only the high anchor or double only the reading. All 6561 cases preserved both coordinates and their sum with weights 2/5 and 3/5. Changing the upper anchor from 10 to 5 at 2 or doubling 2 alone with anchors 0 and 10 changed 1/5 to 2/5.

## Replay

Run this block in Python 3.13.5 with assertions enabled. The interval
grid represents every membership pattern because membership is constant
between adjacent endpoints. Finite checks supplement the arguments above.

```python
from fractions import Fraction as Q
from itertools import product as P
from operator import or_, and_, sub

maps = list(P([Q(1,3), Q(1), Q(3)], [-2, 0, 5]))
def f(edge,x):
    return edge[0]*x + edge[1]
def inv(edge,y):
    return (y-edge[1])/edge[0]
consistent = 0
for u,v,w in P(maps,repeat=3):
    x,y = Q(-4,7), Q(9,2)
    via = lambda t: f(v,f(u,t))
    same = all(via(t)==f(w,t) for t in (x,y))
    loop = all(inv(w,via(t))==t for t in (x,y))
    assert loop == same
    assert via(y)-via(x) == u[0]*v[0]*(y-x)
    consistent += same
assert inv((Q(4),6),5)==Q(-1,4)
print("conversion",len(maps)**3,consistent)

sets = [set(i for i in range(3) if k & (1<<i)) for k in range(8)]
pairs = [(a,b) for a,b in P(sets,repeat=2) if a<=b]
for (a,b),(c,d) in P(pairs,repeat=2):
    choices = [(x,y) for x,y in P(sets,repeat=2) if a<=x<=b and c<=y<=d]
    for op,l,h in [(or_,a|c,b|d),(and_,a&c,b&d),(sub,a-d,b-c)]:
        out = [op(x,y) for x,y in choices]
        assert set.intersection(*out)==l and set.union(*out)==h
        assert l in out and h in out
assert all(x-x==set() for x in sets) and sets[-1]-sets[0]=={0,1,2}
print("membership",len(pairs)**2*3)

grid = [Q(i,2) for i in range(5)]
def inside(t,I):
    a,b,l,r = I
    return a<t<b or t==a and l or t==b and r
intervals = {I:{x for x in grid if inside(x,I)}
             for I in P(range(3),range(3),[False,True],[False,True])
             if I[0]<I[1] or I[0]==I[1] and all(I[2:])}
for (I,X),(J,Y) in P(intervals.items(),repeat=2):
    a,b,l,r = I
    c,d,s,t = J
    included = (c<a or c==a and (s or not l)) and (b<d or b==d and (t or not r))
    apart = b<c or d<a or b==c and not(r and s) or d==a and not(t and l)
    assert (included,apart)==(X<=Y,X.isdisjoint(Y))
    assert (not included and not apart)==bool(X&Y and X-Y)
print("containment",len(intervals)**2)

def wins(a,b):
    return a!=b and all(x<=y for x,y in zip(a,b))
for x,y,u,v in P(sets[1:],repeat=4):
    universal = all(wins(a,b) for a,b in P(P(x,y),P(u,v)))
    assert universal == (max(x)<=min(u) and max(y)<=min(v)
                         and (max(x)<min(u) or max(y)<min(v)))
assert all(wins(a,(1,1)) for a in [(0,1),(1,0)])
assert not wins((1,1),(1,1))
print("dominance",7**4)

def norm(x,l,h):
    return Q(x-l,h-l)
def score(p,q):
    return (2*p+3*q)/5
for m,n,x,y in P(maps,maps,range(-3,6),range(-3,6)):
    A,B = (x,-2,3),(y,0,4)
    p,q = norm(*A),norm(*B)
    z,w = [norm(*(f(e,t) for t in row)) for e,row in [(m,A),(n,B)]]
    assert (p,q,score(p,q))==(z,w,score(z,w))
assert norm(2,0,10)==Q(1,5) and norm(4,0,10)==Q(2,5)
assert norm(2,0,5)==Q(2,5)
print("normalization",len(maps)**2*9**2)
```

Observed output gives the comparison counts and, for conversion,
the additional count of consistent triangles.

```text
conversion 729 27
membership 2187
containment 225
dominance 2401
normalization 6561
```
