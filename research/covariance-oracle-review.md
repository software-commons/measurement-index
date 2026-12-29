# Independent covariance expectations

Execution UTC 2026-12-29T07:19:49.0809659Z. I read only AGENTS.md, docs/governance.md, docs/covariance.md and schemas/domain/linear-covariance.schema.json from measurement-index commit 385d495755b4e6e5d53bbf64981b838c04811fc0. The assignment supplied the maps and scenarios. I derived expectations without inspecting implementation, tests or observed results.

Inputs a and b denote centered deviations in seconds and metres with finite second moments. Assume valid pins, evidence fields, unit system, exact coefficients and sufficient budget. Numeric covariance cells carry ordered product units and coefficients carry output/input units. Identity outputs u and v retain seconds and metres respectively. Both transformed outputs use kilograms. Values below refer to numerical coordinates in these units. Row order is uu, uv, vu, vv.

For symmetric inputs with diagonal 4 and 9 and cross value t, the input quadratic form is 4(x+ty/4)^2 + (9-t^2/4)y^2. Thus t=1 passes, t=6 lies on the permitted singular boundary and t=7 fails. Under u=2a+b and v=a-b, expanding the centered products gives E[u^2]=25+4t, E[uv]=E[vu]=-1-t and E[v^2]=13-2t. At t=6 the factorization in the table independently checks this expansion.

Each variation changes only the specified baseline field or pair. Missing entries carry matching nonblank reasons in both triangles. The marker missing denotes insufficient support with paths and no numerical output. For the profile case I use the runtime behavior in Calculation and limits of docs/covariance.md for a profile outside measurement/linear-covariance/1. The schema itself fixes the supported profile.

These twelve synthetic cases address conditional arithmetic and response categories only. They establish no evidence validity, scientific applicability, implementation conformance or publication qualification.
