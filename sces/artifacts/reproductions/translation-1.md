# Independent reproduction of temperature level translation, revision 1

I reopened the BIPM SI Brochure, ninth edition v4.01, June 2026, English p. 129, PDF index 130, object 328, using pypdf 7.4.2. The initial console encoding failed on a minus sign. UTF-8 output exposed the full passage. The registered file and byte interval [1923249,1930897) matched their SHA-256 values. The level equation uses 273.15, distinct from the old triple point value 273.16. The ITS-90 discussion concerns approximations. I used si-celsius-level revision 1 and verified its digest against temperature-levels-1.md, whose digest matches all three revision 1 claims.

## Algebra

For positive rational kelvin coordinates x,y set z = 5463/20, u = x-z and v = y-z. Recover x and y by adding z to each converted value. Then x-y = (u+z)-(v+z) = u-v. Also x+y = u+v+2z, hence (x+y)/2-z = (u+v)/2. Positivity keeps the original midpoint in the premise domain.

Where both denominators exist, u/v - x/y = (uy-xv)/(vy) = z(x-y)/(vy). Since z is nonzero, the residual vanishes exactly at x=y. Negative v can change its sign but cannot introduce another zero. At y=z even equal levels give 0/0 in Celsius. At y=0 the kelvin quotient fails and positivity is violated.

## Exact replay

Run with Python 3.13.5. Columns give x, y, both differences, both converted midpoints, then the kelvin and Celsius quotients respectively.

~~~python
from fractions import Fraction as F
z=F("273.15")
def q(a,b):
    return a/b if b else "undefined"
for a,b in [(300,280),(280,300),(300,300),(300,z),(z,z),(z,300),(z+1,z-1),(z-1,z-1),(300,0)]:
    x,y=F(a),F(b)
    u,v=x-z,y-z
    print(x,y,x-y,u-v,(x+y)/2-z,(u+v)/2,q(x,y),q(u,v))
    assert x-y==u-v and (x+y)/2-z==(u+v)/2
    if y and v:
        assert (u/v==x/y)==(x==y)
        assert u/v-x/y==z*(x-y)/(v*y)
print(20-z,580-z,580-2*z)
~~~

~~~text
300 280 20 20 337/20 337/20 15/14 537/137
280 300 -20 -20 337/20 337/20 14/15 137/537
300 300 0 0 537/20 537/20 1 1
300 5463/20 537/20 537/20 537/40 537/40 2000/1821 undefined
5463/20 5463/20 0 0 0 0 1 undefined
5463/20 300 -537/20 -537/20 537/40 537/40 1821/2000 0
5483/20 5443/20 2 2 0 0 5483/5443 -1
5443/20 5443/20 0 0 -1 -1 1 1
300 0 300 300 -2463/20 -2463/20 undefined -179/1821
-5063/20 6137/20 337/10
~~~

All assertions passed. The final line tests two improper extensions for (300,280). Translating the difference as a level produces -5063/20 instead of 20. Translating the sum gives 6137/20 while summing converted levels gives 337/10. Neither extension follows from the claims. The y=0 row is solely a domain probe. These identities establish no rounding guarantees, calibration, pooling criterion or physical meaning for a quotient. The algebra is independent work using the same SI authority as the premise.
