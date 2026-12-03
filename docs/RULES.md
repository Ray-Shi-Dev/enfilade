# Rules catalog

Statuses:
- **FAIL**: a reviewer would reject this as submitted.
- **REVIEW**: likely to draw a comment. Fix it, or document why it is right.
- **PASS**: checked and fine.
- **INFO**: context; no action needed.
- **SKIPPED**: the data needed for the check was not available.

Clause references are paraphrased.

Rules run for the edition named in the project file (`edition = "2010" | "2016" | "2019"`). The numbers
and section labels each rule uses come from that edition's rule pack (`src/enfilade/rulesets/`). The
tables of all three packs have been compared with the text of their edition (see `docs/STANDARDS.md` and
`docs/VERIFICATION-2016-2019.md`), so table-based rules report FAIL in every edition.

Every FAIL and REVIEW also carries "where to change it" pointers for the EnergyPlus IDF, OpenStudio,
DesignBuilder and Honeybee (`guidance.py`).

## Simulation health (`rules/health.py`)

| Rule | Checks | FAIL / REVIEW when |
|---|---|---|
| HEALTH-RUN | The run finished. The completion signal is the `.err` summary line; EnergyPlus 26 leaves the SQL completion flag FALSE. Crashed runs are detected too. | FAIL: fatal error, crash, or no summary line. The explanation comes from the knowledge base. |
| HEALTH-SQL | A completed run has a usable eplusout.sql. Without it nothing beyond the `.err` can be checked. | FAIL: completed, but no SQL output (add Output:SQLite, SimpleAndTabular). |
| HEALTH-YEAR | Weather-file run periods cover 8760/8784 hours | FAIL otherwise (Appendix G requires an annual simulation) |
| HEALTH-SEVERE | Severe errors in a completed run | FAIL. Each group of messages comes with its meaning and a fix. |
| HEALTH-WARN | Warnings the knowledge base marks as able to change results (warm-up, psychrometrics, coil freezing, missing setpoints, plant temperature limits, location mismatch) | REVIEW |
| HEALTH-INFO | All other warnings, grouped and explained; unused schedules and constructions | INFO |

Models that did not complete are only checked for health; the other rules skip them, so one broken run
does not set off a cascade of findings.

## Unmet load hours (`rules/unmet.py`)

| Rule | Checks | FAIL / REVIEW when |
|---|---|---|
| UMLH-300 | G3.1.2.3: time with any zone unmet while occupied (facility timestep output, time-weighted as EnergyPlus counts), for the proposed and each baseline run | FAIL > 300. REVIEW when the any-zone figure is ≤ 300 but EnergyPlus's heating + cooling total (the LEED table figure) is > 300. Without timestep output: FAIL when heating or cooling alone is > 300, REVIEW when only their sum is. Evidence also shows the whole-clock-hour count. |
| UMLH-DIFF | Proposed minus baseline average | INFO only: 90.1-2010/2016 set no limit (the 50-hour rule was 90.1-2007). A gap over 50 h gets a note for the narrative. |
| SIZE-DD | Sizing design days against the weather file's own 0.4% / 99% hourly dry-bulb (the 99.6% heating and 1% cooling conditions); baseline design-day names that state another percentile | FAIL when a design day is more than 6 K from the weather file's condition (another climate); REVIEW for a stated 99% heating or 0.4%/2% cooling baseline design day; name-only REVIEW when no hourly outdoor temperature is available |
| UMLH-TOL | `OutputControl:ReportingTolerances` is the same in every model | FAIL when models differ; REVIEW above 1.11 K (2 °F) |

The diagnosis (top 6 zone/mode pairs) is attached to UMLH-300 and shown in the report. The cause categories
are listed in the README.

## Baseline vs proposed (`rules/consistency.py`)

Zones are matched by name, then by floor area. Values come from hourly EnergyPlus output.

