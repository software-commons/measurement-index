# Independent review of finite order calculations, edition 2

The author-hosted scan matched hf-1996 revision 1. I read equation (1) on p. 361, Definitions 1 and 2 on the left of p. 362 and the interpolation construction and Definition 7 across p. 363. The [author's corrections](https://robjhyndman.com/publications/quantiles/) distinguish frequency properties for distinct observations from order selection. I used no frequency equality from the article. The input method is finite-quantiles-2.md, SHA-256 bde50fa619786506d93473d1875f455cb174b5a4ce32e9fa4636ebcccae8ecdb.

I searched the empirical cumulative grid for its first crossing and evaluated the linear interpolant with distances to adjacent probability knots. All probabilities are exact interior fractions. Output rows for the first six samples show Definitions 1, 2 and 7 at one half followed by strict and inclusive counts for Definition 1. Group rows give both selections then the pooled selection. Probability rows give all three rules. The last row counts additional sample and probability pairs.

## Interpretation

- Ties. At the first crossing the preceding cumulative fraction is below p and the fraction through the selected position is at least p. Strictly smaller values end before this position and all equal values count toward the inclusive total. The counts change from (1,2) to (1,3) when the last observation becomes another 2. Even an all-equal sample satisfies both inequalities.
- Pooling. Both pairs have sizes (3,3) and selections (0,10). The pooled samples have four and two zeros respectively. Exactly one reaches half by zero. Identical inputs cannot determine the two different pooled outputs.
- Tail. At 19/20 the first crossing is at the last zero. The midpoint spans the whole gap of 20, while the linear rule traverses only 1/20 of the gap. The three agree at 9/10. Just above the jump the first two return 20.
- Recoding. Strict increase preserves the ordered positions including every equality block, so applying a recoding to the selected observation always yields the selection after recoding. On (1,3), both midpoint results cube to 8 but averaging after cubing gives 14. Translation by one gives 3 along either path for both averages. These comparisons assume a recoding defined at the outputs as well as on the sample.

## Replay with Python 3

~~~python
from fractions import Fraction as F
from itertools import combinations_with_replacement as samples
def q(x,p):
    x=sorted(x)
    n=len(x)
    i=next(i for i in range(n) if F(i+1,n)>=p)
    a=x[i]
    b=F(a+x[i+1],2) if F(i+1,n)==p else a
    s=[F(k,n-1) for k in range(n)]
    j=next(j for j in range(1,n) if s[j]>=p)
    c=((s[j]-p)*x[j-1]+(p-s[j-1])*x[j])/(s[j]-s[j-1])
    return a,b,c
h=F(1,2)
for x in [[1,2,2],[1,2,3],[2,2],[1,3],[1,27],[2,4]]:
    a,b,c=q(x,h)
    print(x,a,b,c,sum(v<a for v in x),sum(v<=a for v in x))
for x,y in [([0]*3,[0,10,10]),([0,0,10],[10]*3)]:
    print('groups',q(x,h)[0],q(y,h)[0],q(x+y,h)[0])
for p in [F(9,10),F(19,20),F(951,1000)]:
    print(p,*q([0]*19+[20],p))
for p in [F(1,10),F(1,2),F(3,5)]:
    print(p,*q([1,3],p))
count=0
for n in range(2,8):
    for x in samples([-1,0,2],n):
        for t in range(1,2*n):
            p=F(t,2*n)
            a=q(x,p)[0]
            assert sum(v<a for v in x)<n*p<=sum(v<=a for v in x)
            assert q([v**3 for v in x],p)[0]==a**3
            count+=1
print(count)
~~~

~~~text
[1, 2, 2] 2 2 2 1 3
[1, 2, 3] 2 2 2 1 2
[2, 2] 2 2 2 0 2
[1, 3] 1 2 2 0 1
[1, 27] 1 14 14 0 1
[2, 4] 2 3 3 0 1
groups 0 10 0
groups 0 10 10
9/10 0 0 0
19/20 0 10 1
951/1000 20 20 69/50
1/10 1 1 6/5
1/2 1 2 2
3/5 3 3 11/5
1138
~~~
