# Plan (v0.2 onward)

## What this project is

A free, offline companion for energy modelers who document EnergyPlus-family models (EnergyPlus,
OpenStudio, DesignBuilder, Honeybee) under ASHRAE 90.1 Appendix G for LEED. It keeps one traceable
chain per requirement:

    clause  →  EnergyPlus input (object, field)  →  simulated output  →  submittal figure  →  evidence

and uses that chain in both directions: forward, to produce the submittal figures with their sources;
backward, to walk from a symptom (a failed check, unmet hours, a reviewer comment) to its cause.

Every statement the tool makes carries its evidence: the clause it relies on (paraphrased), the object
and field, and the number. Where it cannot be sure, it says so and reports REVIEW, never a guess.
There is no machine-learning model in the judgment path: findings come from rules and calculations that
are tested against models with known answers.

## Why this scope

The modeler's cost is the trial-and-error loop: a problem is noticed late (at the calculator, or in a
review comment), its cause sits several steps earlier, and each attempt costs a full set of runs. The
factors, by weight:

| Factor | Weight | What the project does about it |
|---|---|---|
| Symptom cannot be traced to its cause | Highest | Diagnosis rules with evidence (unmet hours, .err triage, baseline/proposed drift) |
| Clause cannot be mapped to an input field, nor an output to a submittal figure | Highest | The traceability map (`docs/TRACE.md`), fix pointers per modeling tool, the submittal package |
| Each loop costs a full simulation set | High | `prereview precheck`: input-only checks before simulating; corrected baseline IDFs for errors with one right answer |
| The tool cannot be installed on a locked-down company computer | High, and decisive for adoption | Pure Python, no dependencies, one file (`prereview.pyz`) that runs with a Python already on the machine; nothing is uploaded |
| Design changes force re-checking everything | Medium | Re-running is cheap; reports are comparable between versions (planned: change report) |
| Reviewer comments are vague and local practice is unfamiliar to them | Medium | The package states each figure's source; a safe way to share anonymised comments feeds new rules |
| Drawings are hard to read and versions conflict | Medium, later | Planned as a separate, tool-independent module that lists uncertain items as questions instead of guessing |

## Decisions that differ from the first idea

1. **Scope extends forward to the inputs, not only "after the run".** Most errors start at "which field
   do I fill in", so input-only checks and the clause-to-field map come first. Reading drawings stays
   out for now: it cannot yet be done to the "no guessing" standard.
2. **The project does not generate baselines.** OpenStudio Standards already generates Appendix G
   baselines, but only from an OpenStudio model; workflows that produce an IDF directly cannot use it
   without losing their HVAC. An independent checker serves both camps, and a generator should not
   check itself. prereview does write corrected IDFs for the few baseline items that have exactly one
   right answer (fan power, opaque constructions, building-area lighting power).
3. **Distribution is a single file, not a new app.** A web page, even an offline one, is blocked on
   many company networks, and installers need IT approval. A dependency-free Python file runs inside
   software those companies already approve (the Python shipped with Ladybug Tools, Rhino 8 or
   OpenStudio). The browser version and the OpenStudio measure stay as convenience channels.
4. **Editions are rule packs.** The engine is edition-neutral; one pack per 90.1 edition supplies the
   numbers and clause labels. A pack whose tables were not compared with the edition's text reports
   REVIEW where it would report FAIL. See `docs/STANDARDS.md`.
5. **PNNL's Ruleset Checking Tool is complementary.** It checks 90.1-2019 through ASHRAE 229 project
   descriptions exported by the modeling software. prereview reads EnergyPlus results directly, covers
   the editions LEED v4 and v4.1 projects still use, and explains causes.

## Ground truth

A model that passed review is not treated as correct. Expected answers come from the standard's text,
from EnergyPlus's documented behaviour, and from the seeded-fault lab: prototype models into which one
known error is placed at a time. Every rule ships with a lab case or a unit test, and clean sets must
produce no FAIL.

## Licence and contributions

AGPL-3.0-or-later, the licence family the Ladybug Tools core libraries use, so it is already familiar
in this industry. Contributors sign a contributor licence agreement automatically on their first pull
request; it leaves them their copyright and lets the maintainer also offer the code under other terms.
Reports and issues need no agreement.

## Stages

- **0.2 (this release):** rule packs (2010, 2016, 2019); baseline fan power, pump power, roof and wall
  U-factors, lighting power density; per-tool fix pointers; `precheck`; `fix`; the submittal package
  (Excel and HTML) with sign-off; single-file build; OpenStudio measure; open-source setup.
- **0.3:** fenestration U-factor and SHGC, baseline equipment efficiencies, economizers; verification
  of the 2016 and 2019 packs against the text; change report between two versions of a model; browser
  version brought to parity.
- **Later:** schedule extraction from drawings and equipment schedules with source references and a
  question list; cross-credit consistency (ventilation figures shared with indoor air quality credits).

## Risks

1. **A misread clause** (highest). The lab cannot catch it, because its answers come from the same
   reading. Mitigation: paraphrased clause on every finding, unverified packs capped at REVIEW, and an
   issue template for disputed rules.
2. **Too few real review comments** to prioritise rules. Mitigation: the anonymised comment template.
3. **Maintainer time.** Mitigation: rules are small, independent and tested, so they suit first-time
   contributors.
