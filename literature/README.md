# Engineering Literature Library

This library is the controlled technical knowledge source for the engineering office and its automation workflows.

## Purpose
Capture standards, codes, professional guidance, technical manuals, research papers, case studies, and benchmark publications. Convert selected knowledge into reviewed office methods, procedures, templates, and verification tests.

## Source classes
- `CODE_STANDARD`: legislation, adopted codes, standards, national annexes.
- `PROFESSIONAL_GUIDANCE`: institution guidance and manuals of practice.
- `TECHNICAL_MANUAL`: handbooks, design guides, software manuals.
- `RESEARCH`: journal papers, conference papers, theses.
- `CASE_STUDY`: documented projects and post-project reviews.
- `BENCHMARK`: published analytical or experimental reference problems.
- `BIM_SPECIFICATION`: IFC, IDS, information-management and exchange specifications.

## Control rules
1. Record the exact edition, publication date, jurisdiction, source URL, access date, and rights status.
2. Never mark a source current without checking the issuing body or official catalogue.
3. Keep superseded editions for historical traceability; mark them superseded rather than deleting them.
4. Do not redistribute copyrighted documents unless the licence or permission allows it. A public URL is not a redistribution licence.
5. Record page, clause, equation, figure, or table references for every extracted technical requirement.
6. Separate source statements from office interpretation and engineering judgment.
7. A literature record is not an approved office procedure. Approval requires documented technical review.
8. Do not use research papers or case-study drawings as proof of code compliance without independent assessment.

## Linked registers
- `source_register.csv`: bibliographic and rights metadata.
- `methodology_register.csv`: methods extracted for possible office use.
- `standards_register.csv`: codes and standards applicability/status.
- `literature_record.schema.json`: machine-readable source metadata contract.

## Lifecycle
`DISCOVERED → SCREENED → EXTRACTED → TECHNICALLY_REVIEWED → APPROVED_FOR_USE`

Alternative terminal states: `REJECTED`, `SUPERSEDED`, `WITHDRAWN`.

## Approval
The technical lead or delegated discipline lead approves any method derived from literature before it becomes an office standard. Statutory requirements and licensed standards take precedence over this repository.
