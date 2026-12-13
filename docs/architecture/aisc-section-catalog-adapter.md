# AISC Shapes Database v16.0 workbook adapter and upstream comparison

## Purpose

The repository contains two separate tools:

- \`tools/aisc_shapes_adapter.py\` ingests an authorized AISC Shapes Database v16.0 workbook and preserves paired US customary/metric values.
- \`tools/compare_aisc_upstream.py\` compares a locally generated catalog against the 14 CSV files in the pinned \`axaltamirano/steel-design\` snapshot, grouped into 13 AISC families.

Neither tool is a section-design calculator, engineering approval, CAL certificate, or redistribution permission.

## Source workbook layout

The ingestion adapter expects the \`Database v16.0\` worksheet with 166 columns:
- A:CF — US customary values and identifiers.
- CG:FJ — corresponding metric values and identifiers.

The metric group omits the \`Type\` and \`T_F\` fields. The adapter checks this header correspondence and fails closed if the workbook layout differs.

Blank cells and source dash markers are represented as JSON null / empty CSV fields. Other source text and numeric values are retained. Every property is paired as \`us_customary\` and \`metric\`; the adapter does not convert units. It also extracts each property's original Readme description and exact US/metric source-column locations.

## Run locally

Install development dependencies:

\`\`\`bash
python -m pip install -r requirements-dev.txt
\`\`\`

Generate the local catalog from an authorized workbook:

\`\`\`bash
python tools/aisc_shapes_adapter.py /path/to/Aisc-shapes-database-v16.0.xlsx
\`\`\`

Default outputs are written to \`generated/aisc-shapes-v16.0/\`:
- \`aisc-shapes-v16.0.json\` — normalized catalog records.
- \`aisc-shapes-v16.0.csv\` — flat table with explicit unit-system suffixes.
- \`manifest.json\` — source workbook hash, output hashes, record counts and non-approval status.

## Run the all-field upstream comparison

Check out the exact upstream revision and provide the directory containing its 14 CSV files from \`src/steel_design/data/\`. The expected full commit is:

\`\`\`text
2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7
\`\`\`

Run:

\`\`\`bash
python tools/compare_aisc_upstream.py \\
  generated/aisc-shapes-v16.0/aisc-shapes-v16.0.json \\
  /path/to/steel-design/src/steel_design/data \\
  --upstream-commit 2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7
\`\`\`

The default report is \`generated/aisc-upstream-comparison.json\`. Override it with \`--output path/to/report.json\`.

The comparison tool:
- Requires the 14 known CSV files and checks their required identifier and manual-label headers.
- Groups \`hss_rect.csv\` and \`hss_round.csv\` into the single HSS family.
- Matches rows by \`EDI_Std_Nomenclature\`.
- Compares \`AISC_Manual_Label\` and \`T_F\` as text/null fields.
- Compares every common CSV property field against the local record's \`properties[field].us_customary\` value.
- Uses exact decimal equality (zero absolute and relative tolerance); it does not round values or silently convert units.
- Reports missing/extra/duplicate/blank identifiers, fields absent from the local catalog, null mismatches, nonnumeric values, numeric mismatches, and text mismatches separately.
- Records the upstream commit, per-file SHA-256 hashes, deterministic directory hash, catalog JSON hash, per-family field coverage and comparison counts.

Exit status is \`0\` only when no differences or duplicate/blank identifiers are found; it returns \`2\` when differences are reported. A successful data comparison is not a CAL PASS and does not establish that the two sources are independent or authoritative.

The tool is designed to run against local clones so the exact CSV bytes and full commit can be retained. The committed tests use synthetic fixtures; the pinned real upstream snapshot and the privately held workbook still need a local end-to-end comparison run.

## Data rights and trust boundary

Generated catalog and comparison outputs are local and ignored by Git. Do not commit or redistribute AISC-derived output until the relevant data-rights review is complete. Successful parsing or matching proves only conformance to the comparison procedure and inputs. It does not prove source accuracy, code compliance, design adequacy, or licensing rights. Production adoption remains ABSTAIN pending provenance, rights review, engineering validation and CAL evidence.


## Run the comparison in GitHub Actions with a private catalog

The repository includes `.github/workflows/aisc-private-upstream-comparison.yml`. It is deliberately `workflow_dispatch`-only: it does not run on pull requests, pushes, or forks, and it does not expose the private-input token to untrusted PR code.

### One-time private input setup

1. Create or use a **private GitHub repository** that you control. Store the authorized `aisc-shapes-v16.0.json` there (for example, at the repository root). Do not add the catalog to this public repository.
2. Create a fine-grained GitHub token restricted to that private input repository, with **Contents: read-only** permission. Add it to this public repository's Actions secrets as `AISC_INPUTS_READ_TOKEN`. Do not use a broad personal access token if a repository-scoped token is available.
3. Calculate the SHA-256 of the exact JSON file and retain it alongside the private input. The workflow requires this expected hash and verifies it before comparison.

### Run

On the public repository's Actions tab, select **Private AISC catalog comparison** → **Run workflow**. Supply:
- the private input repository as `owner/repository`;
- its branch, tag, or immutable commit ref;
- the catalog path within that private repository;
- the exact 64-character SHA-256 of the catalog JSON.

Select the comparison branch when dispatching the workflow so the code under review is what executes. The upstream source is checked out at the pinned commit `2a81841a18721d5e461b8f8bc8bc5e7e3f880ea7`, not at a moving branch.

### Privacy and output handling

The catalog is fetched from the private repository using the read-only Actions secret. The detailed JSON comparison report is written only to the ephemeral GitHub-hosted runner's temporary directory. It is **not** uploaded as an Actions artifact, committed, cached, or published as a repository file. The workflow summary exposes aggregate counts and the MATCH/DIFFERENCES_FOUND result only; it does not print row-level property values or attach the detailed report. The runner is discarded after the job.

The public workflow code and pinned public upstream CSV checkout remain visible in this public repository. Do not place credentials in workflow inputs. Anyone with permission to dispatch workflows should be trusted to access the comparison result and its aggregate summary. Review repository Actions access and secret access policies before use.

A `MATCH` means only that this exact private catalog file matched the checked-in comparator against the pinned upstream snapshot under its declared field rules. It is not a CAL PASS, engineering approval, source-authority determination, or redistribution permission. A mismatch exits non-zero. The report's engineering approval and CAL disposition remain NOT ASSESSED.

### Current catalog hash

The recovered working copy currently has SHA-256:

`775c37ac0cbbe35a7ccf22715b28f2f8fcf084f0e6ca6660d19e172e62bd3082`

Use this only if the file placed in the private repository is byte-for-byte identical to that working copy; recompute the hash after any modification or reserialization.
