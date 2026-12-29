# Independent static review of the MI-1 inspection surface

Reviewed the third archive SHA-256 `815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b` and extended reader `4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec`. I read ZIP members, source syntax, operations.psv, operation_briefs.py, the family control sources and reference guides without executing the package. All 177 members listed in kit.json matched their digests. Every packaged measurement Python module matched its working source bytes. All 116 profile records expose only inspect. The 70 operation records divide into 7 common, 6 composition, 51 domain and 6 description. These are questions and capabilities, not grants. No selection, runtime behavior, independent scientific validation or release authorization follows from this static check.

## Routing

Names below use commons_engine public exports for the common API and measurement module paths for domain functions. Host orchestration in research controls is outside the consumer kit. An entry point is a route for a specific question and input grammar, never permission to evaluate arbitrary definitions.

| Selectors | Packaged interface and limit |
|---|---|
| get, search, traverse, dependencies, compare, filter, rule | Engine.run with operation names lookup, find, direct, closure, compare, select, check respectively. Recorded identities, local graph and fields only. Compare cannot establish scientific comparability. The rule checks minimum revision. No rank or compose. |
| discover, describe, open_product | discover, Engine.describe, Engine.open_product. Host supplies exact approvals for approved discovery. Opening and inspecting an archive does not establish approval. |
| explain, coverage, release-diff | Read the existing Engine.run trace, Engine.describe coverage, or release_diff.compare between exact inputs respectively. The first two are composed views. No independent Engine.run operation is named explain or coverage. |
| validate-method, applicability, assess | method.derive checks the quantity method and its supplied values. context.match checks explicit guard conditions. proxy.assess covers proxy applicability in the corresponding branch. The reviewed converted assessment combines context.match, units.UnitSystem.convert for differences and exact.Arithmetic.apply with compare when the result is known. This composition lives in binding_controls.evaluate. No universal assess or standalone validate-method dispatcher was demonstrated. |
| derive, parameter, literal, dependency, convert | method.derive runs a bound quantity program. The three node types are language elements. units.UnitSystem.convert handles conversion. quantity_access.reviewed_derive has separate authorization conditions. |
| add, subtract, abs, multiply, divide, power, eq, lt, le, gt, ge, and, or, not, if | expression.evaluate for bounded scalar programs. Quantity semantics additionally require method.derive. No unrestricted host code, general real powers or inference from scalar values alone. |
| in-range, pareto, guard | limits.assess for the range operation and pareto.assess for both vector operations. Explicit limits and directions. No preference ranking. |
| lookup, ordinal-map | scales.lookup and scales.recoding respectively. judgment.compare covers mapped judgment comparisons. This lookup is distinct from the common Engine rule named lookup. |
| union, intersection, difference, partition | population.account on a declared frame with membership reconciliation. |
| sequence, interval, delta | history.trace, temporal.coverage and change.change respectively. Interval here concerns temporal support. |
| sum, count, min, max, mean, weighted-mean, median, quantile | sample.summarize for typed finite samples. These do not by themselves reconcile event eligibility or prove that pooled frames are disjoint. |
| component, zip, dot, matmul | linear.calculate with named axes, units and exact dimensional checks. |
| covariance, propagate | covariance.propagate with an identity map in the covariance controls and a supplied linear map for propagation. No raw-sample covariance estimator or general nonlinear propagation follows. |
| fit, optimize, simulate, transcendental, prove, specialized-test | specialist.binding and specialist.inspect retain and check metadata. Execution remains unsupported by the kit for all six. |
| budget, precision | Enforcement in expression.Compiler, expression.bind, expression.Evaluation, expression.execute and exact.Arithmetic. Resource and exactness guards, not independent statistical estimators or standalone commands. |

## Reference methods

All seven use design.assess for the separate, narrow strict design agreement question. The application examples in __main__.py are synthetic. The method inputs and checks are described in docs/elapsed.md, docs/finite-references.md and docs/reference-design.md.

| Reference and definition revision | Conditional route |
|---|---|
| duration 3 | elapsed.elapsed on supported clock readings and bridges. |
| eligible-count 3, proportion 3 | finite.evaluate via population.account for one selected set or ratio. |
| exposure-rate 3 | finite.evaluate via exposure.rate for declared exposure, enrollment and risk. |
| sample-mean 4, empirical-quantile 3 | finite.evaluate via sample.summarize on individual observations, with equal weights or the inverse empirical estimator respectively. |
| ordered-judgment 2 | finite.evaluate on one validated ordinal panel with supplied manual and use. Internal judgment helpers are implementation details. |

Do not equate profile revision with definition revision, or a selector with an allocated common ID. The 16 operation roots requiring subject 21 are get, search, traverse, dependencies, discover, describe, open_product, explain, coverage, release-diff, derive, parameter, literal, dependency, budget and precision. Their packaged implementation or host composition does not close the deferred challenge. The remaining roots still require their scoped conditions and any applicable independent qualification.