| Rule | Compares | Status on difference |
|---|---|---|
| CONS-SITE | Weather file, EnergyPlus version, hours simulated (FAIL); timesteps per hour (REVIEW) | FAIL / REVIEW |
| CONS-ZONES | Zone set, net conditioned and total floor area | FAIL |
| CONS-PEOPLE | `Zone People Occupant Count`, hour by hour | FAIL |
| CONS-PLUG / CONS-GAS-EQUIP / CONS-OTHER-EQUIP | Zone electric / gas / other equipment, hour by hour | FAIL |
| CONS-EQUIP-TOTAL | Annual interior equipment energy (ABUPS) | FAIL |
| CONS-TSTAT-HTG / CONS-TSTAT-CLG | Thermostat setpoints, hour by hour (0.05 K tolerance) | FAIL |
| CONS-HVAC-SCHED | On/off hours of the availability schedule of the HVAC serving each zone | FAIL |
| CONS-INFIL | Infiltration design flow and schedule per zone | REVIEW (a lower proposed rate is allowed with testing or justification) |
| CONS-LSCHED | Lighting schedule values per zone | REVIEW; the message follows the edition (2010: credits via Table G3.2 power adjustments; 2016: proposed schedules may be reduced per Table G3.7). SKIPPED when no schedule values were reported |
| CONS-OA | Zone design outdoor air (sizing results) and the air systems' minimum outdoor-air intake (Controller:OutdoorAir) | REVIEW (DCV and other exceptions exist) |

When the runs have different lengths, the hour-by-hour comparisons are SKIPPED and CONS-SITE reports the
difference.

## Baseline rules (`rules/baseline.py`)

