# Cross-check against independent sources

4 December 2026. The numbers in the rule packs were compared with sources that were written by other
people, for other programs, from the same standard. Nothing from those sources was run; their data files
and source code were read.

## Sources

| Source | What it is | Used for |
|---|---|---|
| openstudio-standards (NREL), commit `10de28c` of 30 November 2026 | The library OpenStudio uses to build Appendix G baselines. Its `ashrae_90_1_prm_2019` data files and code hold the 2019 Performance Rating Method tables; its `ashrae_90_1_2010` files hold the 2010 prescriptive tables | Everything below |
| Ruleset Checking Tool 0.5.0 (PNNL) | A checker for ASHRAE 229 model descriptions against 90.1-2019 Appendix G. Most of its data files are copies of the openstudio-standards ones, so it is not a second independent source for those. Its motor table (G3.9.1) was entered separately | Motor efficiency only |
| The text of 90.1-2010, 2016 and 2019 | Read wherever the two sides disagreed or the source had a row the pack lacked | Deciding who is right |

## Result

| Table | Rows compared | Agree | Disagree | Who is right |
|---|---|---|---|---|
| Motor efficiency, fixed baseline (Table G3.9.1), 2016 and 2019 | 19 | 19 | 0 | Also 19 of 19 against PNNL's separate table |
| Window percentage by building type (Table G3.1.1-1) | 15 | 15 | 0 | |
| Roof U-factor, insulation above deck, nonresidential and residential (Tables G3.4-1 to G3.4-8) | 18 | 18 | 0 | The source splits zone 3 into 3A, 3B, 3C with one value; counted once |
| Steel-framed wall U-factor, nonresidential and residential | 18 | 18 | 0 | Same |
| Lighting power density, Building Area Method (Table G3.8) | 32 | 32 | 0 | Includes the two values corrected in 0.4.2 (hotel/motel 1.09, manufacturing 1.17): the independent source has the corrected values |
| Baseline system type, by building type, floors and area (Table G3.1.1-3) | 54 combinations | 54 | 0 | Residential, heated-only storage, retail, other nonresidential |
| Fan power: 0.3 W/cfm; 0.00094 and 0.0013 brake horsepower per cfm (G3.1.2.9) | 3 | 3 | 0 | Read from the source's code |
| Pump power: 19, 9 + 13, 19 W/gpm; 14 and 16 where energy is purchased (G3.1.3.5, .10, .11) | 6 | 6 | 0 | Read from the source's code. Includes the purchased-energy values added in 0.4.2 |
| Motor efficiency, 2010 (Section 10 motor table) | 25 | 25 | 0 | |
| Roof and steel-framed wall U-factor, 2010 (Tables 5.5-1 to 5.5-8) | 16 | 0 exactly, 16 within 0.6% | 0 | **Both are right.** The pack holds the values printed in the SI edition (for example U-0.365); the source holds the I-P values converted (0.064 × 5.678 = 0.363). The two editions round differently. The check allows 5%, so no result changes |

**206 rows compared; no row where either side is wrong.**

## What the independent source had that the packs lacked

These four were "check by hand" until now. Each was read in the 2016 and 2019 text before being encoded.

| Item | What the text and the source say | Now |
|---|---|---|
| Public assembly system rows (Table G3.1.1-3) | Under 120,000 ft²: System 3 or 4. 120,000 ft² or more: System 12 or 13. Text and source agree | **Encoded.** Under 120,000 ft² the check is firm. For System 12 or 13 the expected system is named, but the check cannot yet recognise those systems in a model, so it reports REVIEW |
| Hospital system rows (note 4 to Table G3.1.1-3) | The text says System 5 or 7 in every climate zone and does not say where the line falls. The source uses the size rows of other nonresidential buildings | **Encoded as REVIEW, not FAIL**, with the source's reading, and the message says the dividing line is a reading |
| Fan power of Systems 9 to 13 (G3.1.2.9, Table G3.1.2.9) | Systems 9 and 10: 0.3 W/cfm for the supply fan. Systems 12 and 13: 0.00094 × cfm + A. System 11: 0.00062 × cfm + A. Text and source agree. The 2016 table heads its constant-volume column "Systems 3 to 4" although the formula above it names 12 and 13; the 2019 table names all four | **Encoded** in the formula. The non-mechanical cooling fan of Systems 9 and 10 (0.054 W/cfm) is not |
| Semiheated envelope column (Tables G3.4-1 to G3.4-8) | The source has the column | **Not encoded.** The checker has no way to know which spaces are semiheated, so there is nothing to apply the numbers to yet |
| Space-by-Space lighting (Table G3.7) | The source has 108 space types | **Not encoded.** The checker compares building lighting power; it does not assign space types |

## The PNNL tool as a second checker

Running it on the same models was looked at and not done:

- It reads ASHRAE 229 ruleset model descriptions, not EnergyPlus files. Producing those from EnergyPlus needs
  a conversion step and a hand-filled compliance file per model.
- It covers 90.1-2019 only. The test models here are 2010.
- Where this was developed, installing it was not permitted. Its package was downloaded and its data files
  were read, which is how the motor table above was compared.

It stays on the list for a computer where it can be installed, with 2019 models.

## How to redo this

Clone openstudio-standards, then compare `src/enfilade/rulesets/tables.py` with
`lib/openstudio-standards/standards/ashrae_90_1_prm/ashrae_90_1_prm_2019/data/*.json` (motors,
prm_wwr_bldg_type, construction_properties, prm_interior_lighting "Whole Building" rows, prm_baseline_hvac)
and with the constants in `ashrae_90_1_prm.AirLoopHVAC.rb` and `ashrae_90_1_prm.PlantLoop.rb`.
