"""A synthetic local dependency diamond for common interpretation checks."""

from commons_engine import digest, encode


def example():
    def entry(**data):
        return dict(data, evidence=["fixture"])

    def row(key, label, revision, parents=(), aliases=()):
        return entry(id=key, label=label, aliases=list(aliases),
                     facts=dict(revision=entry(value=revision), shared=entry(value=key != "d")),
                     links=[entry(relation="needs", id=p) for p in parents])

    records = [row("d", "Estimate", None, ["c", "b"]),
               row("c", "Time", 2, ["a"], ["duration", "a"]),
               row("b", "TIME", 1, ["a"], ["duration"]),
               row("a", "Basis", 2, aliases=["source"])]
    threshold = {"lte": [{"input": "minimum"}, {"field": "revision"}]}
    operations = {
        "read": entry(kind="get", explanation="Resolve one definition."),
        "find": entry(kind="search", explanation="Search literal identity text."),
        "fields": entry(kind="compare", explanation="Compare recorded metadata only.",
                        fields=["shared", "revision"]),
        "direct": entry(kind="traverse", explanation="Read direct prerequisites.", relation="needs"),
        "closure": entry(kind="dependencies", explanation="Order local prerequisites.", relation="needs"),
        "select": entry(kind="filter", explanation="Partition by minimum revision.",
                        inputs=dict(minimum="integer"), expression=threshold),
        "check": entry(kind="rule", explanation="Test revision and shared status.",
                       inputs=dict(minimum="integer"), output="boolean",
                       expression={"all": [threshold, {"field": "shared"}]})
    }
    return dict(contract="software-commons/1.0", dataset="measurement-controls", edition="0.1.0",
                source=digest(encode(records)), requires=sorted(op["kind"] for op in operations.values()),
                schema=dict(id="measurement/synthetic", edition="0.1.0",
                            fields=dict(revision="integer", shared="boolean")),
                rules=dict(edition="0.1.0", operations=operations), records=records,
                coverage=dict(scope="Common operation development exercises",
                              limitations=["Synthetic records only"],
                              exclusions={"rank": "No ranking policy", "compose": "No text product"}),
                evidence={"fixture": dict(locator="research/common_example.py",
                                          revision="1", status="provisional")})
