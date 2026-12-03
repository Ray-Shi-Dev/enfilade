# Pain points

The 35 problems this project exists to solve, and where each one stands. A row is **Verified** only when
its criterion is met, checked by two independent means, and re-checked by someone who did not build it.
Nothing here is marked Verified yet. Two things have moved since 0.3, and neither is enough on its own:
the rule tables agree with the standard's text and with an independent source on all 206 rows compared
([CROSSCHECK.md](CROSSCHECK.md)), and two blind tests by processes that could not see the checker caught
65% and then 73% of planted mistakes with no allowed change flagged ([BLIND-TEST.md](BLIND-TEST.md)). The
first shows the numbers are right; the second shows how much the checks still miss. A row becomes Verified
when its own "done when" is met in a blind test, and none is yet. The persona walkthroughs of the
interface have not been done by outside readers.

| # | Pain point | Approach and feature | Done when | Test | Status |
|---|---|---|---|---|---|
| 1 | Clause cannot be mapped to an input field | Traceability map (docs/TRACE.md); per-tool fix pointers on every finding; planned: clause → field guide used as pre-run check | Every rule names clause, object, field; pre-run guide covers all Table G3.1 rows | tests/test_v02.py guidance test; TRACE.md review | Partly built (14 requirements mapped; guide not built) |
| 2 | Baseline must be built by hand | IDF/HBJSON → OpenStudio model → openstudio-standards baseline, cross-checked by the independent checker | Generated baselines of the lab buildings pass every baseline rule with 0 FAIL, for each supported edition | Not yet; reverse translation tested on one lab building (geometry, loads, schedules kept; HVAC dropped as expected) | Partly built, outside this repository: a first drafter writes four orientations, sizing factors, fan power, envelope, lighting and baseline System 3 or 4 (2010), and lists the rest as questions. Self-consistent; the cross-check against openstudio-standards has not been run |
| 3 | Several ways to model the same thing (occupancy / daylight sensors) | Recommended modeling pattern per feature; recognisers for the alternatives | Each alternative pattern in the lab is recognised and checked | — | Not started |
| 4 | Knowledge gap (physics behind the inputs) | 'Why it matters' on every finding, with the reference section; shown in the interface where the work happens | Every rule has a plain-language why in both languages | ui strings test | Partly built (0.3: why for every rule; references to the Engineering Reference pending) |
| 5 | Outputs cannot be mapped to the calculator | Submittal package with source of every figure; calculator tab map; planned: fill the user's own workbook | Filled workbook reproduces hand-entered values on the lab set; formulas and macros intact | tests/test_v02.py package tests (figures); workbook filling not built | Partly built (figures and sources: built; filling the energy tables of the v4 calculator: built outside this repository, not yet opened in Excel) |
| 6 | The real cause of a run error is several steps earlier | Error-file triage (40 message kinds); planned: cause ranking from fault-lab statistics | Top-ranked cause is the seeded one in ≥ 90% of lab cases, top-3 in 100% | Fault lab | Partly built |
| 7 | Unmet hours with no findable cause | Unmet-hours diagnosis per zone (capacity, airflow, schedule, recovery, design days); widening the tolerance is flagged, never suggested | Seeded cause identified for every unmet-hours lab case in two climates | Fault lab: 37/41 in the substitute hot-humid climate, 5/5 cold; reference climate run pending | Built, not yet independently verified |
| 8 | Which parameter matters; results near a threshold | Sensitivity runs and routes to the threshold (stage 0.8) | Ranking matches a brute-force parametric run on the lab buildings | — | Not started |
| 9 | Trial and error drifts; cost of each run | Pre-run checks (precheck); corrected baselines for one-answer errors; planned: cached parallel runs with time estimate | A changed input re-runs only affected models; estimate within ±30% | tests/test_v02.py precheck, fix tests | Partly built |
| 10 | Design keeps changing; re-checking everything | Project file with dependencies; revision diff of drawings lists affected inputs and checks to repeat | A changed schedule value marks exactly the dependent results stale | — | Not started (project file core in 0.3) |
| 11 | One-way workflow: a geometry change redoes everything | Project file as master; models generated from it | Changing one room regenerates only that room's objects | — | Not started |
| 12 | Systems not yet selected | Values in state 'assumed', tracked through to every result that depends on them | Every result lists the assumed inputs behind it | tests/test_ui.py provenance tests | Partly built (0.3: states and listing; propagation to results pending) |
| 13 | Early results must not be optimistic | Results as a range with the assumed inputs and the worst case | Range contains the final result for the lab scenarios | — | Not started |
| 14 | Owner trade-offs; cost not in the model | Option runs; cheapest combination for the same result with user-supplied unit prices | With no prices, only sizes of change are compared and it says so | — | Not started |
| 15 | Consistency across credits (ventilation, fans) | Shared figures come from the one project file, with a difference check | 0 unexplained differences between exported credit figures | — | Not started |
| 16 | Equipment drawings are hard to read | Deterministic extraction from vector PDF / DWG; uncertain items become questions | Test drawing set: every schedule value correct or marked to confirm; 0 unmarked wrong values | — | Not started |
| 17 | Drawing versions and hearsay | Revisions stored with every value; conflicts listed | Every conflict in the test set listed | — | Not started |
| 18 | Calculations outside the model lack a basis (parking ventilation) | Calculation sheets with legal basis and stated assumptions | Each sheet names its basis; reviewed against the regulation text | — | Not started |
| 19 | Tariff and weather file | Dated tariff tables, in local currency, with the regulation cited; weather source recorded | Tariff cost equals a hand calculation for three load shapes | — | Not started (flat rates and EnergyPlus tariffs supported) |
| 20 | Proving a number is right | Every figure carries its EnergyPlus source; sign-off record | Every figure in the package has a source and a check state | tests/test_v02.py package tests | Built, not yet independently verified |
| 21 | Comments that drawings and data do not match | Each input's drawing reference in the notes; pre-review with a US reviewer's expectations | Each input in the notes has a located source | — | Partly built (empty source column; no drawing link yet) |
| 22 | Reviewers differ; cross-cultural clarification | Comment classification and drafted replies with evidence | Classification agrees with a human on the collected comments | Needs real anonymised comments | Not started |
| 23 | Translation of key terms | Bilingual glossary used by every generated document | One term, one translation, across all outputs | — | Partly built (interface glossary in 0.3) |
| 24 | The first review matters most | Pre-review before submission | — | Needs real comments | Not started |
| 25 | Passing knowledge to new staff | Explanations at the point of work; sign-off shows what a junior has not confirmed | A first-time junior completes the diagnosis step unaided | Persona walkthrough (screenshots) | Partly built |
| 26 | How experts debug (wrong report read, wrong question) | Diagnosis order: results valid? right report? then module by module | Lab cases with a misleading symptom are led to the cause | Fault lab | Partly built (health checks first; order not yet explicit) |
| 27 | Mid-level engineers check juniors' work by hand | Review view: open problems and unconfirmed inputs per model | — | — | Partly built (attention list in 0.3) |
| 28 | Hours cannot be estimated | Estimate from open items and run history | — | — | Not started |
| 29 | Handover: understanding someone else's model | Automatic model summary: zones, systems, plants, what serves what | A reader answers ten structure questions from the summary alone | — | Partly built (0.3: model overview and 3-D view) |
| 30 | No reference for 'correct' | Answers from the standard and physics; fault lab; planned: public benchmark ranges | Never uses an approved model as reference; benchmark warnings on the lab buildings | Fault lab | Partly built (tables compared with the text and an independent source; two blind tests recorded) |
| 31 | Owner and consultant positions differ | Consultant chooses what the owner report shows | — | — | Not started |
| 32 | Company IT blocks installs and websites | Single file, no dependencies, local only; planned: Rhino package, IT review pack | Starts on a locked-down machine with an approved Python; makes no outbound connection | Network test in tests/test_ui.py (binds to 127.0.0.1 only) | Partly built |
| 33 | How large firms acquire tools | Clear copyright, CLA, modular design | — | — | Built (licence and CLA in place) |
| 34 | Some offices use IES VE, not EnergyPlus | Results bridge through IES's Python scripting (read-only) | — | Needs access to IES VE | Not started |
| 35 | EnergyPlus interfaces are hard to search, read and look at | Local graphical interface: life-cycle line, plain language, 3-D view, bilingual, light and dark | First-time junior knows the next step without help; every screen passes screenshot review | Screenshots of every screen; persona walkthroughs | Built in 0.3, not yet independently verified |
