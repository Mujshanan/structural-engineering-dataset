# Reinforced-Concrete Building Methodology (Draft)

Status: DRAFT, version 0.1.0. Not approved for project use.

## Purpose and scope
A jurisdiction-neutral workflow for building-scale reinforced-concrete design, linking project brief, design basis, actions, structural analysis, member design, foundations, detailing, independent checking and deliverables. This is a process framework, not a substitute for governing standards, licensed code text, competent engineering judgment or statutory review.

## Workflow and hold points
1. Project definition: confirm use, occupancy, design life, site, scope, interfaces, risk/consequence category and deliverables.
2. Design basis approval (HOLD): identify authority having jurisdiction, legally adopted code family, exact editions/amendments, units, materials, exposure, fire, durability, geotechnical and hazard bases.
3. Actions and combinations: record permanent, imposed, environmental, accidental and construction-stage actions as applicable, including source, derivation, units, distribution and approval.
4. Structural system and analysis: document load path, stability system, diaphragm assumptions, idealization, mass source, restraints, stiffness assumptions, second-order effects, solver and settings.
5. Model verification (HOLD): check topology, connectivity, supports, releases, constraints, units, loads, reactions, equilibrium, stability, convergence and independent references.
6. Member/system design: slabs, beams, columns, walls, diaphragms, collectors, transfer elements and other applicable components; address strength, serviceability, robustness and detailing.
7. Foundation interface (HOLD): use approved geotechnical parameters; coordinate actions, settlement, groundwater, construction sequence and foundation system.
8. Detailing/constructability: verify anchorage, development, laps, confinement, spacing, cover, congestion, joints, openings, tolerances and buildability.
9. Independent check (HOLD): define scope and independence proportionate to risk; close comments with evidence.
10. Coordinated issue (HOLD): reconcile calculations, model, drawings, schedules, specifications and BOQ; record authorized approvals and transmittal.

## Minimum evidence
Approved design basis and code register; site/geotechnical sources; action register and combination manifest; model/input manifest, solver/version and hashes; verification report and independent references; member calculations and reinforcement schedules; drawing/model/BOQ revision records; independent check plan and comment closure; final issue and approval evidence.

## CAL integration
CAL may validate completeness, schema, provenance, hash consistency, arithmetic invariants, declared ranges, reproducibility and explicitly implemented reference checks. It must not infer missing engineering inputs or treat a software run, IDS pass, checklist completion or AI explanation as proof of structural adequacy. Unsupported regimes, missing evidence, ambiguous code selection or unresolved critical comments return ABSTAIN/HOLD, not PASS.

## Jurisdiction configuration
Use a project-specific code profile. Do not silently assume KSA/SBC, Eurocodes, ASCE/ACI/AISC, BS or another family. Confirm current local adoption, amendments, authority requirements and licensed text. Record clause identifiers and implementation provenance without copying protected clause text.

## Limitations
This draft supplies no design equations, load values, partial factors, reinforcement rules, detailing dimensions or acceptance limits. Special systems, fire, seismic systems, prestressed/precast/post-tensioned concrete, temporary works and construction-stage conditions require scoped specialist procedures and validation.
