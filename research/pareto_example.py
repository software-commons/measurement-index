"""Synthetic consumer order over two objectives and one independent guard."""

from measurement.pareto import PROFILE, SCOPE
from .limits_example import pin, exact, endpoint


def axis(key, preference):
    return dict(measure=pin(key), unit=pin(key + "-unit"), direction=pin(key + "-direction"),
                preference=preference)


def row(key, cost, quality, delay):
    return dict(subject=pin(key), evidence=pin(key + "-evidence"),
                values=dict(cost=exact(cost), quality=exact(quality), delay=exact(delay)))


def example():
    allowed = dict(kind="upper", upper=endpoint(10, True))
    axes = dict(cost=axis("cost", "minimize"), quality=axis("quality", "maximize"),
                delay=dict(axis("delay", "constraint-only"),
                           guard=dict(rule=pin("deadline"), allowed=allowed)))
    return dict(profile=PROFILE, scope={k: pin(k) for k in SCOPE}, axes=axes,
                alternatives=dict(a=row("a", 5, 8, 10), b=row("b", 4, 6, 8),
                                  c=row("c", 6, 8, 7), d=row("d", 1, 10, 11)))
