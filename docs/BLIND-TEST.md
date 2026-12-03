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


# Second round: five sets, three building types, two climates

4 December 2026. The checker was frozen at 0.4.4 before any mistake was planted.

## How it differed from the first round

- Four more sets, each seeded by its own separate process that could read only its own folder: medium
  office, small office and stand-alone retail in climate zone 1A, and stand-alone retail in 5A. With the
  first round's small office in 5A that makes three building types in two climates. School and hotel are
  not included: the lab has no clean reference set for them yet.
- 12 cases per set: 10 mistakes and 2 allowed changes. Every changed file was confirmed to run.
- One seeding process reported that the clean baseline files carry a block of output requests and a wall
  construction added by the checker, so it could see which outputs the checker asks for. It saw no rules.

## Result with the checker as it was (0.4.4), which is the blind result

| Set | Mistakes caught | Allowed changes wrongly flagged |
|---|---|---|
| Small office, 5A (first round, 0.4.2) | 13 of 20 | 0 of 4 |
| Small office, 1A | 7 of 10 | 0 of 2 |
| Stand-alone retail, 1A | 8 of 10 | 0 of 2 |
| Stand-alone retail, 5A | 6 of 10 | 0 of 2 |
| Medium office, 1A | 8 of 10 | 0 of 2 |
| **Second round** | **29 of 40 (73%)** | **0 of 8** |

The sizing-factor check added after the first round caught the one sizing mistake planted in a baseline in
this round. The other two checks added then (water heating fuel, exterior lighting) met no case of their
kind.

## The eleven misses

| Kind of mistake | Times | Why |
|---|---|---|
| Baseline cooling or heating efficiency lowered | 4 | Equipment efficiency is not compared with the Section 6.4 tables |
| Baseline economizer added where none belongs, or removed where one belongs | 2 | No economizer check |
| Baseline changed in one orientation only, by about 10% (roof insulation, one zone's lighting) | 2 | Envelope and lighting were judged on the building as a whole or on the first baseline, so a small change in one of four went under the tolerance |
| Baseline glazing SHGC raised | 1 | Fenestration properties are not compared with the tables |
| Baseline fan pressure raised 41% on a VAV system | 1 | The fan check did not raise it; to be looked into |
| Proposed furnace entered at 37% of its sized capacity | 1 | Unmet hours stayed under 300 |

## What was added, and the same sets scored again (no longer blind)

- **BASE-ECON**: no economizer in climate zones 1A, 1B, 2A, 3A, 4A, one elsewhere (G3.1.2.6 and its table).
- **BASE-SAME**: the four baseline models are identical apart from orientation and the fan pressure that
  follows each orientation's sizing. Anything else that differs is listed.

With these, the same 40 cases give **38 of 40** and still **0 of 8** allowed changes flagged. This number
is not a blind result and it flatters the checker: every seeded baseline mistake was put into one file of
the four, which is exactly what BASE-SAME looks for. A mistake copied into all four baselines (the common
case when one baseline is built and then rotated) would not be caught by it. The two still missed are the
VAV fan pressure and the undersized furnace.

## What the clean sets showed

The new economizer check fails two of the lab's own reference sets in climate zone 1A, because their
baselines kept the prototype's economizer. Two of the seeding processes had pointed out the same thing on
their own. The reference sets are less clean than the lab assumed; see
[scorecard-0.4.5-substitute-climate.md](scorecard-0.4.5-substitute-climate.md).

## Still open after both rounds

Equipment efficiency against Section 6.4; fenestration U-factor and SHGC against the tables; roof
insulation under an attic; mistakes present in all four baselines that no table check covers; a third
round, seeded after these checks, with school and hotel.
