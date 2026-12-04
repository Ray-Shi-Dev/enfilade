<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/svg/enfilade-lockup-by-ray-shi-on-dark.svg">
    <img src="brand/svg/enfilade-lockup-by-ray-shi-on-light.svg" alt="enfilade, by Ray Shi" height="84">
  </picture>
</p>

# enfilade

**The program drafts, you approve.** enfilade is a tool for LEED / ASHRAE 90.1 Appendix G energy models.
Today it drafts three things from finished EnergyPlus runs: the findings a reviewer would raise, a
corrected baseline file where the standard leaves one answer, and the figures to submit, each with its
source. You confirm the project values and sign off. Nothing enters a document without a source.

The aim is the same way of working for the whole life of a model, from the first drawing to the reply to
the last review comment. That part is planned, and everything planned is marked as planned.

The name is an architect's word. An enfilade is a row of rooms whose doors line up, so that from the
first room you can see through to the last. Here the rooms are the nine stations of a model's life.

It is built in the open, one station at a time. Nine stations make the path: drawings, project facts,
model, baseline, results, diagnosis, options, submittal, comments. **Six of them have working parts
today** (project facts, model, baseline, results, diagnosis, submittal): of the 43 things the path
guards against, 19 work today and 1 works in part. Drawings, options and comments are planned ([docs/PLAN.md](docs/PLAN.md)).

What it does today, starting from finished EnergyPlus runs (the proposed run and the baseline runs):

- **checks** the models the way a reviewer does, and shows the numbers, the objects and the section
  behind every finding;
- **explains causes**: why the hours are unmet, which of 40 kinds of error-file messages matter;
- **points to the fix** in the EnergyPlus IDF, OpenStudio, DesignBuilder or Honeybee, and writes a
  corrected baseline file for mistakes that have one right answer;
- **produces the submittal figures** as an Excel workbook and an HTML page, each figure with its
  EnergyPlus source, with a sign-off list for the person responsible.

