"""Standalone high-cardinality development probe. No external observations."""

from fractions import Fraction
from statistics import median

from commons_engine import UnsupportedOperation, digest, encode

from measurement.exact import parse_rational, render
from measurement.sample import PROFILE, summarize
from measurement.units import PROFILE as UNIT_PROFILE


def check():
    unit = dict(kind="time", basis="clock", origin="absolute", dimension={"t": render(Fraction(1))})
    system = encode(dict(profile=UNIT_PROFILE, units={"s": unit}, edges=[]))
    ref = dict(id="example", revision=1, sha256="a"*64)
    for n in (65535, 65536, 65537):
        values = [(i*277) % 65536 for i in range(n)]
        entries = {str(i): render(Fraction(x)) for i, x in enumerate(values)}
        raw = encode(dict(profile=PROFILE, eligible=list(entries), closed=True, method=ref,
                          frame=ref, system=digest(system), unit="s", scale="ratio",
                          grain="individual", values=entries, op="quantile",
                          probability=render(Fraction(1, 2)), estimator="linear-end-knots"))
        try:
            report = summarize(raw, digest(raw), system)
        except UnsupportedOperation as error:
            if n != 65537 or str(error) != "/eligible: sample limit":
                raise
            print(n, str(error))
        else:
            if n == 65537 or parse_rational(report["value"]) != Fraction(median(values)):
                raise ValueError(f"incorrect boundary result at {n}")
            print(n, report["value"])


if __name__ == "__main__":
    check()
