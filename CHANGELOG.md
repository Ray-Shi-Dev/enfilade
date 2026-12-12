# Changelog

## 0.5.2

- **A new logo.** A solid disc and a solid arch, the e and the n that begin the name, with one thin slit through both at the same height: the line of sight through a row of aligned doors that the name means. A second slit splits the arch's legs. The slits are holes, so the mark works on any ground. It replaces the gold-square e of 0.5.0 and 0.5.1 everywhere: the program (browser tab, top of the window, the screen shown while it starts, the Windows shortcut icon), the submittal workbook, both HTML reports, and the website. How it is drawn and how it was chosen: [docs/BRAND.md](docs/BRAND.md).
- The licence split is unchanged: the code is AGPL; the name and logo are not ([TRADEMARKS.md](TRADEMARKS.md)).

## 0.5.1

- **A new logo.** A lowercase e whose crossbar passes out through the opening and ends in a gold square: the line of sight the name means, arriving at one point. It replaces the door frames of 0.5.0 everywhere: the program (browser tab, top of the window, the screen shown while it starts, the Windows shortcut icon), the submittal workbook, both HTML reports, and the website. Icons at 16, 24 and 32 pixels are drawn separately for those sizes. How it is drawn, how to use it, and the blind comparisons that settled the drawing: [docs/BRAND.md](docs/BRAND.md).
- The licence split is unchanged: the code is AGPL; the name and logo are not ([TRADEMARKS.md](TRADEMARKS.md)).

## 0.5.0

- **enfilade has a logo.** Three door frames on one floor line, seen from the first room, and a small gold square at the far end: the row of aligned doors the name means. It is in the program (browser tab, top of the window, the screen shown while it starts), at the top of the submittal workbook and of both HTML reports, and on the website. What it means, how to use it and how it was chosen: [docs/BRAND.md](docs/BRAND.md).
- **A desktop shortcut on Windows.** The download now has `Add a desktop shortcut (Windows).bat` and `enfilade.ico`; double-clicking the first puts a shortcut with the enfilade icon on the desktop. Nothing is installed.
- **The name and the logo are not part of the open-source licence.** The code stays under the AGPL. "enfilade" and the logo are trademarks of Ray Shi; the files in `brand/` are all rights reserved. You can say "based on enfilade"; a modified version must be distributed under another name and without the logo. See [TRADEMARKS.md](TRADEMARKS.md).
- The workbook writer can place a picture on a sheet.

## 0.4.6

- **Project facts opens with what each value decides.** Three groups (the baseline HVAC system; baseline envelope, windows and lighting; energy cost and the target) list their values with their state, and say whether the group rests on anything not yet confirmed. Clicking a value goes to it. Below, the values are grouped by state: those that need you first, then not given, then confirmed.
- **Outside reading on findings.** An opened finding ends with up to three small links to where practitioners discuss the same problem (Unmet Hours, LEEDuser). The Comments page has the same. They open in your browser only when clicked; the program itself still makes no outbound connection, and nothing about a model is sent.
- The repository is now github.com/Ray-Shi-Dev/enfilade; links in the documents, the package and the contributor-agreement check follow it. The old address redirects.

## 0.4.5

- **Second blind test** ([docs/BLIND-TEST.md](docs/BLIND-TEST.md)): four more sets seeded by separate processes that could not see the checker (medium office, small office and retail in climate zone 1A, retail in 5A). With the checker frozen at 0.4.4: 29 of 40 mistakes caught, none of 8 allowed changes flagged. The eleven misses are listed by kind.
- **Two checks from those misses.** BASE-ECON: baseline economizer by climate zone (G3.1.2.6). BASE-SAME: the four baseline models must be identical apart from orientation; every other difference is listed. Scored again on the same cases these give 38 of 40, which is not a blind result and is explained as such.
- **Fault lab scored again** with all checks added since 0.4.2 ([docs/scorecard-0.4.5-substitute-climate.md](docs/scorecard-0.4.5-substitute-climate.md)). Detection is unchanged. The economizer check fails two of the lab's own reference sets, correctly: their baselines kept an economizer in climate zone 1A.

## 0.4.4

- **The rule tables were compared with independent sources** ([docs/CROSSCHECK.md](docs/CROSSCHECK.md)): the data files and code of openstudio-standards, and the motor table of PNNL's Ruleset Checking Tool. 206 rows compared; no row where either side is wrong. The only numerical difference is rounding between the SI and I-P editions of the 2010 envelope tables, under 0.6%.
- **Public assembly and hospital buildings get an expected baseline system** under 2016 and 2019 (Table G3.1.1-3). Hospital mismatches are REVIEW, because the standard does not say where the line between System 5 and System 7 falls.
- **Fan power formula covers Systems 9 to 13** (0.3 W/cfm for 9 and 10; 0.00094 × cfm for 12 and 13; 0.00062 × cfm for 11).
- **Three checks from the first blind test's misses:** service water heating energy source the same in both models under 2010 (CONS-SWH, Table G3.1 #11); an exterior lighting load present in one model and gone from the other (CONS-EXTLIGHT); a coil or fan that is never available (PRE-OFF, before simulation).
- The 2010 text was checked for a limit on how far the proposed unmet hours may exceed the baseline's: G3.1.2.3 has none, only 300 hours for each model. No such rule is applied.

