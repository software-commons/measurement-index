# Independent checks of coordinates-1

Frozen input 9319171ebb4fbbf322f2219ded83b3202791656e. Run this block
with Python 3.13.5 and -B, assertions enabled. These are finite checks of
the models, with equal probabilities for the listed sample rows.
The first attempt used an integer 2 for the first input scale in the
propagation check. Python division then returned floats and Fraction
rejected the covariance numerator. Using F(2) keeps all divisions exact.

```python
from fractions import Fraction as F
from itertools import permutations, product

x = dict(a=4,b=-2)
y = dict(b=5,a=1)
s = dict(a=F(1,2),b=3)
rename = dict(a='v',b='u')
def recode(v):
    return {rename[i]:s[i]*v[i] for i in reversed(v)}
def pair(x,y,d):
    if x.keys()!=y.keys():
        return None
    return {i:x[i]+d*y[i] for i in x}
for d in [1,-1]:
    assert recode(pair(x,y,d)) == pair(recode(x),recode(y),d)
assert recode(x)['v']==2 and pair(x,dict(a=1),1) is None
print(pair(x,y,1),pair(x,y,-1),list(map(sum,zip(x.values(),y.values()))))

# B maps one input into b,a. C contracts a,b to one output.
B = dict(b=-1,a=2)
C = dict(a=3,b=4)
def dot(c,v):
    assert c.keys()==v.keys()
    return sum(c[i]*v[i] for i in c)
u,t = F(5),F(7)
Cp = {rename[i]:t*C[i]/s[i] for i in C}
Bp = {rename[i]:s[i]*B[i]/u for i in B}
assert dot(Cp,recode(x))==t*dot(C,x)
assert dot(Cp,Bp)==t/u*dot(C,B)
assert dot(Cp,{i:Bp[i]*u*2 for i in Bp})==dot(Cp,Bp)*u*2
print(dot(C,x),dot(Cp,recode(x)),dot(C,B),dot(Cp,Bp),dot(C,{i:s[i]*x[i] for i in x}))

def pivot(A):
    if not A:
        return True
    p,*r=A[0]
    if p<0 or (not p and any(r)):
        return False
    return pivot([[v-(a*b/p if p else 0) for b,v in zip(r,row[1:])]
                  for a,row in zip(r,A[1:])])
def mat(d,e,f):
    return [[F(v) for v in row] for row in ((1,d,e),(d,1,f),(e,f,1))]
for A,want in [([[0,0],[0,1]],True),([[0,1],[1,1]],False),
               ([[-1]],False),(mat(1,1,1),True),(mat(1,1,-1),False)]:
    for order in permutations(range(len(A))):
        assert pivot([[F(A[i][j]) for j in order] for i in order])==want
# For signs +/-1 each pair is a square. Consistent signs
# give a rank-one outer product. Otherwise (1,-d,-e) is a witness.
for d,e,f in product((-1,1),repeat=3):
    A=mat(d,e,f)
    assert pivot(A)==(d*e==f)
    if d*e!=f:
        w=[1,-d,-e]
        assert sum(a*b*v for a,row in zip(w,A) for b,v in zip(w,row))==-3
print(pivot(mat(1,1,1)),pivot(mat(1,1,0)),pivot(mat(1,1,-1)))

def trans(A):
    return list(zip(*A))
def mul(A,B):
    return [[sum(a*b for a,b in zip(r,c)) for c in trans(B)] for r in A]
def cov(samples):
    assert all(sum(r)==0 for r in trans(samples))
    return [[F(v,len(samples)) for v in r] for r in mul(trans(samples),samples)]
X=[[-2,0],[0,-1],[2,1]]
M=[[2,-1],[1,1],[4,-2]]
V=cov(X)
W=cov(mul(X,trans(M)))
assert W==mul(mul(M,V),trans(M)) and pivot(W)
a,b=[F(2),F(1,3)],[3,2,F(1,2)]
Xp=[[v*h for v,h in zip(row,a)] for row in X]
Mp=[[v*k/h for v,h in zip(row,a)] for row,k in zip(M,b)]
Wp=cov(mul(Xp,trans(Mp)))
assert Wp==[[v*k*h for v,h in zip(row,b)] for row,k in zip(W,b)]
print(*[','.join(map(str,row)) for row in W],Wp[0][1])
print(cov([[v-v] for v in [-2,2]])[0][0],2*cov([[-2],[2]])[0][0])
```

Observed output

```text
{'a': 5, 'b': 3} {'a': 3, 'b': -7} [9, -1]
4 28 2 14/5 -18
True False False
26/3,16/3,52/3 16/3,14/3,32/3 52/3,32/3,104/3 32
0 8
```

- Pairing by position changed both sums. Omitting b prevented a match.
- With the original output unit, changing x alone gave -18 in place of 4.
  With all factors applied the new result was 28 and the composed
  coefficient was 14/5. Applying the two maps in sequence agreed.
- All eight unit-diagonal sign matrices have nonnegative pair forms.
  Four have a negative witness. With d=e=1 the missing f could be 1
  (accepted) or -1 (rejected). Zero filling also fails. A zero leading
  diagonal was safe only with zero coupling in the tested symmetric pairs.
- The third output equals twice the first. Direct covariance matched the
  full matrix formula even with this dependence. Input covariance 2/3
  contributes to the result. The first two outputs' covariance changed
  from 16/3 to 32. Reusing a single input with opposite coefficients
  canceled exactly. Treating the two occurrences as independent gave 8.