# Plan: the whole life of a LEED / Appendix G energy model

## Goal

One tool that carries an energy model from the drawings to an accepted submittal, that an engineer
can use without typing a command, and that never puts a number into a model or a document without
saying where the number came from.

## The two rules everything else follows

1. **Provenance or "to confirm".** Every value in the project carries its source (drawing, sheet,
   revision, position; or clause; or calculation) and a state: *confirmed* (by a person or by a rule),
   *assumed* (a labelled placeholder), or *to confirm*. Automation may propose; only confirmed values
   are presented as facts, and every result says which assumed values it rests on. This is what lets
   "fully automatic" and "no invented numbers" hold at the same time.
2. **Two independent checks before FAIL.** A finding is a FAIL only when the requirement and the
   number are each established twice by different means (the seeded-fault lab and a hand calculation
   or an independent tool). One reading of a clause alone gives REVIEW at most.

## Architecture

```
 drawings, schedules ─┐                                   ┌─ submittal: calculator values, notes (EN/中文),
 existing IDF / OSM ──┼─►  PROJECT FILE (.prj.json)  ─────┼─ reply to review comments, owner report
 answers from people ─┘    values + source + state        └─ question list for the design team
                           drawing revisions                      ▲
                                 │ generates                      │ reads
                                 ▼                                │
                     proposed model (OpenStudio model)            │
                                 │ openstudio-standards           │
                                 ▼                                │
                     baseline ×4 ──► EnergyPlus (local, parallel, cached) ──► results
                                 ▲                                │
                                 └──── independent rule checker ◄─┘   diagnosis: symptom → ranked causes
```

- **The project file is the master, not the IDF.** Models and documents are generated from it, so a
  change recomputes only what depends on it, and every figure traces back to a source.
- **Intermediate model: OpenStudio model.** Decisive factor: openstudio-standards generates Appendix G
  baselines only from it (90.1-2019 through its stable-baseline routine; 2007 to 2013 through the
  older routine; 2016 has no dedicated routine and needs our own additions). Honeybee models (HBJSON)
  and existing IDFs are import paths. Tested: OpenStudio's reverse translator carries an IDF's
  geometry, zones, constructions, people, lights, equipment, schedules, thermostats and infiltration
  into an OpenStudio model, and drops the HVAC, which the baseline replaces anyway.
- **A generator never checks itself.** Generated baselines are checked by the independent rule checker
  in this repository (and, for 2019, can be cross-checked with PNNL's Ruleset Checking Tool).
  Disagreements are listed, never resolved silently.
- **One interface, three shells.** The interface is a local web page served by the program on
  `127.0.0.1` only. The same page runs (a) from the single-file program in the user's browser,
  (b) inside a Rhino / Grasshopper panel, (c) as the website's try-out, where the checker runs in the
  browser. Weights for the form of delivery: passing company IT (highest), no administrator rights
  (high), one code base (high), native feel (low). A signed desktop executable is the smoothest for
  individuals but costs money for a certificate and still needs IT approval, so it comes last.

## What differs from the brief, and why

- **Diagnosis first, then the interface around it, then drawings.** Agreed with the suggested order.
  Reading drawings has the largest payoff per project but also the largest risk of a wrong number, so
  it starts only after the provenance model is in daily use in the interface.
- **Cost optimisation ships without default prices.** No public cost data set is reliable across
  countries; the tool compares the size of each change unless the user supplies unit prices.
- **IES VE: read-only bridge first.** IES exposes a Python scripting interface that reads model data
  and results. A results bridge into the diagnosis and submittal steps is feasible; generating IES
  models is not planned. Priority: after the EnergyPlus life cycle works end to end.
- **EnergyPlus is not bundled yet.** Its licence allows redistribution, but bundling quadruples the
  download and complicates IT review. The program finds an installed EnergyPlus (also the one inside
  OpenStudio or Ladybug Tools) and says what to install if none is found.

## Weights of the pain points (see docs/PAINPOINTS.md for all 35)

| Group | Weight | Why |
|---|---|---|
| Symptom → cause (5–9, 26, 30) | Highest | It drives the length of every loop the others go through |
| Interface (35) and clause → field (1, 3) | Highest | Decides whether anyone gets as far as the diagnosis |
| Company IT (32) | High, a gate | Zero value if it cannot be started on the user's computer |
| Baseline generation (2) | High | The largest single block of manual work for EnergyPlus users |
| Drawings and revisions (10–12, 15–17, 21) | High, later | Largest payoff, largest correctness risk |
| Submittal and review comments (5, 18–24) | Medium-high | Visible at the end, depends on everything before |
| Trade-offs for the owner (8, 13, 14, 31) | Medium | Needs fast, cached simulation first |
| People and estimates (4, 25, 27–29) | Medium | Largely a by-product of provenance and explanations |

## Stages (each one usable through the interface)

1. **0.3 — Interface and diagnosis.** Local interface with the life-cycle line, bilingual, light and
   dark; project file with provenance states; import of finished runs; diagnosis with what happened /
   why it matters / where to fix it; 3-D view coloured by problem; package export and sign-off.
2. **0.4 — Run and explain.** Local simulation runs (parallel, cached, with time estimate) from the
   interface; symptom → cause ranking learned from an enlarged fault lab; model summary for handover;
   sanity ranges from public benchmarks.
3. **0.5 — Baseline.** IDF / HBJSON → OpenStudio model → baseline through openstudio-standards,
   cross-checked; clause → field guide as a pre-run check.
4. **0.6 — Submittal.** Filling the user's own calculator workbook; bilingual modeling notes; tariff
   and parking ventilation calculations with their legal basis; glossary.
5. **0.7 — Drawings.** Deterministic extraction from vector PDF / DWG schedules; conflicts and
   revisions; question list for the design team.
6. **0.8 — Options and review.** Sensitivity, routes to a threshold, ranges for early-stage results;
   pre-review and drafting replies to review comments.
7. **Later.** Rhino package, IT review pack, signed builds, IES results bridge.

## Risks

1. **A misread clause** (highest): mitigated by rule 2 above and by keeping unverified rule packs at
   REVIEW.
2. **A wrong number read from a drawing**: mitigated by rule 1; a value without a located source is
   never shown as a fact.
3. **Scope**: the life cycle is large. Each stage must stand on its own; a stage is not "done" until
   its pain points are verified by someone who did not build it.
4. **Dependencies for baseline generation** (OpenStudio and its Ruby standards library) conflict with
   "nothing to install". They are optional: the checker and the interface never need them.

## Needed from the maintainer

- The text of 90.1-2016 and 2019 (to verify those rule packs).
- A decision on paying for a code-signing certificate (only when a desktop executable is built).
- Real, anonymised review comments, when colleagues are willing to share them.

## Working principle: the program drafts, the person approves

prereview is not a checker run at the end of work done by hand. At every station the intended order is:
the program produces the draft (the model, the baselines, the figures, the reply), shows what it did and
what changed against the version before, and the person approves or declines. A revision to a model is
always a proposal written as a copy beside the original; nothing is overwritten and nothing is changed
without a decision, and declining needs a reason.

Where this stands: reading finished runs, diagnosis, the submittal figures and the corrected baseline
file follow this order today. Generating the proposed model and the baselines, and writing a proposed
revision of the proposed model for approval, are not built yet.