**[Try the interface in your browser](https://ray-shi-dev.github.io/enfilade/)** on a sample building, then download it.

It runs on your computer and **nothing is uploaded**. It is one file with no dependencies. It needs
Python 3.9 or later, which it does not install for you (see "What you need" below).

![Diagnosis screen: unmet hours by zone on the building, with what happened, why it matters and where to change it](docs/img/diagnosis-dark.png)

Works with models from EnergyPlus, OpenStudio, DesignBuilder and Honeybee (anything that leaves an
`eplusout.sql`). Editions: 90.1-2010 (LEED v4), 2016 (LEED v4.1), 2019 (LEED v5); see
[docs/STANDARDS.md](docs/STANDARDS.md) for what is verified.

## Start

1. Download `enfilade.zip` from the [latest release](https://github.com/Ray-Shi-Dev/enfilade/releases/latest) and unzip it anywhere. No administrator rights are needed.
2. Double-click **Start enfilade (Windows).bat** (or `start-enfilade.command` on macOS and Linux). The
   interface opens in your browser. It is served from your own computer to your own computer only.
3. Choose the folders of your finished runs (proposed and baselines), confirm the project facts, and
   read the diagnosis. Each run folder holds `eplusout.sql` and `eplusout.err`, and `in.idf` for the
   checks that read inputs and for the 3-D view.

The building is the interface: rooms are coloured by how many hours they spend outside their setpoint,
and choosing a room shows what is wrong with it, why it matters and where to change it. The whole path
from drawings to review comments is the line across the top; steps that are not built yet are marked as
planned ([docs/PLAN.md](docs/PLAN.md), [docs/PAINPOINTS.md](docs/PAINPOINTS.md)).

![Whole path: what each of the nine stations does today and what is planned](docs/img/whole-path.png)

![The same screen in the light theme](docs/img/diagnosis.png)

![Submittal figures with their sources, and sign-off](docs/img/submittal.png)

### What you need

Python 3.9 or later, already on the computer. The launcher looks for it in this order:

- a regular Python (`py` or `python` on the PATH);
- the one installed with Ladybug Tools, typically `C:\Users\<you>\ladybug_tools\python\python.exe`;
- the one Rhino 8 sets up for its script editor, typically `C:\Users\<you>\.rhinocode\py39-rh8\python.exe`.

These locations are the usual ones and can differ on your machine. If none exists, Python has to be
installed first; on a managed company computer that is a request to IT. A build that needs no Python
is planned and depends on a decision about code signing.

Prefer the command line? `python enfilade.pyz check --proposed … --baseline … --html review.html --package package/`.
Or try the checker alone in the browser, where the files also stay on your machine:
<https://ray-shi-dev.github.io/tools/enfilade/> ([sample report](https://ray-shi-dev.github.io/tools/enfilade/sample-report.html)).

```
FAIL   UMLH-300      Unmet load hours ≤ 300 [Proposed]: 1,192.8 unmet load hours. Main contributor:
                     PERIMETER_ZN_1 (cooling, 1186 h) — a component serving the zone is hard-sized below its
                     design size. Coil:Cooling:DX:SingleSpeed “PSZ-AC:2 … COOLING COIL” Gross Rated Total
                     Cooling Capacity is 3,432 W, 50% of its design size (6,864).
FAIL   BASE-FAN      Baseline fan power is below the Appendix G formula on 5 of 5 air systems checked.
                     Lowest: PSZ-AC:2 at 331 W against 521 W (63%).
FAIL   CONS-PLUG     Electric equipment power (level × schedule) differs between proposed and baseline in 5 zones.
```

## Commands

| Command | Does |
|---|---|
| `enfilade ui` (or no arguments) | Opens the graphical interface |
| `enfilade precheck model.idf …` | Checks IDF files **before** you spend simulation time: full-year run period, design days, outputs the review needs |
| `enfilade run --proposed p.idf --baseline b0.idf … --weather site.epw` | Simulates the set (adds the output requests the diagnosis needs; never edits the building), then reviews it |
| `enfilade check --proposed DIR --baseline DIR …` | Reviews runs you already have |
| `… --package DIR` | Also writes the submittal package: `submittal.xlsx`, `submittal.html`, `signoff-template.json` |
| `… --fix DIR` | Also writes corrected copies of the baseline IDFs, with `changes.json` listing every change |

Installed with pip (`pip install -e .`), the command is `enfilade`; with the single file it is
`python enfilade.pyz`.

`project.toml` holds what the models cannot say:

```toml
name = "Office tower"
edition = "2010"                  # 2010 (LEED v4) | 2016 (LEED v4.1) | 2019 (LEED v5)
building_type = "nonresidential"  # nonresidential | residential | retail | heated_only_storage | public_assembly | hospital
floors_above_grade = 12
heating_source = "fossil"         # 2010 baseline system: fossil (incl. hybrid, purchased heat) | electric
climate_zone = "2A"               # baseline envelope; 2016+ baseline system
lighting_building_type = "office" # Building Area Method type, to check the baseline lighting power
bpf = 0.58                        # 2016+: building performance factor for the PCI target
currency = "USD"
[rates]                           # per kWh; or model UtilityCost:Tariff in EnergyPlus instead
electricity = 0.12
"natural gas" = 0.04
```

A fact that is missing is never guessed into a FAIL: the check is skipped, or the inferred value is
stated and the finding is REVIEW.

## What it checks

1. **Simulation health.** Completed, full year, severe errors and warnings grouped and explained.
2. **Unmet load hours**, counted as the standard defines them (any zone, at the timestep), with the
   cause per zone: coil or plant that cannot hold its setpoint, terminal at maximum airflow, system off
   while occupied, morning recovery, equipment hard-sized below design, design days that do not match
   the climate.
3. **Baseline against proposed**: occupancy, receptacle loads, thermostats, HVAC hours, infiltration,
   lighting schedules, outdoor air, weather, compared hour by hour from what EnergyPlus simulated.
4. **Baseline rules**: four orientations, window-to-wall ratio, skylights, HVAC system type, fan
   power, pump power, roof and wall U-factors, lighting power density.

The full list with thresholds is in [docs/RULES.md](docs/RULES.md). How each requirement maps to an
EnergyPlus input, an output and a submittal figure is in [docs/TRACE.md](docs/TRACE.md).

## Inside the tools you already use

- **OpenStudio**: a reporting measure (`enfilade_report.zip` in the release) reviews the run when the
  simulation finishes. See [integrations/openstudio](integrations/openstudio).
- **Honeybee / Grasshopper**: [integrations/honeybee/enfilade_after_honeybee.py](integrations/honeybee/enfilade_after_honeybee.py)
  runs from a terminal or as a Rhino 8 Python component.
- **Scripts and CI**: the exit code is 1 when any finding is FAIL; `--json` gives the findings as data.

## How it is tested

A checker you cannot measure cannot be trusted. The seeded-fault lab builds proposed and baseline sets
from the DOE prototype buildings, plants one known error at a time, simulates, and checks that enfilade
reports that error under the right rule (and, for unmet hours, the right zone and cause). Clean sets
must produce no FAIL.

- Reference runs of the 0.1 rules (Taipei, hot-humid, and Chicago, cold; EnergyPlus 26.2): **35 of 35** and
  **5 of 5** seeded errors detected, **0** false FAIL on clean sets.
- Rules added in 0.2 (fan power, envelope, lighting): **6 of 6** seeded errors detected and **0** FAIL on
  clean sets. These were run in a substitute climate; the scorecard says what that changes
  ([docs/scorecard-v0.2-substitute-climate.md](docs/scorecard-v0.2-substitute-climate.md)).
- 64 unit tests, with hand-calculated expected values for every formula, and screenshot checks of every
  screen of the interface in both languages and both themes.

A model that passed review is not used as a reference: expected answers come from the standard and
from EnergyPlus's documented behaviour. See [docs/FAULTLAB.md](docs/FAULTLAB.md).

## Limits (read before relying on a result)

- A pre-submission aid, not a certification. Sections are paraphrased; your rating authority's
  interpretation decides. If you read a section differently, please open a "rule reading" issue.
- The lab proves the code does what a rule says, not that the rule reads the standard correctly.
- 2016 and 2019: the tables are compared with the text of those editions
  ([docs/VERIFICATION-2016-2019.md](docs/VERIFICATION-2016-2019.md)). Some rows are not encoded and stay a
  hand check: public assembly and hospital systems, fan power of Systems 9 to 13, semiheated envelope.
- Not checked yet: fenestration U-factor and SHGC, equipment efficiencies, economizers, energy
  recovery, service water heating, boiler and chiller counts, exceptional calculations.
- The envelope check covers nonresidential conditioned spaces; the lighting check covers the Building
  Area Method only.
- Energy cost uses flat rates from the project file or EnergyPlus's tariff results. For the Performance
  Cost Index, unregulated energy is taken as the equipment end uses and flagged for you to confirm.
- The package gives values to enter in the rating system's calculator; it does not reproduce the
  calculator, and cell positions are not given because they change between calculator versions.
- The fix pointers for OpenStudio, DesignBuilder and Honeybee name the screen or component, not every
  click; corrections for your version are welcome.

## Contributing

Try it on a model you have already finished and tell us what was wrong or missing: that is the most
useful contribution. Reviewer comments, anonymised, decide which checks come next. See
[CONTRIBUTING.md](CONTRIBUTING.md): no project files, no text from standards, and if you work for a
consulting firm, read the section about employers before sending code.

## Licence

[AGPL-3.0-or-later](LICENSE), © Ray Shi. Using the tool, including inside a company, places no
obligation on your models or reports. To include it in a closed-source product or service, a commercial
licence is available: contact the maintainer through <https://github.com/Ray-Shi-Dev>.

**The name and the logo are not part of that licence.** "enfilade" and its logo are trademarks of Ray Shi;
the files in [brand/](brand/) are all rights reserved. You can say "based on enfilade", but a modified
version has to be distributed under another name and without the logo. See [TRADEMARKS.md](TRADEMARKS.md)
and [docs/BRAND.md](docs/BRAND.md).
