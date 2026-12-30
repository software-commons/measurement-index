# Local quantity methods

A [method](../schemas/domain/quantity-method.schema.json) combines a [scalar program](expressions.md) with explicit measurement types, a pinned [unit system](units.md) and evidence references for its operations. The caller supplies an expected canonical method digest independently of the inputs. The method carries the canonical unit system digest. Names resolve only inside that pair. External owners and approvals must be resolved before active use.

## Type contract

Each local numeric type specifies a unit and one of three roles. A level is a point in a coordinate system. It names the difference type for changes along that coordinate, using the same unit. A difference is a displacement. An amount is a multiplicative value expressed in an absolute unit. For this profile, declaring a level preserves point restrictions even when the chosen unit has a common zero. To support an amount, establish the stronger scientific assumptions independently. A type identifier also distinguishes meanings that would otherwise project to the same representation.

Supply every scalar parameter with a corresponding method parameter. Boolean and rational parameters use plain scalar values. A quantity parameter specifies its semantic type and source unit. The caller supplies exactly type, unit and value, including an explicit status object in place of an unavailable value. Check source kind, basis and dimension before evaluation. Do not admit shifted units as sources for amounts. Use the named type's unit as the computational coordinate. Preserve gaps. Resolve conversion only when the parameter is visited. Record every executed conversion, including its role and path. Lack of a path leaves the dependent value unavailable.

A rule keyed by the operation's JSON pointer names its result type and a claim id, exact revision and SHA-256. Require one rule for each operation, including operations within unselected branches and referenced definitions. A repeated definition uses its own rule at the original pointer. Reject stray rules. A literal is a mathematical scalar. Use a typed parameter for a quantity constant. Type-check before evaluating any input.

## Accepted signatures

Use one digest for each fully qualified evidence identifier and
revision across the whole method. This includes unselected paths.
Different revisions remain distinct. A matching digest does not
establish applicability to another rule.

| Expression | Condition and result |
| --- | --- |
| Level minus level | Same type yields the declared difference |
| Level plus or minus difference | Corresponding difference yields the original level. Addition also permits reversed operands |
| Amounts or differences added or subtracted | Both inputs and output have the same exact type |
| Absolute value | Same amount or difference type |
| Comparison | Identical operand types yield Boolean |
| Conditional | Boolean guard and two branches of the declared result type |
| Product, quotient or power involving quantities | No level inputs or level output. Require an explicit derived type, matching dimension product and positive exact unit factor |
| Quantity raised to the literal exponent one | Preserve the identical quantity type and use factor one. Even a dimensionally identical different type is invalid. Use explicit conversion separately. |
| Multiplication by a scalar or division by a scalar | Preserve the quantity type and use unit factor one |
| Pure scalar operations | Preserve the scalar program's typing |

For a compound operation first evaluate in the declared computational units, then multiply by the declared factor exactly once. The factor converts the compound result to the named output unit. A nonpositive factor or dimension mismatch is invalid. The input declarations alone cannot prove a claimed kind, conversion coefficient, scientific permission or additivity. The host must resolve the cited rule for the exact signature, units and factor. No rule turns two origin-dependent levels into a lawful sum or ratio.

A scalar program can represent ratios of elapsed times, a temperature change or a rate. A level conversion applies its offset while differences retain only the multiplicative part. Subtracting two levels in the same target coordinate cancels the shared offset. Dividing them can change the answer under translation, which motivates the rejection. The [test cases](../tests/test_method.py) exercise these conditions. Qualitative and ordinal instruments need explicit coding and separate interpretation. No numeric coercion is supplied here.

## Decision boundary

Each conversion preserves the semantic type and declared role separately from the unit converter's role. An amount with a common zero uses the converter's level equation. A Boolean result must still distinguish that amount from a position level. Repeated references retain all visits in evaluation order.

`measurement.method.derive` takes method bytes, the expected method digest, unit system bytes and input bytes. It returns the scalar trace, semantic output, bindings, unit digest, role, unit and executed conversions. The static and runtime budgets are distinct. The runtime scalar budget is shared with each conversion and factor application. Every result carries conditional authority and unverified evidence. Structural checking of a reference is insufficient for approval. No source status, approval or experimental result is inferred from a calculation.
