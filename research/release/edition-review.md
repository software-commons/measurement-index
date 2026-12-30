# First-edition development review

I reviewed the staged diff against c68f5f5b477b4a8d6cfc68cb5360de8812b9e628. The staged blobs were f90f2d5 for domain.yml, 1081f18 for combined_lab.py, 0bde4a9 for combined_projection.py, e72ef17 for first-edition.md, 33de4eb for first_edition.py and a78717b for test_first_edition.py. This was a static review only. I ran no builds, tests or qualification checks. It supplies no approval.

## Reproduction issue

The first-edition guide points directly to research/scoped-package.md. Its commands assume the historical registry and original test locations. For example, research/decision_basis.py requires tests/test_editions.py. The workflow first uses research/release/registry_epochs.py to materialize that layout with the original registry and pinned tests. Add that step before the linked commands. Use fresh external absolute paths for the view and both ZIPs.

```sh
python -B -m research.release.registry_epochs "$SCES" "$VIEW"
(cd "$VIEW" && python -B -m research.scoped_package "$SCES" "$INSPECTION" "$PREVIOUS")
```

Preserve the original evaluation time by replaying build on retained C with its trusted report digest. Running prepare again at S stamps a new evaluation time. This can change the selection, report, routing and candidate manifest. The pinned SCES validator also checks current evidence freshness.

## Identity and limits

I found no inconsistency in the staged source and candidate bindings. The transition checks ancestry and the final tree delta against S. The external report digest binds the selection and claim artifact through active_traces.active and SCES validation. The knowledge document names S and edition 1.0.0. The candidate manifest separately binds C, the tracked blob map, the three selection files and four product files. Preserve that manifest and its digest when identifying the reviewed candidate. The foundation archive alone does not identify C.

The SCES caller and adoption digest agree with AGENTS.md. I inspected the pinned evidence standard, research protocol and validator at ab26f278422772f2d9e5d4dd016407d14372a710 and local governance. The workflow exercises a disposable child and compares the library and cases to the rehearsal. It does not demonstrate independent disconnected reproduction of all five output files or protected checks on a release candidate. Those gates remain open.
