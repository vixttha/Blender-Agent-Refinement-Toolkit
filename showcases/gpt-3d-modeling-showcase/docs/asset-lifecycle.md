# Asset lifecycle

Use explicit states:

- **Proposed:** described in a plan; not implemented.
- **Implemented:** source or artifact exists.
- **Automated-verified:** named checks passed on an exact SHA.
- **Visually reviewed:** specified views or animation samples were inspected and findings recorded.
- **Owner-accepted:** the owner explicitly accepted the exact candidate.
- **Archived:** source, artifacts, evidence and provenance are durably preserved.

These states are not interchangeable. Automated CI passing does not imply visual quality or owner acceptance.

## Lifecycle

Concept → rights/provenance intake → source authoring → native project → interchange export → viewer → automated validation → visual review → Internal Auditor → owner decision → archive.

Every transition records its evidence. Failed and superseded attempts remain traceable. Derived assets identify their parent digest and transformation parameters.
