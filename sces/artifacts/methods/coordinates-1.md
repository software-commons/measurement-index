# Named coordinate procedures

Use VIM 2.6 as terminology. Assume nonempty finite named axes with
fixed meanings. Represent numerical differences on each axis i. Changing
unit multiplies every difference on that axis by the same positive
factor s_i. No change of origin acts on a difference. Each repeated
axis uses a single factor. A relabeling must be bijective and applied
consistently. The proofs use exact real arithmetic. The reader accepts
only bounded exact rational cases.

1. Pairing. Extract by key. Add or subtract two aligned vectors by
   matching names with identical units and compatible kinds.
2. Contraction. Given a map C from inputs i to outputs j, form the
   row sums of C_ji x_i. Measure coefficients in output units divided
   by input units, recoding each by s_j/s_i. Compose with a map B
   from axes k to i by summing C_ji B_ik over shared i.
3. Matrix. A complete symmetric real array V is tested for a nonnegative
   quadratic form on all real vectors in the given coordinates. At each
   step use the first diagonal pivot and the corresponding row and
   column. Finish successfully on the empty residual. No conclusion on
   completability follows from the reader's partial checks.
4. Propagation. Let X be a real centered random vector with finite
   second moments. Use the full covariance V_ih = E[X_i X_h] with
   product units. The output Y = C X uses a fixed real map. Keep one
   coordinate per input even when that input contributes repeatedly.
   Represent any scale change by the positive factors above.

No empirical linearity, estimator quality, independence, differentiation,
model selection, unit authorization or nonlinear approximation follows.
