# Conditional interpretation of an indicator

Use `measurement.proxy.assess(raw, expected_digest, decisions=...)` with a
[proxy request](../schemas/domain/proxy.schema.json) and its canonical
Commons Engine digest. The output is a conditional applicability report.
It never returns a construct value, a prediction or a causal conclusion.
See [development checks](../tests/test_proxy.py).

Suppose structural complexity fell. The direct claim describes the measured
property. A separate relationship claim is needed to treat that change as an
indicator of future maintenance expenditure. Specify what was measured,
which revisions and procedures were used, in which population and context,
what the proposed construct means, the intended use and the prediction
horizon. Pin the scope examined in validation separately from the requested
scope. A new use can leave a direct claim intact while requiring a new
interpretation assessment.

Use fully qualified identifiers. Repeated IDs and revisions must have
consistent digests across all roles. The indicator and proposed construct
must have distinct identities and record digests, as must the separate
claims. A renamed duplicate is insufficient.

## Evidence roles

The direct claim binds a particular observation. Other claims cover the
relationship, validation population, validation method, confounding,
assessment of contrary findings and predictive limits. Each claim states a
positive premise needed for this use. For example, support for the
contrary-evidence premise means that available challenges were assessed
and resolved within scope. The mere existence of contrary evidence cannot
provide that support. Preserve unresolved and conflicting findings.

List specific challenges such as task mix or experience. Each requires a
separate claim about how it was addressed. Identify validation on later,
comparable outcomes in the validation method. The reader cannot tell if
the challenge inventory or validation study is adequate. The confounder
assessment remains required even for an empty alternative list. Use an
explicit missing reason for an absent core premise. Do not manufacture
evidence identifiers. Retain the limitations text with the report.

## Independent resolution

The host supplies decisions separately. Compute the request with an empty
dictionary to inspect required bindings. Resolve decisions independently
against the pinned authorities, versions, claim bytes and applicability
criteria. The document cannot grant itself a decision. The returned keys
are lookup addresses, never proof of authorization.

Each key is the canonical digest of an object with scope, premise and
claim fields. For the direct claim, scope is the indicator, method,
population, context and observation record. For interpretive claims use
the digest of the validated scope extended with claims, alternatives and
limitations. The premise is its role name or the escaped alternative path.
An altered challenge set invalidates prior interpretive bindings. Resolve
current eligibility afresh at use and retain the exact decision snapshot
for historical replay.

Missing decisions default to unresolved. Unsupported interpretation blocks
use. A scope mismatch withholds both positive and negative transfer. An
in-scope exclusion is decisive. Gaps and conflicts otherwise leave the
interpretation unsupported by sufficient evidence. Even an entirely
supported set reports only conditional applicability. Always retain the
separate status for the direct observation.

Invalid pins, ambiguous claim reuse and malformed records raise DataError.
The profile admits up to 4096 named alternatives. Exceeding the bound
or selecting an unknown profile raises UnsupportedOperation.
