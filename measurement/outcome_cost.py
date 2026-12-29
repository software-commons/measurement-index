"""Bound a complete event ledger to the outcomes of a single exposure frame."""

from fractions import Fraction

from commons_engine import UnsupportedOperation, digest, encode, parse

from .accounting import reconcile
from .exact import Arithmetic, parse_rational, render
from .expression import fields, name, require
from .method import check_ref, consistent_pins
from .population import account

PROFILE = "measurement/outcome-cost/1"
PINS = ("question", "period", "accounting_boundary", "denominator",
        "opportunity_mapping", "price_basis", "uncertainty")
PREMISES = ("frame", "exposure", "outcome-rule", "mapping", "events", "allocation",
            "additivity", "valuation", "origin", "uncertainty")
ORIGINS = {"observed": {"measured", "billed"}, "derived": {"derived"},
           "modeled": {"modeled"}, "extrapolated": {"extrapolated"},
           "counterfactual": {"counterfactual"}}


def binding(pin, premise):
    return digest(encode(dict(request=pin, premise=premise)))


def _request(doc):
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("unknown outcome cost profile")
    fields(doc, ("profile", "scope", "ledger", "population", "proportion",
                 "origin", "overhead", "uncharged", "quantity", "unit"), "")
    if name(doc["origin"], "/origin") not in ORIGINS:
        raise UnsupportedOperation("unsupported cost basis")
    for k in ("proportion", "overhead", "quantity", "unit"):
        name(doc[k], "/" + k)
    fields(doc["scope"], PINS, "/scope")
    for key in PINS:
        check_ref(doc["scope"][key], "/scope/" + key)
    free = doc["uncharged"]
    require(type(free) is dict, "/uncharged", "expected explanations")
    if len(free) > 4096:
        raise UnsupportedOperation("uncharged limit")
    for key, ref in free.items():
        check_ref(ref, "/uncharged/" + name(key, "/uncharged"))
    return list(doc["scope"].values()) + list(free.values())


def assess(raw, expected_digest, ledger_bytes, system_bytes, population_bytes, *, decisions):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected outcome cost digest")
    refs = _request(doc)
    ledger = reconcile(ledger_bytes, doc["ledger"], system_bytes)
    population = account(population_bytes, doc["population"])
    expenses = parse(ledger_bytes)
    basis = expenses["basis"]
    require(all(doc[k] == basis[k] for k in ("unit", "quantity")), "/ledger",
            "unexpected resource quantity or unit")
    refs.extend(basis[k] for k in ("identity", "additivity", "allocation", "valuation", "coverage"))
    events = expenses["events"]
    refs.extend(e["source"] for e in events.values())
    consistent_pins(refs)
    require(doc["proportion"] in population["proportions"], "/proportion", "unknown proportion")
    ratio = population["proportions"][doc["proportion"]]
    success = population["sets"][ratio["numerator"]]
    exposure = population["sets"][ratio["denominator"]]
    possible = set(exposure["included"]) | set(exposure["pending"])
    overhead = doc["overhead"]
    require(overhead not in population["sets"]["universe"]["included"],
            "/overhead", "overhead collides with opportunity")
    beneficiaries = {share["beneficiary"] for e in events.values() for share in e["shares"].values()}
    beneficiaries.discard(overhead)
    free = set(doc["uncharged"])
    require(not free & beneficiaries and (free | beneficiaries) <= possible,
            "/uncharged", "inconsistent beneficiary or uncharged declaration")
    missing = sorted(set(exposure["included"]) - beneficiaries - free)
    charges = {k for e in events.values() for k in e["shares"]}
    residual = sorted(e["residual"]["id"] for e in events.values()
                      if parse_rational(e["residual"]["fraction"]) > 0)
    omitted = sorted(charges - set(ledger["charged"]))
    origins = {e["origin"] for e in events.values()}
    require(type(decisions) is dict, "", "expected host decisions")
    review = {}
    for k in PREMISES:
        state = decisions.get(binding(pin, k), "unresolved")
        require(state in ("supported", "excluded", "conflicting", "unsupported", "unresolved"),
                k, "invalid decision")
        review[k] = state
    result = dict(request=pin, review=review, ledger=ledger, population=population,
                  quantity=basis["quantity"], unit=basis["unit"],
                  origin=doc["origin"], ledger_origins=sorted(origins), residual=residual,
                  omitted=omitted, unaccounted=missing, proportion=doc["proportion"],
                  success_count=len(success["included"]), exposure_count=len(exposure["included"]))
    states = set(review.values())
    if ("excluded" in states or ledger["status"] == "incompatible" or
            not origins <= ORIGINS[doc["origin"]]):
        return dict(result, status="incompatible")
    if "unsupported" in states:
        return dict(result, status="unsupported-interpretation")
    if (states != {"supported"} or missing or omitted or residual or
            ledger["status"] != "conditional" or ratio["status"] == "insufficient"):
        return dict(result, status="insufficient-evidence")
    if not success["included"]:
        return dict(result, status="undefined", reason="no qualifying outcomes")
    total = parse_rational(ledger["total"])
    value = Arithmetic().apply("divide", total, Fraction(len(success["included"])))
    return dict(result, status="conditional", per_outcome=render(value))
