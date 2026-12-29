"""One shared invoice, one failed attempt and two qualifying deliveries."""

from fractions import Fraction

from commons_engine import digest, encode
from measurement.accounting import PROFILE as LEDGER
from measurement.exact import render
from measurement.outcome_cost import PINS, PROFILE
from measurement.population import PROFILE as POPULATION
from measurement.units import PROFILE as UNITS
from .limits_example import pin, q


def example():
    units = dict(profile=UNITS, edges=[], units={"credit": dict(
        kind="cost", basis="example", origin="absolute", dimension={"currency": q(1)})})
    refs = {k: pin(k) for k in ("identity", "additivity", "allocation", "valuation", "coverage")}
    basis = dict(unit="credit", quantity="cost", resource="invoice", subject="batch",
                 period="window", meter="bill", scope="whole", axis="event", closed=True,
                 permission="additive", **refs)
    shares = {k: dict(beneficiary=k, fraction=render(Fraction(n, 10)))
              for k, n in (("a", 2), ("b", 4), ("c", 3), ("admin", 1))}
    event = dict(source=pin("shared-invoice"), origin="billed", amount=q(100),
                 shares=shares, residual=dict(id="rest", reason="complete", fraction=q(0)))
    ledger = dict(profile=LEDGER, system=digest(encode(units)), basis=basis,
                  events={"bill": event}, groups=[], target="bill", parts=["bill"])
    frame = dict(profile=POPULATION, frame="batch", closure=dict(closed=True, basis="audit"),
                 opportunities={k: dict(assignment=k, sampling=k, inference=k,
                                        cluster="batch", replication="run") for k in "abc"},
                 observations={}, sets=[dict(id="success", op="predicate", rule="delivered",
                                              included=["a", "c"], excluded=["b"], pending=[])],
                 proportions={"delivery": dict(numerator="success", denominator="universe",
                                               estimand="delivered-per-attempt")})
    doc = dict(profile=PROFILE, scope={k: pin(k) for k in PINS},
               ledger=digest(encode(ledger)), population=digest(encode(frame)),
               proportion="delivery", origin="observed", overhead="admin", uncharged={},
               quantity="cost", unit="credit")
    return doc, ledger, units, frame