## 0.4.3

- **First blind test** ([docs/BLIND-TEST.md](docs/BLIND-TEST.md)): a separate process that could not see this repository planted 20 mistakes and 4 allowed changes in a set of clean models. 13 of 20 mistakes were caught and none of the 4 allowed changes was flagged. The seven misses are listed with what each needs.
- **New check from the first miss: baseline sizing factors** (BASE-SIZING, G3.1.2.2). Each baseline model is read for 1.25 heating and 1.15 cooling, including zones that carry their own factor. Reported as REVIEW, because capacities entered by hand do not show in these factors.
- The fault lab's reference baselines were built with other sizing factors, so they now show this finding until they are rebuilt; the lab scorecards in this folder predate the check.

## 0.4.2

- **The 2016 and 2019 rule packs are compared with their text**, table by table ([docs/VERIFICATION-2016-2019.md](docs/VERIFICATION-2016-2019.md)). Findings that rest on those tables can now be reported as FAIL; before they stopped at REVIEW.
- **Two baseline lighting values were wrong under 2016 and 2019 and are corrected** (Table G3.8): hotel/motel 1.09 W/ft², manufacturing facility 1.17 W/ft².
- **Purchased energy, all editions:** a loop fed by purchased heat is held to 14 W/gpm and one fed by purchased chilled water to 16 W/gpm (the exceptions to G3.1.3.5 and G3.1.3.10). Before, both were compared with the 19 and 22 W/gpm of loops with their own plant.
- **Baseline window percentage from the building-type table** (2016 and later, Table G3.1.1-1): name the building type as a project fact and the baseline percentage is checked against the table.
- **Residential envelope column** checked under 2016 and 2019 (Tables G3.4-1 to G3.4-8).

## 0.4.1

- **Export no longer fails at random.** The interface answers each request on a new thread, and results opened by one request are read by the next. Access is serialised by the session lock and the read-only connection may be used from any thread. A test runs review, payload, export and download on separate threads 100 times, four rounds at a time, and fails without the fix.
- **An unforeseen error no longer drops the connection.** The interface gets a plain message naming what went wrong, and the full details are appended to `enfilade.log` in `.enfilade` in your home folder (the temporary folder if that cannot be written). Nothing is sent anywhere.
- **Windows launcher.** Every Python it finds is asked for its version before it is used, so the placeholder that only opens the Microsoft Store is passed over and a Python older than 3.9 is refused. It then looks in the Ladybug Tools and Rhino 8 folders and the usual install folders, and explains in English and Chinese what to do when none is found. The macOS/Linux launcher checks the version the same way. Not yet tried on a Windows machine.
- **Climate zones follow the edition.** 90.1-2010 offers zones 1 to 8 (Tables 5.5-1 to 5.5-8); zone 0 appears from the 2016 edition (Table 5.5-0). Zones 7 and 8 have no letter; "7A" in an older project file is read as 7.
- **Claims match what is built.** The whole-path page marks "systems not selected yet" as working in part (project-wide values only), says the one-project-file idea is partly built, and says the program needs Python 3.9 or later. Titles read "the program drafts, you approve" and describe only what works today.

## 0.4.0

- **The project is now named enfilade** (it was eplus-prereview). An enfilade is a row of rooms whose doors line up, so that from the first you can see through to the last: the nine stations of a model's life. The old name described one step, checking before review; the project covers the whole path.
- What changes for you: the package and command are `enfilade`, the download is `enfilade.zip`, the launchers are "Start enfilade", the environment variables start with `ENFILADE_`, and output files are named `enfilade.*`. Files written by earlier versions keep their old names and are not touched.
- The contributor agreements name the project by both names. Nothing else in them changed.

## 0.3.21

- The project describes itself by its aim: the whole life of a LEED / Appendix G energy model in one tool, with what works today stated next to it. README, package description and the interface's whole-path page say the same thing.

## 0.3.20

- Submittal opens with one answer and one picture: the saving as a large figure beside the baseline and proposed costs as two bars, then what still stands before the export (to fix, to confirm, to sign off) as a row that leads to the package. Each one opens the place where it is settled.

## 0.3.19

- The station bar is one strip of nine steps. Each step says its own state in words under its name (4 to confirm, 1 to fix, loaded, planned), so no dot, colour or small number has to be decoded.
- The try-it bar drops its numbering and counter; the next thing to try is outlined.

## 0.3.18

- New check before simulation (PRE-SET, contributed by Mayank Rajput): when several model files are given, the timestep, run period, reporting tolerances, site and zone names are compared with the first file, and each difference is raised for review.
- Its evidence lists, per file, what that file has and the other lacks.
- Contributor agreement check: a signing comment with blank lines around it is now recognised.

## 0.3.17

