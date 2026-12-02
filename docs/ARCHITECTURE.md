# Architecture

Three layers. Each can change without the others.

```
            run folders (eplusout.sql, eplusout.err, in.idf)
                               │
   ┌───────────────────────────▼───────────────────────────┐
   │ ENGINE        model.py · sqlout.py · errfile.py ·      │  reads results, knows no standard
   │               idf.py · topology.py · api.py            │
   └───────────────────────────┬───────────────────────────┘
                               │ Context (proposed, baselines, project facts, rule pack)
   ┌───────────────────────────▼───────────────────────────┐
   │ RULES         rules/*.py   one check() per module      │  logic of each requirement
   │ RULE PACKS    rulesets/pack_2010.py, _2016, _2019      │  numbers, tables, clause labels
   │               guidance.py  where to fix it per tool    │
   └───────────────────────────┬───────────────────────────┘
                               │ list of Finding
   ┌───────────────────────────▼───────────────────────────┐
   │ OUTPUTS       report/html.py   review report           │
   │               package.py + xlsx.py   submittal package │
   │               fix.py   corrected baseline IDFs         │
   └───────────────────────────────────────────────────────┘
        cli.py · the browser build · the OpenStudio measure · the Honeybee script all call api.py
```

## Engine

- `ModelRun.load(path)` pairs one run's files by name and never mixes runs.
- `SqlResults` is a read-only, cached view of `eplusout.sql`: tabular reports (`tabular`, `tab_si`),
  time series (`series`, `hourly`), sizing tables. Rules use EnergyPlus's own numbers wherever it
  reports them and convert inch-pound tabular output to SI.
- `Idf` is a small parser and editor that keeps the rest of the file byte-for-byte when one field
  changes. It does not know the IDD; code that edits a field documents the field position it relies on.
- `topology.py` answers "what serves this zone" from the HVAC Topology report.

## Rules and rule packs

A rule module exposes `check(ctx) -> list[Finding]`. `rules/__init__.py` runs the modules the
project's rule pack lists. A `Finding` carries a rule code, a status (FAIL, REVIEW, PASS, INFO,
SKIPPED), the message, the clause in the project's own words, evidence rows, object names, fixes, and
machine-readable `data`.

A rule pack (`rulesets/`) is data: which modules run for an edition, and the parameters they read
with `ctx.pack.param(...)`. Rules never branch on the year; they ask the pack
(`ctx.pack.fixed_baseline`, `ctx.pack.param("skylight_cap_pct")`). `ctx.firm(FAIL)` turns a FAIL
into a REVIEW when the pack's tables have not been checked against that edition's text.

Statuses mean something specific:

- **FAIL**: a reviewer would reject it, and the tool is sure of both the requirement and the number.
- **REVIEW**: likely to draw a comment, or the tool depends on a fact it inferred.
- **SKIPPED**: the data needed was not there. The message says what to provide.

## Outputs

- The review report lists what to do first, then each finding with its evidence.
- The submittal package (`package.build`) gathers the figures a submittal needs, each with the
  EnergyPlus report, table, row and column it came from, flags what it could not cross-check, and
  produces the sign-off list. `xlsx.py` writes the workbook with the standard library only.
- `fix.apply` writes corrected copies of baseline IDFs for findings marked `fixable`, and returns the
  list of changes. It never overwrites a model.

## Testing

- Unit tests build tiny SQLite files with only the tables a rule reads (`tests/synth.py`) and assert
  hand-calculated values.
- The seeded-fault lab (`tools/faultlab`) runs EnergyPlus on prototype buildings with one known error
  each and checks that the right rule fires, and that clean sets produce no FAIL. See
  `docs/FAULTLAB.md`.

## Constraints that shape everything

- Standard library only in `src/`: the tool must run where nothing can be installed, and in the
  browser build.
- No network access anywhere.
- Every claim shows its evidence; where the tool is unsure it says so.
