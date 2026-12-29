# Independent reproduction of finite order calculations

I reopened the [author's scan](https://robjhyndman.com/papers/sample_quantiles.pdf) after a sandbox DNS failure. The digest matched hf-1996 revision 1. I read equation (1) on printed p. 361, the left column of p. 362 and both columns of p. 363. The [author's errata](https://robjhyndman.com/publications/quantiles/) restrict the printed frequency identities to distinct values. Corrections to properties P2 and P3, upper-tail counts and summary tables leave the three selection and interpolation rules intact. The monotonic transformation discussion on p. 363 concerns the median of a distribution in the plotting position argument. It does not establish equivariance of an arithmetic midpoint of two sample values.

I checked finite-quantiles-1 using two cumulative crossings. For interior p the first rank fraction reaching p supplies the inverse. The first strictly higher rank fraction supplies the same observation except at an exact rank fraction, where it supplies the next observation. Their mean therefore implements Definition 2. For Definition 7 I scanned the plotting positions and used distances to the two bracketing knots.

## rank-ties

The earliest cumulative crossing occurs in a block with strictly fewer than np entries before it and at least np entries through its end. The selected rank can precede the end of the block.

Compared (1,2,2) with (1,2,3) at one half and checked all constant and mixed samples on the three-value grid below. Strict and weak counts are (1,3) and (1,2) at rank two. In 756 of 1,138 probes the weak count exceeded the rank. Both inequalities held throughout.

## rank-pooling

The same ordered group summaries admit two different results at the third pooled rank. A deterministic rule on these summaries cannot distinguish the inputs.

Enumerated all ordered pairs of binary triples with respective inverse half quantiles 0 and 10. Tested the even pooled sample without averaging its central pair. Of four matching pairs, three give 0 and one gives 10. The proposed first pair has four zeros, the second has two. Identical group sizes and selections conceal that difference.

## rank-tail

The empirical mass at zero reaches exactly 19/20. Its next strict crossing is at 20. The linear fraction between 18/19 and 1 is 1/20, giving 1.

Moved p to 90%, 94% and 96% to test an earlier jump, a point below the target jump and a point above it. Results in inverse, jump and linear order are (0,10,1) at 95%, (0,0,0) at both lower probes and (20,20,24/5) at 96%.

## rank-recoding

A strictly increasing map preserves all comparisons and multiplicities, so it takes the first crossing to the transformed observation. Arithmetic midpoints need not transform this way.

Cubed (1,3) and compared translation by one at p = 1/2. Also checked cubing on the finite grid including negative observations and ties. Both averaging rules change from 2 to 14 under cubing, whereas the cube of 2 is 8. Translation gives 3 as expected. Inverse selection gives 1 before and after cubing and 2 after translation. All 1,138 inverse checks passed.

## Replay with Python 3

Each probe retains all repetitions. The finite grid supplements the arguments above and does not establish universal conclusions by enumeration.

```python
from fractions import Fraction as F
from itertools import combinations_with_replacement as samples, product

def q(x,p=F(1,2)):
    x=sorted(x)
    n=len(x)
    a=next(v for i,v in enumerate(x,1) if F(i,n)>=p)
    b=next(v for i,v in enumerate(x,1) if F(i,n)>p)
    knots=[F(i,n-1) for i in range(n)]
    j=next(i for i,t in enumerate(knots) if t>=p)
    u,v=knots[j-1:j+1]
    return a,F(a+b,2),((v-p)*x[j-1]+(p-u)*x[j])/(v-u)

for x in [(1,2,2),(1,2,3),(1,3),(1,27),(2,4)]:
    print(x, q(x))
for i in [90,94,95,96]:
    print(i,q([0]*19+[20],F(i,100)))
groups=list(samples([0,10],3))
print([(x,y,q(x+y)[0]) for x,y in product(groups,repeat=2)
       if (q(x)[0],q(y)[0])==(0,10)])
cases=extra=0
for n in range(2,8):
    for x in samples([-1,0,2],n):
        for i in range(1,2*n):
            p=F(i,2*n)
            a=q(x,p)[0]
            u=sum(t<=a for t in x)
            assert sum(t<a for t in x)<n*p<=u
            assert q([t**3 for t in x],p)[0]==a**3
            extra+=u>(i+1)//2
            cases+=1
print(cases,extra)
```
