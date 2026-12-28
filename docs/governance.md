# Scope and publication controls

Measurement Index owns the theory, machine-readable measurement specification and a finite reference collection. The proposed first collection covers duration, eligible count, proportion, exposure rate, finite-sample arithmetic mean, empirical quantile and ordered judgment. None is published by this adoption change.

An owner can introduce an independently versioned measure, dimension, unit, instrument or rule in a separate namespace, without registering it here. A claim about another owner's entity must bind the owner, immutable edition, target and digest. The owner supplies the scientific argument and local qualification. A package cannot require a live service, select executable code or transfer a decision from one authority to another. Generic interpretation belongs to Commons Engine. Applications own specialized computation and user decisions.

## Pins

| Role | Immutable input |
| --- | --- |
| SCES 1.0 | [Evidence policy](https://github.com/software-commons/.github/tree/ab26f278422772f2d9e5d4dd016407d14372a710) |
| SCIRS 2.0 and action profile | [Organization standard](https://github.com/software-commons/.github/blob/efaa64cf272f219f03ea78433f0db3d05182d8a3/docs/standards/SCIRS_2_0.md) |
| Common reader | [Commons Engine 1.1.1](https://github.com/software-commons/commons-engine/tree/a86b40ced8a6c064b47033a14bcfcbd16f16a35f) |

Use the exact SCES checkout for its validator and research protocol. Install its tools/sces/requirements.txt in a project-local environment. From this repository run the following commands with the checkout in ../sces.

```sh
python -I -B ../sces/tools/sces/validate.py --policy-only
python -I -B ../sces/tools/sces/validate.py --repo . --repository software-commons/measurement-index
python -B -m unittest discover -s tests
```

## Admission and review

The predicate manifest lists minimum scope dimensions. Include every additional material dimension. Check terminology and identities against the controlling edition, units and transformations against their defining authorities, statistical claims against primary methodological work, and instruments against their protocols and applicable validation evidence. A derived claim requires qualified premises, method bytes and reproducible steps. Record opposite findings and distinguish missing evidence from negative evidence.

Store leads in registry/candidates, governed identities in registry/entities, coverage in registry/coverage, source inspections and claims in sces/records, permitted bytes in sces/artifacts and discovery logs in research. Domain schemas belong in schemas/domain. Cite an exact passage with rights and retrieval evidence. A fresh independent execution must reopen the source, assess the exact claim before reading the research rationale and reproduce consequential calculations. Never promote test fixtures.

## Publication boundary

The default branch requires strict pull-request checks for SCES and domain validation, no force pushes or deletion, and authorized review of policies, workflows, mappings and release paths. Confirm enforcement on GitHub before relying on it. Protection and release authorization are unverified at bootstrap. The workflow cannot publish.

No active selection means no canonical dataset. Before activating one, require the pinned interpretation check, operational reviews, full validation against a trusted base, an immutable source snapshot, exact selected claims and domain bindings, independent replay and approval of the precise distribution bytes. Preserve earlier decisions and artifacts. Withdraw affected authorizations on invalidation and publish linked corrections. Never promote development output by tagging it.
