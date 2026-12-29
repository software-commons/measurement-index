# From a target to a result

Research pass on 2026-12-29 UTC for subjects 01 and 02, with links to
calibration, validity and procedure design. This supplements the
[vocabulary search](../search.psv) and [representation analysis](representation.md).

## What evidence answers which question?

* Which relations survive the numerical representation? The representational
  account asks what structure the assignment preserves and what changes of
  representation leave an assertion meaningful. This cannot determine when
  an operator started timing.
* Which operation realizes the intended property? In the [transmitted
  excerpt](https://www.marxists.org/reference/subject/philosophy/works/us/bridgman.htm)
  Bridgman's length example makes the choice of operations consequential
  even where two practices share a name. The [historical discussion](https://plato.stanford.edu/archives/sum2015/entries/operationalism/)
  supplies context and criticism. Treat the excerpt as a limited historical
  example. It does not establish the stronger rule that distinct procedures
  must always define different properties.
* What justifies inference from a reading? [Tal's indexed abstract](https://pubmed.ncbi.nlm.nih.gov/29195647/)
  treats calibration as modeling subject to prediction and testing. His
  argument concerning the necessity of standards cannot discharge an
  applicable traceability obligation. The abstract alone cannot establish
  his derivation or validate a particular model.
* In [JCGM 200:2012](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf)
  entries 2.4–2.6 separate principle, method and procedure. Read 2.49 with
  4.1 Note 2. A device indication may need a model to yield a value of
  another kind. A single-valued algorithm can have mathematical meaning
  without being supported by a particular evaluator. These entries concern
  quantities. Do not require numerical readings for nominal classifications.

## Development decision under test

Retain the target, operational boundaries, method, procedure revision,
input kinds, model assumptions and output interpretation separately.
A downstream owner supplies these meanings and the grounds for any
equivalence. A host resolves them against pinned definitions and actual
circumstances before a [conditional check](../../docs/context.md).
A changed protocol might admit an independently qualified bridge for
a different use. Equality of readings cannot supply that bridge.

The [timing controls](../../tests/test_context.py) ask only whether the
same timing procedure was used for a broad responsiveness construct.
Assume an ideal monotonic counter with exact scale and no wrap, drift or
offset change. Subtract readings at the two events and multiply by the
scale. Client submission to first byte gives (105 − 5) × 1 ms.
Server receipt to last byte gives (145 − 45) × 1 ms. Both are 100 ms,
but the observations span different events. Changing only the scale to
2 ms per tick would also change the interpretation of 100 ticks.
Under this strict rule both kinds of difference exclude a match.
Lost scale evidence blocks agreement. Unknown event semantics prevent
interpretation. Agreement is conditional even with all four labels
matched. It says nothing about population comparability, real clock
uncertainty or the validity of responsiveness as a proxy for user experience.

## Search record and limits

Public English follow-up searches included

- `Bridgman operational analysis 1945 operational point of view 1950 pdf concepts different operations Bridgman original`
- `"The Logic of Modern Physics" "practical justification" Bridgman 1927 length pdf site:marxists.org OR site:archive.org OR site:brocku.ca OR filetype:pdf`
- `"The Operational Aspect" Bridgman concept physics length original 1927 text operations site:marxists.org OR site:brocku.ca OR site:spartan.ac.brocku.ca`
- `Eran Tal measurement model based measurement calibration original paper pdf measurement outcomes indications models`
- `"Calibration: Modelling the measurement process" Tal correction erratum indications outcomes competing account`
- `"The Logic of Modern Physics" Bridgman operationalism length critique later changed operations definition procedure`
- `site:bipm.org VIM JCGM 200 2012 corrections 2.6 2.49 4.1 indication measurement procedure`

Use the linked passages for the narrow attributions above. No correction
displacing those readings was identified in this pass. Do not count copies,
index entries or commentary as additional independent primary results.
The procedure example is synthetic. Subject closure still requires review
of the synthesis and its transfer limits.
