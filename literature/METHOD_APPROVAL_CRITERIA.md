# Method Approval Criteria

A source, method, office procedure, template and CAL test have different approval states. Approval of one does not automatically approve the others.

## Source screening
- Bibliographic identity and publisher verified.
- Edition, publication date and current/superseded status checked.
- Jurisdiction and intended scope recorded.
- Rights and redistribution status recorded.
- Primary source preferred over secondary summaries.

## Technical extraction
- Claims are linked to exact page, clause, equation, table or figure.
- Assumptions, boundary conditions and limitations recorded.
- Units, sign conventions and notation normalized without changing source meaning.
- Any conflict with adopted codes or authority requirements flagged.
- Research claims distinguished from normative requirements.

## Method review
- Applicable project/jurisdiction stated.
- Inputs and outputs defined.
- Applicability envelope and unsupported regimes stated.
- Independent verification route identified.
- At least one positive and one negative test case defined where practical.
- Numerical tolerances and acceptance criteria justified.
- Software, solver and reference-data versions pinned.

## Office procedure approval
- Competent discipline lead review completed.
- Responsibilities and independent checking defined.
- Required records and evidence identified.
- Exception and escalation paths defined.
- Document owner, approver, version and review date assigned.

## CAL implementation
- Deterministic checks have explicit inputs, outputs and failure modes.
- Source requirements and implementation are traceably linked.
- Tests cover nominal, boundary, malformed and unsupported cases.
- PASS, FAIL and ABSTAIN semantics are defined.
- Evidence is hash-bound to inputs, software versions and outputs.
- Automated verification is not presented as engineer authorization.

## Status vocabulary
- DISCOVERED: source identified, not assessed.
- SCREENED: identity, scope and rights preliminarily checked.
- EXTRACTED: technical content captured with pinpoint references.
- TECHNICALLY_REVIEWED: content and limitations reviewed by a competent person.
- APPROVED_FOR_USE: explicitly approved for a defined office purpose and applicability envelope.
- REJECTED / SUPERSEDED / WITHDRAWN: retained for traceability, not used as current authority.

Never use a source's public availability, a software example's successful run, a competition award, or a planning approval as proof of structural adequacy.
