# Independent reproduction of scalar-1

Reviewed at ad0f1a0ac6f7802e6cdedcfb6c5183725ad616f6. Run the block with Python 3.13.5 and assertions enabled. The checks use synthetic exact inputs. None marks an unavailable or excluded value. The selection helper models the local evaluation convention. These tests exercise mathematical boundaries only.

```python
from fractions import Fraction as Q
from itertools import product
import operator as op

X = tuple(map(Q, ('-3','-1/3','0','1/7','2')))
S = (Q(3,4), Q(5))
for x,y,a,b in product(X,X,S,X):
    f = lambda t: a*t+b
    g = lambda t: a*t
    assert g(x)+g(y)==g(x+y) and f(x)+g(y)==f(x+y)
    assert f(x)-f(y)==g(x-y) and abs(g(x))==g(abs(x))
assert (3+2)+(4+2)!=7+2 and abs(-3+2)!=abs(-3)+2
assert (4+2)-(4+1)!=0 and abs(-2*3)!=-2*abs(3)
print('additive',len(X)**3*len(S))

for x,y,a,c in product(X,X,S,S):
    assert (a*x)*(c*y)==(a*c)*(x*y)
    if y:
        assert (a*x)/(c*y)==(a/c)*(x/y)
    else:
        try:
            (a*x)/(c*y)
        except ZeroDivisionError:
            continue
        raise AssertionError
assert (1+1)*(6+1)!=(2+1)*(3+1)
assert Q(2+1,1+1)!=Q(4+1,2+1)
print('multiplicative',len(X)**2*len(S)**2)

def power(x,n):
    if not x and n<=0:
        return None
    p = Q(1)
    for _ in range(abs(n)):
        p *= x
    return 1/p if n<0 else p

counts = [0,0]
for x,a,n in product(X,S,range(-5,6)):
    p = power(a*x,n)
    counts[p is None]+=1
    if p is None:
        assert x==0 and n<=0
    else:
        assert p==a**n*x**n
assert power(Q(-3),2)>power(Q(-1),2)
assert power(Q(2)*3,3)!=power(Q(2),2)*power(Q(3),2)
print('power',counts)

B = (False,True)
for x,y in product(X,repeat=2):
    for relation in (op.eq,op.lt,op.le,op.gt,op.ge):
        assert relation(x,y)==relation(x**3-7,y**3-7)
for x,y in product(B,repeat=2):
    assert (x==y)==((not x)==(not y))
assert abs(-3)==abs(3) and -2 < -1 and 2 > 1
assert int(Q(1,7))==int(Q(1,8)) and Q(1,7)!=Q(1,8)
print('order',5*len(X)**2,len(B)**2)

T = (*B,None)
def choices(t):
    return B if t is None else (t,)

for x,y in product(T,repeat=2):
    for fn,stop in ((op.and_,False),(op.or_,True)):
        values = {fn(i,j) for i,j in product(choices(x),choices(y))}
        expected = ({stop} if stop in (x,y) else
                    set(B) if None in (x,y) else {not stop})
        assert values==expected
for x in T:
    assert {not i for i in choices(x)}==(set(B) if x is None else {not x})
assert {i and not i for i in B}=={False}
assert {i and j for i,j in product(B,B)}==set(B)
print('completion',2*len(T)**2+len(T))

def select(t,left,right):
    if t is None:
        return None
    return left() if t else right()

def fail():
    raise AssertionError

h = lambda x: Q(7,3)*x-2
for t,x,y in product(B,X,X):
    assert select(t,lambda:h(x),lambda:h(y))==h(select(t,lambda:x,lambda:y))
    if x!=y:
        assert select(t,lambda:x,lambda:y)!=select(not t,lambda:x,lambda:y)
assert select(True,lambda:3,fail)==select(False,fail,lambda:3)==3
assert select(None,fail,fail) is None
assert select(None,lambda:3,lambda:3) is None
print('selection',len(B)*len(X)**2)
```

Observed output counts for additive tuples, product tuples, defined and excluded powers, numeric and Boolean comparisons, truth table entries and known selections follow.

```text
additive 250
multiplicative 100
power [98, 12]
order 125 4
completion 21
selection 50
```

## scalar-additive revision 1

Expanding each recoded sum gives one offset per level and none per difference. Aligned subtraction cancels both offsets. A positive multiplier preserves the sign used to compute magnitude.

All 250 tuples passed. Shifting by two gives level sum 11 versus 9 and magnitude 1 versus 5. Mixed origins split equal levels. A negative factor broke magnitude equivariance. Requires aligned levels and compatible differences with their respective maps.

## scalar-multiplicative revision 1

Each operand contributes its own multiplier. Inverting the second operand contributes the reciprocal multiplier and is defined exactly when the original divisor is nonzero.

100 products and 80 defined quotients agreed. All 20 zero divisors failed division. Translation split product 6 into 14 and 12 and ratio 2 into 3/2 and 5/3. Requires pure positive rescaling. The calculation cannot establish a quantity kind.

## scalar-power revision 1

Positive exponents repeat the scalar factor once per copy. A nonzero base to the zeroth power gives unity. Inverting a nonzero repeated product inverts its scale as well.

98 values agreed and 12 zero-base cases were excluded. The changed exponent produced 216 versus 36. Squaring reversed the order of -3 and -1. The model excludes zero to power zero by choice. Exponents stay fixed.

## scalar-order revision 1

Each rational pair has one of three comparison signs. A common strictly increasing function leaves each sign unchanged and therefore preserves and reflects every listed predicate. A Boolean injection distinguishes the two images.

125 rational tests and four Boolean pairs agreed. Negation reversed 1 and 2. Truncation merged 1/7 and 1/8. Strict increase applies to the shared numeric domain. Boolean injection concerns equality alone.

## scalar-completion revision 1

An absorbing input makes every completion identical in output. Otherwise known inputs are neutral and a free slot can switch the output with all other slots neutral. Complement permutes the two possible completions.

21 truth-table entries agreed. Conjunction of actual complements only produced false while two unrestricted slots produced both values. Cartesian choices may overstate possibilities. They carry no probability or diagnostic waiver.

## scalar-selection revision 1

For either known truth value the selected position stays fixed. Applying the map before projection therefore yields the same image as applying it to that position afterwards.

50 known selections commuted. Every unequal pair changed under guard reversal. No failing branch ran and the missing guard withheld even equal constants. Only defined same-type branches and unchanged known guards enter the identity. Withholding is local policy.