| Rule | Checks | Status |
|---|---|---|
| BASE-ROTATION | Baseline runs at +0/90/180/270° relative to the proposed (North Axis + Appendix G rotation, or window areas by orientation when the geometry itself was rotated) | FAIL if an orientation is missing; REVIEW if one is duplicated. INFO with a declared exception, or (2016) when fenestration varies < 5% between orientations. |
| BASE-WWR | 2010: baseline above-grade WWR (conditioned walls) = min(proposed, 40%) ± 0.5 points. Both editions: window share by orientation matches the proposed after rotation (± 3%) | FAIL |
| BASE-WWR-2016 | 2016: the total WWR may come from Table G3.1.1-1 by building type | REVIEW with both targets |
| BASE-SKYLIGHT | Skylight-to-roof ratio = min(proposed, 5% [2010] / 3% [2016]) | FAIL |
| BASE-SIZING | Baseline sizing factors 1.25 heating and 1.15 cooling (G3.1.2.2), read from Sizing:Parameters and zone overrides | REVIEW |
| BASE-ECON | Baseline economizer by climate zone: none in 1A, 1B, 2A, 3A, 4A (FAIL when present), one elsewhere (REVIEW when missing, because G3.1.2.6 has exceptions) | FAIL / REVIEW |
| BASE-SAME | The four baseline models identical apart from orientation and the fan pressure that follows sizing; every other difference is listed | REVIEW |
| CONS-SWH | 2010: service water heating uses the same energy source in the baseline as in the proposed (Table G3.1 #11), read from the water heater inputs | FAIL |
| CONS-EXTLIGHT | An exterior lighting load present in one model and missing or zero in the other (Table G3.1 #1). A lower proposed power is not raised | REVIEW |
| PRE-OFF | Before simulation: a coil or fan whose availability schedule is zero all year | REVIEW |
| BASE-SYSTEM | Modeled baseline system (Systems 1–10, from the HVAC topology and the IDF's reheat and heating coil types) against Table G3.1.1A/B (2010, by heating source; hybrids count as fossil) or Table G3.1.1-3 (2016, by climate zone) | FAIL when wrong and the inputs are firm (project.toml); REVIEW when the heating source or climate zone was inferred, when several types are mixed (G3.1.1 exceptions), or when coil types could not be verified |
| LEED-PROCESS | Process share of baseline energy (site energy as a proxy for cost) | REVIEW < 25% |

## Baseline system power (`rules/systems.py`)

| Rule | Checks | Status |
|---|---|---|
| BASE-FAN | Fan power of each baseline air system against the Appendix G formula at the design supply airflow: 0.3 W/cfm for Systems 1–2; for Systems 3–8, brake horsepower from the airflow, divided by the baseline motor efficiency of the next motor size up. Reads fan power and airflow from the Equipment Summary. | FAIL below 95% of the formula (the formula is a required value, and adjustments only add). REVIEW above 105%: correct only with a documented pressure-drop adjustment; the evidence shows the adjustment each system implies. Fixable. |
| BASE-PUMP | Total pump power on each chilled-water, condenser-water and hot-water loop per unit of loop design flow, against 22, 19 and 19 W/gpm | FAIL outside ±10% when the loop design flow is reported; REVIEW when the flow had to be taken from the largest pump |

## Baseline envelope (`rules/envelope.py`)

| Rule | Checks | Status |
|---|---|---|
| BASE-ENVELOPE | U-factor with films of every exterior roof and above-grade wall construction of conditioned zones in the baseline, against the climate zone's baseline value (nonresidential) | FAIL outside ±5%. SKIPPED without a climate zone in the project file, and for residential or heated-only buildings. Fenestration is not checked yet. Fixable. |

## Baseline lighting (`rules/lighting.py`)

| Rule | Checks | Status |
|---|---|---|
| BASE-LPD | Whole-building interior lighting power density of the baseline (zone multipliers applied) against the Building Area Method value, when `lighting_building_type` is in the project file | FAIL outside ±2%. Without the type: INFO with both models' values, or REVIEW when baseline and proposed are identical. Fixable. |

## Before simulating (`precheck.py`, command `enfilade precheck`)

| Rule | Checks on the input files | Status |
|---|---|---|
| PRE-YEAR | One RunPeriod from 1 January to 31 December, and weather-file run periods switched on | FAIL |
| PRE-DESIGNDAYS | Heating and cooling design days present when anything is autosized | FAIL |
| PRE-SQL, PRE-REPORTS | Output:SQLite (SimpleAndTabular) and AllSummary reports requested | REVIEW |
| PRE-TIMESTEP | At least 4 timesteps per hour | REVIEW |
| PRE-TOL | Unmet-hours reporting tolerance no wider than 1.11 K | REVIEW |
| PRE-SET | With multiple IDFs, compare timestep, run periods, reporting tolerances, site coordinates and zone names with the first model | REVIEW |

## Corrected baseline IDFs (`fix.py`, option `--fix DIR`)

Written only for findings with exactly one right answer, only for baseline models, always as new files
with a list of every change (`changes.json`): fan pressure rise (BASE-FAN), one baseline roof and one
baseline wall construction (BASE-ENVELOPE), lighting level (BASE-LPD). Re-run the corrected models.

## Error knowledge base (`kb.py`)

40 generic entries, matched by regular expression against the message and its continuation lines. A warning
not in the knowledge base that occurs 100 times or more is reported as REVIEW, never as harmless. They cover:

- **Input processing:** invalid keywords, too many fields, missing references, branches and nodes,
  sub-surface area, degenerate geometry, upside-down surfaces, interzone mismatches, default ground
  temperatures, zones with no floor, non-convex surfaces, schedule limits, unused objects.
- **Sizing:** zero design loads, DX airflow per capacity, AHRI ratings, curve normalisation, plant sizing,
  location mismatch.
- **Simulation:** surface temperatures out of bounds, psychrometrics, warm-up, HVAC iterations, coil
  control, water-coil controllers, coil freezing, missing setpoints, plant loop temperature limits, chiller and
  cooling-tower curves outside their range.
- **Output requests.**

Messages caused by enfilade's own output requests are ignored.
