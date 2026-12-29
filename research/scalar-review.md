# Scalar operation review, development evidence

## Question and scope

For each operation below, can a reader recover the exact result and every visited gap under [scalar profile 1](../docs/expressions.md) and the [bounded arithmetic rules](../docs/exact.md)? Inputs are reduced rational numbers Q, Boolean values B or explicit absences. The only user choice is the supplied expression and its inputs. There is no preference, tolerance, default imputation, automatic unit alignment or tie breaker. The following are local mathematical arguments and profile choices. Their scope ends before measurement interpretation.

## Derivation and challenges

Let x and y be coordinates in an already aligned system. Consider a common increasing affine change f(x) = ax + b, with a positive, where both the inputs and the relevant outputs belong to the declared domains. Let g(x) = ax denote its action on differences. The calculations below apply to exact numbers when all intermediates fit. An admissible transformation of the inputs must induce the stated transformation of the output. Whether that transformation is actually permitted for a given property is a separate premise.

| Operation and signature | Argument for the supported case | Counterexample or restriction |
| --- | --- | --- |
| add Q Q → Q | g(x) + g(y) = g(x+y). Also f(x) + g(y) = f(x+y) for a level and a compatible increment. | Two levels carry 2b. At x=y=1 and b=1, a=1, their recoded sum is 4 while f(2)=3. Even two durations need disjoint accounting support for elapsed totals. |
| subtract Q Q → Q | f(x) − f(y) = g(x−y). The output is a difference. | With different shifts the residual includes their difference. Two equal levels with shifts 1 and 2 would appear unequal. |
| abs Q → Q | For a positive, abs(ax) = a abs(x). | With x=−1 and f(x)=x+1, abs(f(x))=0 while f(abs(x))=2. An arbitrary level origin invalidates this interpretation. |
| multiply Q Q → Q | Independent positive factors a,c give (ax)(cy)=ac(xy). Preserve both unit contributions. | With x=y=1 and a common shift 1 the product changes from 1 to 4, while with x=y=2 it changes from 4 to 9. No common multiplicative factor exists. |
| divide Q Q → Q | For y nonzero, ax/(cy)=(a/c)(x/y). A common factor cancels. | 2/1 becomes 3/2 after a common shift 1. Zero divisor is undefined even with zero numerator. |
| power Q integer literal → Q | For integer n, (ax)^n=a^n x^n by repeated multiplication and reciprocal for negative n. See the accumulator proof in the arithmetic rules. | Zero to nonpositive n is excluded by profile. Squaring loses sign and reverses the order of −2 and −1. |
| eq Q Q or B B → B | A shared injection preserves and reflects equality. Booleans use the two distinct logical values. | Rounding 1/3 and 1/4 to whole units identifies unequal values. Exact equality of readings alone cannot establish empirical equivalence. |
| lt, le, gt, ge Q Q → B | A shared strictly increasing recoding preserves order and reflects it by trichotomy. Swapping operands gives the reverse relation. Adding equality gives each weak relation. | Negating 1 and 2 reverses order. Collapsing a tie boundary changes strict and weak decisions differently. |
| and B B → B | A false operand forces false for both completions of the other operand. With true the other value controls. | True with an unknown operand admits both results. Treating absence as false discards a possible true result. |
| or B B → B | A true operand forces true for both completions. With false the other value controls. | False with an unknown operand admits both results. A settled truth value still retains a visited conflict. |
| not B → B | Complement interchanges the two known values. Both completions remain possible for unknown input. | Interpreting missing as false would manufacture true on negation. |
| if B T T → T, T either Q or B | A known guard selects exactly one typed branch. Applying the same recoding to both branches commutes with selection when guard truth is invariant. | A changed guard can change the selected branch. An unavailable guard with equal branch values still yields absence by explicit evaluation policy. |

For logical completion arguments the operands are considered locally, with no assumed dependency proof. This profile does not simplify repeated symbols or infer tautologies from unavailable inputs. Conflict, unknown and failure have different diagnostics even where their effect on value availability coincides. The first propagating gap wins in operand order. Switching operands can therefore change provenance even where the mathematical result commutes. A malformed request fails static checking before masking is considered.

## Reproduction and independence

A separate reviewer read AGENTS.md and the two profile documents, without implementation or test access in the assignment, and supplied the [78 expected cases](scalar-oracle.psv). Each argument is a literal integer, reduced fraction, T or F, or a typed gap. A question mark denotes unknown and an exclamation mark denotes conflict. Q and B suffixes identify missing input types. A numeral suffix on a gap result identifies the zero-based argument supplying the primary diagnostic. Visits list argument positions after the root. Steps include inner arithmetic dispatches. The explanation is the reviewer's derivation, separate from the reader's trace.

Run `python -B -m research.scalar_controls` from the checkout with the pinned Commons Engine. Preserve stdout as UTF-8 bytes. The [runner](scalar_controls.py) expands the answer sheet and derives the complete expected envelope separately from evaluation. It adds 15 zero-operand and 15 unfamiliar-type challenges authored by the implementer. Check the 108 individual rows, failure count and exit code. Unexpected exceptions abort the run. A partial receipt is unusable. Reproduce with the same source commit and engine pin. The tests inject lost diagnostics, numeric Boolean substitution, incorrect charging and visits to skipped branches.

## Open gates

These checks cover flat synthetic calls. They cannot close all six ledger branches. In particular the scalar function has no authority to grant use, withdraw evidence, decide compatibility or enforce a quantity's scale. Those checks belong to the resolved adapter and admission path. The scale and SI claim links in the [investigation ledger](claim-links.psv) are leads for those premises. No publication claims are selected here. Before qualification bind the exact dataset, operation edition, schema, rules, interpreter, evidence and rights, review nested, resource and authority controls, reproduce independently and obtain a protected decision. Any changed input, contrary evidence, withdrawal or expired authorization requires renewed assessment. Preserve prior receipts for replay.
