# CAL Test Plan — RC Building Methodology

Status: Proposed requirements only. No production implementation or engineering validation is claimed.

## Contract and provenance
- Reject design-basis records missing project ID, revision, jurisdiction, authority, code register, units or approval object.
- Reject code entries without exact edition, adoption status or source reference.
- Unconfirmed/provisional code adoption yields HOLD/ABSTAIN.
- Detect duplicate action IDs and missing units, derivation, source or approval.
- Bind each run to hashes of design basis, action register, model, solver/version, calculation inputs and evidence.
- Reject stale or mismatched revisions across model, calculations, drawings and schedules.

## Engineering data integrity
- Check units across actions, model mappings, section properties and results.
- Detect duplicate self-weight when automatic self-weight is enabled.
- Require every combination load case and every design combination to resolve.
- Require explicit action patterns/directions and sign conventions.
- Require member IDs and section/material references to resolve to declared model revision.
- Do not silently default missing critical material, geometry, restraint or geotechnical inputs.

## Numerical and independent-reference tests
- Reactions and applied actions satisfy declared global equilibrium tolerances.
- Selected member actions reproduce from pinned model and solver environment.
- Section-force extraction and sign conventions pass fixtures.
- RC section checks compared with independently prepared hand/reference calculations over positive, negative and boundary cases.
- Add flexure, axial-flexure, shear, punching, torsion and serviceability fixtures only when each check is implemented.
- Include near-limit, invalid, out-of-domain, nonconvergent and unsupported cases.
- Ensure numerical tolerance/rounding cannot turn failure into PASS.

## Human-control tests
- Missing design-basis approval blocks downstream release.
- Unconfirmed jurisdiction/code adoption yields ABSTAIN/HOLD.
- Unapproved geotechnical data blocks foundation release.
- Unresolved critical checker comments block release.
- CAL result is limited to named checks; no overall structural approval is inferred.
- Only authorized engineers can approve/release project packages.

## Evidence required per implemented check
Check ID; schema/version; input hashes; source/edition/clause identifiers; solver/library versions; fixture IDs; reference and computed result; tolerance; disposition; timestamp; reviewer and approval evidence.

## Production exit criteria
1. Code-specific requirements reviewed by qualified technical authority.
2. Independent reference dataset and hand calculations established.
3. Positive, negative, boundary and regression fixtures pass.
4. Independent reviewer signs off verification scope and limitations.
5. Abstention and evidence immutability tested.
6. Pilot runs in parallel with existing approved workflow; no automatic issue of design deliverables.
