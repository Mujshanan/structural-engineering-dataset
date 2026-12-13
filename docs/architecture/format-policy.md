# Canonical Format and Interchange Policy

## Decision

The repository and Tessera use four deliberately separated format layers:

| Layer | Canonical formats | Authority and responsibility |
|---|---|---|
| Logic and structured data | JSON/XML + Python | Canonical engineering definitions, schemas, parameters, rules, calculations, workflows and machine-readable results |
| BIM/CAD interchange | IFC + DXF | Exchange of structural models, geometry, object properties and drawings with external applications |
| Tabular data and documentation | CSV + Markdown | Tabular catalogs, schedules, quantities, registries, technical notes and human-readable development documentation |
| Report presentation | Typst | Calculation sheets, design reports, technical submissions and formatted engineering documents |

## 1. Logic and structured data: JSON/XML + Python

- JSON is the default machine-readable format for library entries, schemas, project configuration, parameters, dependency manifests, code-reference metadata, workflow definitions, result records and evidence manifests.
- XML is supported where required by external schemas, standards or application interfaces. It is not a second competing default for repository-native records.
- Python contains executable engineering calculations, validation, orchestration, transformations and adapters.
- JSON Schema defines and validates JSON contracts. XML documents must be validated against their applicable XSD or other declared schema.
- Each record must declare schema/version identity, units, provenance and applicable scope where relevant.
- Canonical hashes must be computed from a documented deterministic serialization and normalization procedure. Do not hash arbitrary pretty-printed JSON or assume semantically equivalent XML has identical bytes.

## 2. BIM/CAD interchange: IFC + DXF

- IFC is the preferred open BIM exchange representation for building and infrastructure objects, spatial structure, relationships, properties and quantities where the relevant IFC schema supports them.
- DXF is used for CAD drawing exchange, 2D drafting geometry and compatible annotation/layer structures.
- IFC and DXF are interchange artifacts, not the authoritative home of engineering design logic or calculation algorithms.
- Import/export adapters must record source application, schema/version, units, coordinate reference, mapping decisions, unsupported entities and round-trip limitations.
- Geometry or properties lost in conversion must be reported explicitly; adapters must not silently invent missing engineering semantics.
- Native application formats may be retained as external project artifacts where needed, but must not replace the canonical repository contracts.

## 3. Tabular data and documentation: CSV + Markdown

- CSV is for flat, tabular data such as section properties, material tables, load schedules, quantity schedules and benchmark input/output tables.
- Every CSV dataset must have a documented delimiter, encoding, header, units, null representation, identifier key, source and schema/version. Avoid embedding nested structures in CSV cells; use references to JSON records instead.
- Markdown is the default human-readable format for architecture, methodology, source notes, engineering assumptions, development guides, review decisions and validation summaries.
- CSV and Markdown document or expose information; they do not override the canonical JSON/Python definitions.

## 4. Report presentation: Typst

- Typst is the standard report composition and presentation layer for calculation sheets, design reports, technical submissions and other paginated engineering documents.
- Typst templates consume structured calculation results, citation records, project metadata and verification evidence.
- Typst templates must not independently reimplement engineering calculations. They format and explain the results supplied by the logic layer.
- Generated reports must record the source result identifiers/hashes, template version, code-reference editions and verification status.
- PDF is a rendered delivery artifact, not the editable canonical source. Keep the Typst source and generation manifest with the project outputs.

## Data flow

```text
JSON / XML + Python
  canonical definitions, calculations, workflows and results
       |
       +------> IFC / DXF adapters ------> BIM and CAD exchange
       |
       +------> CSV / Markdown ----------> Tables and documentation
       |
       +------> Typst -------------------> Calculation sheets and reports
       |
       +------> CAL ---------------------> Verification and evidence
```

## Non-negotiable boundaries

1. One authoritative representation per type of information; derived exports identify their source.
2. Do not duplicate engineering formulas in Typst, DXF, IFC property sets or CSV.
3. Every transformation must be explicit, versioned and testable.
4. Units, coordinate systems, identifiers, null semantics and provenance must survive transformations or be reported as losses.
5. CAL verifies the exact canonical inputs, implementation versions, interchange transformations and outputs relevant to a run.
6. A successful file export is not proof of engineering correctness or semantic round-trip fidelity.
