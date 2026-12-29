# Translation of thermodynamic level coordinates, method 1

Input premise si-celsius-level revision 1, SHA-256 15f1900149dd88d384e395339a13231d5fde906ed6adf955fc3b46d29d21fc0d. Check the numerical equation on English printed page 129, SI Brochure 9 v4.01. Use exact rational arithmetic and no sensor data. Write z = 5463/20, x and y for two positive numerical thermodynamic temperatures in kelvins and f(x)=x-z. Outputs concern numerical coordinates only.

1. Difference. Expand (x-z)-(y-z) and cancel opposite constants to obtain x-y. Applying f to the difference would introduce a spurious offset.
2. Midpoint. Expand ((x-z)+(y-z))/2 = (x+y)/2-z. Conversion thus commutes with the equally weighted arithmetic mean. Without division the constants contribute twice.
3. Quotient. With y distinct from z, equality (x-z)/(y-z)=x/y is equivalent by cross multiplication to zy=zx. Since z is nonzero this holds precisely for x=y. With y=z the transformed divisor is zero.

Verify each identity symbolically. Independently compute both paths at (300,280), their reversal, equal levels (300,300) and the origin case (300,5463/20). Inspect both denominator exclusions. Retain exact results and failed checks. No calibration, rounding, uncertainty model, general averaging prescription, interpretation of a Celsius ratio or attribution of these derived rules to BIPM.
