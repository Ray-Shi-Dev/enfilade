# Blind test

3 December 2026, version 0.4.2. One building, one run. Read the numbers with that in mind.

## Why

The fault lab ([FAULTLAB.md](FAULTLAB.md)) plants errors, but the person who wrote the lab also wrote the
rules, so it mostly measures whether the rules do what they were built to do. This test asks a different
question: of the mistakes someone else would plant, how many are caught?

## How

- A separate process was given only five clean model files (a small office in climate zone 5A: the proposed
  model and the baseline at four orientations) and its own knowledge of Appendix G. It could not read this
  repository, its rules or its documents.
- It wrote 24 cases. Each is the five files with one file changed: 20 with one realistic mistake, 4 with a
  change that is allowed and should not be flagged (decoys). It wrote an answer key and confirmed that every
  changed file still runs.
- Each changed file was simulated for a year and the set was checked. A case counts as caught when a finding
  appears, or changes, that points at the planted mistake. Findings that the clean set already had do not
  count.

## Result

| | |
|---|---|
| Mistakes caught | **13 of 20** |
| Decoys wrongly flagged | **0 of 4** |
| Findings on the clean set | 2. Fan power above the formula on one system. And a system-type finding that follows from the project facts given to this test (fossil heating, which requires System 3, while the reference baseline has heat pumps); with electric heating entered, as the reference set intends, it does not appear. |

Caught: timestep differs, window area enlarged, heating design day too mild, lighting schedule differs,
infiltration differs, cooling setpoint differs, plug loads 10% lower in the proposed, run period short,
lighting power 11% high, wall U-factor high, outdoor air differs, orientation not turned, fan power 10% high.

## Missed, and what each needs

| Planted mistake | Why it was missed | State |
|---|---|---|
| Baseline heating sizing factor 1.5 in place of 1.25 | No check of G3.1.2.2 | **Check added in 0.4.3** (BASE-SIZING) |
| Baseline window SHGC 0.45 in place of the table value | Fenestration U-factor and SHGC are not compared with Table 5.5 | Open |
| Baseline roof insulation halved under an attic | Roof check reads the roof surface; the insulation sits on the attic floor | Open |
| Baseline cooling efficiency below the minimum | Equipment efficiency is not compared with Section 6.4 tables | Open |
| Baseline water heater changed to another fuel | Service water heating is not compared between models | **Check added in 0.4.4** (CONS-SWH, Table G3.1 #11) |
| Exterior lighting left out of the proposed | Exterior lighting is not compared between models | **Check added in 0.4.4** (CONS-EXTLIGHT) |
| Supplemental heat switched off in one proposed zone | Proposed unmet hours rose from 69 to 206, still under 300. 90.1-2010 G3.1.2.3 sets only the 300-hour limit for each model (checked in the text: it has no limit on the difference between the two), so no rule was broken on results | **Check added in 0.4.4** (PRE-OFF): a coil or fan that is never available is raised before simulation |

## Limits

- One building type, one climate, one seeding run of 24 cases. The share caught will move with another
  building or another set of mistakes.
- The test building's baseline is not a fully compliant baseline (see the clean-set findings), so a few
  planted mistakes sat on top of existing ones.
- The checks added after this test were written knowing the answers. They are counted only in the second
  round below, on mistakes planted afresh.
