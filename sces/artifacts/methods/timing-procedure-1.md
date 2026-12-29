# Synthetic timing procedures for a responsiveness construct

Use the VIM 2.6 distinction that a procedure includes a model and the
calculation needed for the result. This is the terminology premise.
The following idealized models are local assumptions for testing logical
implications. No authority is attributed to VIM for these models.

Work in exact rational numbers. Each trace is a single ordered execution
with identified events and one time axis. No wrap, drift, overhead or
network model. Intervals may overlap. Results are elapsed spans in ms.

1. Under one ideal counter advancing at one tick per millisecond, order
   client submission, server receipt, client first byte and server last
   byte strictly. Procedure A takes the third reading minus the first.
   B takes the fourth minus the second. Test equality on a trace and
   equality as functions on this domain separately.
2. For any fixed ordered pair x ≤ y and scale s > 0 ms per tick, recode
   the first coordinate to ax+b and second to ay+c with a > 0, using
   s/a as the new scale. Only ordered recoded pairs give durations.
   Compare with the old duration. A common origin change is the special
   case b=c. Distinct offsets model an alignment error.
3. In a separate model use exact event times x ≤ y in ms and a fixed
   positive rational grid step h in ms with origin zero. Read floor(t/h)
   at each endpoint t, subtract the tick readings and multiply by h.
   Compare against y−x. Do not assume independent errors or an error
   distribution. This bound concerns the specified quantizer alone.

These thought experiments address identification and numerical invariance.
They do not validate any instrument, event mapping or cross-procedure bridge.
