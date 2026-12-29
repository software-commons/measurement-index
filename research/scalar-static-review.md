# Static scalar control review

Codex reviewer /root/scalar_static_check, development check against measurement-index 1360a1a7b3c2ce8b01e8cf53abf35f0ac37cf460.

## Predictions recorded before reading the control generator

The scalar schema requires one argument for abs and not, two for add, subtract, multiply, divide, power, eq, lt, le, gt, ge, and, or, and three for if. For every listed operator I expect empty arguments to be malformed at /result/args. With the required argument count I expect the first literal with unfamiliar type future to be unsupported at /result/args/0/type. Static checks visit that operand first, including the guard of if. No arithmetic or binding is needed. These predictions follow docs/expressions.md (Static rules), schemas/domain/expression.schema.json (node), and docs/exact.md (Scalar contract). The documents distinguish these classes but do not expressly fix diagnostic pointer granularity. I predicted the offending field.

## Observations and reconciliation

The original developer controls in research/scalar_controls.py come from commit 9f6e029496dc86d1eb7a7ddaed97f531f7febac6, credited in Git to Timothy Macfarlane. I inspected the generator after recording predictions. I rebuilt each program separately using the arity groups above, empty definitions, parameters and inputs, and a single result operator. For type cases each literal was true, with type future first and boolean thereafter. This isolates first-operand precedence even where later Boolean arguments would be invalid for the operator.

I ran measurement.expression.evaluate directly with ../mi-env/Scripts/python.exe -B, Python 3.13.5 on Windows and Commons Engine 1.1.1, before importing the developer report. All 15 empty lists raised DataError with "/result: wrong arity". All 15 unfamiliar types raised UnsupportedOperation with "/result/args/0/literal: type future". The two class predictions held. Neither predicted pointer matched. In measurement/expression.py line 128 the arity check names the operator node. Lines 103-106 pass the literal value path into scalar, where line 50 reports the unknown type. Both identify the affected expression or value. The type pointer does not name the discriminator itself.

I compared all 30 IDs, operations, encoded programs, empty inputs, exception classes and full messages to both sides of the developer report. Each ID occurred once and every comparison matched. scalar-static-pins.psv binds each complete matching row via SHA-256 of commons_engine.encode(row). The file digest is 6dc0e159b989174c075464091e2269e3c90176696a53b3756d65df95c5e51d83.

These are original developer cases with independent class predictions and a replay on the same evaluator. The pins record observed diagnostic paths. They do not establish independently predicted pointer equality or a normative requirement for these strings. This synthetic check covers only the two specified variants at the result root. No campaign, full suite, qualification or release decision.