- The station rail is a row of buttons, with the current one filled, so it is plain that each can be opened.
- Project facts opens with how many values still need a person, a bar of the three states, and a filter for the open ones; each row carries its state as a colour.

## 0.3.16

- More scenes drawn as interfaces: a PDF being read, the facts form, the project table writing the model file, and the diagnosis window itself.

## 0.3.15

- Fixed: exporting the package from the interface could fail with no message, because results opened while reviewing were read again from another thread. This was the cause of the intermittent test failure.

## 0.3.14

- Local server: a refused request is now answered properly. It used to reply before reading the request, which could reset the connection so the caller never saw the answer.

## 0.3.13

- Scenes drawn as the interfaces people know: a file manager for the runs, the exported workbook filling the calculator's fields, sliders driving a scorecard.
- Submittal shows the workbook as it will open; pick a sheet to see which calculator tabs it fills.

## 0.3.12

- Results opens with the runs drawn: the proposed design and each baseline turned to its orientation, with its unmet hours.
- Submittal shows which sheet of the exported workbook goes into which tab of the LEED calculator.
- The Options scene is a concrete case: where the project stands on the points scale and the route to the next point.
- Whole path gains the planned estimate of hours left.

## 0.3.11

- Results: each run shows its orientation and what was read from it.
- Submittal: three steps at the top, each figure with how it was obtained, open values as chips, and an action bar that no longer covers the page.

## 0.3.10

- Station figures play as short scenes: a file dropped in, values read out, a room clicked and its cause traced; file formats and modelling tools are named on each.

## 0.3.9

- One small figure per station shows what goes in, what happens and what comes out; on planned pages and in Whole path.
- Rail connectors sit on one line.
- The maker's name replaces the cube mark.

## 0.3.8

- The life-cycle rail is drawn as a pipeline: order and direction, planned links dotted, links with data through them lit.
- The model switch shows one proposed design against four turned baselines, each with a dial for its orientation and its own unmet-hours verdict.
- Room list with bars on one scale, a marker on the colour scale, and the tally as one bar.

## 0.3.7

- Diagnosis reads at a glance: headline, a picture of the cause, and one tab of detail at a time.
- The model turns slowly until it is touched, with a hint that it can be dragged and clicked.
- Planned stations show how they will work: the program drafts, shows what it did, and the person approves or declines.

## 0.3.6

- Whole path: each line now names what goes wrong and what the program does about it; 42 lines, 20 working.

## 0.3.5

- Tablets and narrow windows: the life-cycle rail keeps its names on a row of its own, the building is sized to the space the overlays leave, and portrait screens get a stacked layout.

## 0.3.4

- "Whole path" view: the nine stations with, line by line, what each one does today and what is planned.

## 0.3.3

- Choosing a baseline turns the building by its north axis against a fixed compass, with the angle marked.
- Dark theme by default, in the same visual language as the project site.

## 0.3.2

- The interface can run as a static preview on sample data (`tools/build_demo.py`), used on the project page.
- The life-cycle line no longer overlaps its neighbours in narrow windows.

## 0.3.1

- Interface redesigned around the building model: an open-top model on a drafting table, floors
  coloured by hours outside setpoint, call-outs on the zones over the limit, an inspector beside it,
  and the life cycle as one line across the top.
- English only for now. The typeface (Instrument Sans, SIL Open Font License) ships with the program.

## 0.3.0

The graphical interface, and the project file behind it.

- `prereview ui`, or a double-click on the launcher: a local interface in English and Traditional
  Chinese, light and dark, with the whole life cycle as a progress line.
- Project facts carry a source and a state (confirmed, assumed, to confirm); a value cannot be
  confirmed without a source, defaults are shown as open, and results list the open values they rest on.
- Diagnosis screen: what happened, why it matters, what to do, where to change it per modeling tool;
  3-D view of the building coloured by unmet hours per zone; filter by zone.
- Submittal screen: headline figures, energy by end use, sign-off with reasons, export.
- `prereview.zip` download with launchers for Windows, macOS and Linux.
- The server listens on 127.0.0.1 only, requires a per-session key, and loads nothing from the network.

## 0.2.0

From finished EnergyPlus runs to a reviewable submittal.

- Rule packs for 90.1-2010, 2016 and 2019; the 2016 and 2019 packs report REVIEW instead of FAIL for
  table-based rules until their tables are checked against the text.
- New checks: baseline fan power, pump power, roof and wall U-factors, lighting power density.
- `prereview precheck`: input-only checks before simulating.
- `--package`: submittal workbook (Excel), HTML page and sign-off list, each figure with its source.
- `--fix`: corrected copies of baseline IDFs for findings with one right answer.
- Fix pointers for the IDF, OpenStudio, DesignBuilder and Honeybee on every FAIL and REVIEW.
- Single-file build (`prereview.pyz`), OpenStudio reporting measure, Honeybee script.
- Licence: AGPL-3.0-or-later; contributor licence agreement on pull requests.

## 0.1.0

Pre-submission checker: simulation health, unmet load hours with causes, baseline against proposed,
baseline orientation, window and skylight ratios, HVAC system type. Browser version.
