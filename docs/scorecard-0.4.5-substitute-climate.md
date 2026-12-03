# Fault lab scorecards for 0.4.5 (substitute climate)

4 December 2026. The same runs as [scorecard-v0.2-substitute-climate.md](scorecard-v0.2-substitute-climate.md)
(Miami in place of Taipei, EnergyPlus 25.2), scored again with the checks added since: sizing factors,
economizer by climate zone, water heating fuel, exterior lighting, baselines identical apart from orientation.

- **Chicago (cold set): 5 of 5 detected, 0 FAIL on clean sets.** Unchanged.
- **Miami: 37 of 41 detected.** The same four misses as before (F08, F10, F12, F32), which come from sizing
  factors and thresholds calibrated for Taipei.
- **Miami clean sets: 7 FAIL, up from 5.** Five are the medium office's unmet hours, as before. **Two are
  new and are right:** the lab's reference baselines for the retail store and the medium office kept the
  prototype's economizer, and the baseline has none in climate zone 1A. The lab's baseline builder does not
  yet set the economizer; until it does, this finding belongs on those sets.
- The new REVIEW on sizing factors also appears on clean sets where the lab chose a cooling factor other
  than 1.15. That too describes the lab's models correctly.
- "Baselines identical apart from orientation" passes on all five clean sets.

Still to do: run the lab with the Taipei weather file for the reference scorecard, and make the lab's
baseline builder set economizers and sizing factors so its reference sets are clean under the new checks.

## Miami (hot-humid), EnergyPlus 25.2

- Seeded faults detected with the right rule (and zone/cause where specified): **37 / 41**
- FAIL findings on clean proposed/baseline sets: **7** (3 buildings × proposed + 4 baseline orientations)

| Fault | Building | Seeded in | What was seeded | Expected | Result |
|---|---|---|---|---|---|
| F01 | OS | proposed | Partial-year run period (Jan–Jun) | HEALTH-YEAR FAIL | ✅ The weather-file run periods cover 4344 hours, not a full year (8760). Appendix G results and unmet hours must |
| F02 | OS | proposed | Invalid keyword (Building terrain) | HEALTH-RUN FAIL | ✅ EnergyPlus did not complete this run. A field contains a value the IDD does not allow (typo, or a keyword rena |
| F03 | OS | proposed | People schedule that does not exist | HEALTH-RUN FAIL | ✅ EnergyPlus stopped without writing its final summary (it crashed or was killed) — the last messages usually po |
| F04 | OS | proposed | Window larger than its wall (multiplier 8) | HEALTH-RUN FAIL | ✅ EnergyPlus did not complete this run. A window with a multiplier greater than 1 is in a zone with daylighting  |
| F05 | OS | proposed | Warm-up limited to 1 day (no convergence) | HEALTH-SEVERE FAIL | ✅ 21 severe errors in a completed run. Reviewers ask for severe errors to be resolved (or explained) because res |
| F06 | OS | proposed | Design days from another climate (Denver) with Taipei weather | SIZE-DD FAIL; UMLH-300 FAIL cause beyond_design_day | ✅ Sizing design days do not match the simulated climate: heating design day -17.9 °C vs 9.8 °C in the weather fi / top contributor CORE_ZN (cooling): beyond_design_day |
| F07 | OS | proposed | Cooling coil hard-sized at 50% of design (Perimeter_ZN_1) | UMLH-300 FAIL zone PERIMETER_ZN_1 cause hard_sized_below_design | ✅ top contributor PERIMETER_ZN_1 (cooling): hard_sized_below_design |
| F08 | OS | proposed | Cooling coil never available (Perimeter_ZN_2) | UMLH-300 FAIL zone PERIMETER_ZN_2 cause never_delivers | ❌ top contributor PERIMETER_ZN_2 (cooling): system_off |
| F09 | OS | proposed | HVAC starts at 11:00, after occupancy (stay off at night) | UMLH-300 FAIL cause system_off; CONS-HVAC-SCHED FAIL | ✅ top contributor CORE_ZN (cooling): system_off / The HVAC serving 5 zones runs on different hours in the proposed and baseline models. |
| F10 | OS | proposed | No night cycling and 40 °C setup: HVAC starts at occupancy into a hot building | UMLH-300 PASS cause morning_recovery; CONS-TSTAT-CLG FAIL | ❌ top contributor PERIMETER_ZN_1 (cooling): partial_output / Cooling setpoint schedule differs between proposed and baseline in 4 zones (4 baseline runs). |
| F32 | OS | proposed | Cooling sized with no margin (sizing factor 1.0) in a humid climate | UMLH-300 FAIL cause supply_air_not_at_setpoint | ❌ top contributor CORE_ZN (cooling): partial_output |
| F33 | OL | proposed | Chiller chilled-water flow hard-sized at 24% of design (left over from the Denver model) | UMLH-300 * cause hard_sized_below_design | ✅ top contributor PERIMETER_MID_ZN_1 (cooling): hard_sized_below_design |
| F11 | OM | proposed | Zone airflow sized for 6 °C supply air while the system supplies 12.8 °C (Perimeter_bot_ZN_1) | UMLH-300 FAIL zone PERIMETER_BOT_ZN_1 cause terminal_at_max_airflow | ✅ top contributor PERIMETER_BOT_ZN_1 (cooling): terminal_at_max_airflow |
| F12 | OS | proposed | Compliant: proposed 166 h vs baselines ~70 h (no 50-hour rule since 90.1-2010) | UMLH-300 PASS; UMLH-DIFF INFO | ❌ FAIL: 328.2 unmet load hours: time with at least one zone outside setpoint while occupied (limit 300 for the p / Proposed 328.2 h vs baseline average 102.3 h (+225.9 h). 90.1-2010 and 2016 set no limit on this difference —  |
| F13 | OS | B000 | Baseline coil hard-sized at 50% (Perimeter_ZN_1) | UMLH-300 FAIL zone PERIMETER_ZN_1 cause hard_sized_below_design | ✅ top contributor PERIMETER_ZN_1 (cooling): hard_sized_below_design |
| F14 | OS | B000 | Baseline occupancy +25% in Perimeter_ZN_1 | CONS-PEOPLE FAIL zone PERIMETER_ZN_1 | ✅ zone PERIMETER_ZN_1 listed |
| F15 | OS | B000 | Baseline occupancy schedule changed (Core_ZN) | CONS-PEOPLE FAIL zone CORE_ZN | ✅ zone CORE_ZN listed |
| F16 | OS | B000 | Baseline plug loads −20% | CONS-PLUG FAIL; CONS-EQUIP-TOTAL FAIL | ✅ Electric equipment power (level × schedule) differs between proposed and baseline in 5 zones. / Annual interior equipment (plug and process) energy differs between proposed and baseline. |
| F17 | OS | B000 | Baseline plug-load schedule changed | CONS-PLUG FAIL | ✅ Electric equipment power (level × schedule) differs between proposed and baseline in 5 zones. |
| F18 | OS | B000 | Baseline cooling setpoint 25 °C instead of 24 °C | CONS-TSTAT-CLG FAIL | ✅ Cooling setpoint schedule differs between proposed and baseline in 4 zones. |
| F19 | OS | B000 | Baseline heating setback deeper | CONS-TSTAT-HTG FAIL | ✅ Heating setpoint schedule differs between proposed and baseline in 4 zones. |
| F20 | OS | B000 | Baseline infiltration +50% | CONS-INFIL REVIEW | ✅ Infiltration differs in 5 zones. A difference needs justification (e.g. envelope testing); otherwise use the s |
| F21 | OS | B000 | Baseline lighting schedule changed | CONS-LSCHED REVIEW | ✅ Lighting schedules differ in 5 zones. Under 90.1-2010 schedules stay identical; lighting-control savings are t |
| F22 | OS | B000 | Baseline outdoor air +30% | CONS-OA REVIEW | ✅ Minimum outdoor-air intake of the air systems differs and zone design outdoor air differs in 5 zones. Minimum  |
| F23 | OS | B000 | Baseline simulated with another weather file | CONS-SITE FAIL | ✅ Proposed and baseline were not simulated under the same conditions. |
| F24 | OS | B000 | Baseline zone multiplier 2 (Perimeter_ZN_4) | CONS-ZONES FAIL | ✅ The models do not describe the same building: zones or floor areas differ. |
| F25 | OS | B000 | Gas equipment only in the baseline (Core_ZN) | CONS-GAS-EQUIP FAIL zone CORE_ZN | ✅ zone CORE_ZN listed |
| F26 | OS | B000 | Baseline HVAC runs 24/7 | CONS-HVAC-SCHED FAIL | ✅ The HVAC serving 5 zones runs on different hours in the proposed and baseline models. |
| F27 | OS | none | Only one baseline orientation submitted | BASE-ROTATION FAIL | ✅ 1 baseline run submitted; missing orientations +90°, +180°, +270°. |
| F28 | OS | none | Baseline orientations 0/90/90/270 (180 missing) | BASE-ROTATION FAIL | ✅ 4 baseline runs submitted; missing orientation +180°. |
| F29 | OS | B000 | Baseline window area differs from proposed (one window removed) | BASE-WWR FAIL | ✅ Baseline windows are not distributed by orientation in the same proportion as the proposed. |
| F30 | OS | none | Heat pump baseline for a fossil-fuel heated building | BASE-SYSTEM FAIL | ✅ Expected System 3 – PSZ-AC (packaged rooftop AC, fossil furnace) for this building (nonresidential, 3 floors o |
| F31 | RS | none | Furnace baseline for an electrically heated building | BASE-SYSTEM FAIL | ✅ Expected System 4 – PSZ-HP (packaged rooftop heat pump) for this building (nonresidential, 3 floors or fewer a |
| F40 | OS | B000 | Baseline fan pressure rise −30% (fan power below the formula) | BASE-FAN FAIL | ✅ Baseline fan power is below the Appendix G formula on 5 of 20 air systems checked. Lowest: PSZ-AC:1 [B000] at  |
| F41 | OS | B000 | Baseline fan pressure rise +40% with no pressure-drop adjustment documented | BASE-FAN REVIEW | ✅ Baseline fan power is above the formula without pressure-drop adjustments on 5 of 20 air systems checked (high |
| F42 | OS | B000 | Baseline walls better insulated than the baseline assembly (R × 2.5) | BASE-ENVELOPE FAIL | ✅ 1 baseline exterior construction differs from the climate zone 1 baseline U-factor. Largest: above-grade wall  |
| F43 | OS | B000 | Baseline lighting power −40% in one orientation run | BASE-LPD FAIL | ✅ Baseline lighting power density is 0.81 W/ft² (8.7 W/m²); the Building Area Method value for office is 0.90 W/ |
| F44 | OS | none | 90.1-2019 project with the baseline lighting left at the 2010 value (the 2019 tables were compared with their text in 0.4.2, so the finding is firm) | BASE-LPD FAIL | ✅ Baseline lighting power density is 0.90 W/ft² (9.7 W/m²); the Building Area Method value for office is 1.00 W/ |
| F45 | RS | B000 | Baseline rooftop-unit fan pressure rise −30% (System 3) | BASE-FAN FAIL | ✅ Baseline fan power is below the Appendix G formula on 4 of 16 air systems checked. Lowest: PSZ-AC:1 [B000] at  |
| F35 | RS | none | 90.1-2016, climate zone 2A: furnace baseline where Table G3.1.1-3 needs a heat pump (System 4) | BASE-SYSTEM FAIL | ✅ Expected System 4 – PSZ-HP (packaged rooftop heat pump) for this building (retail, 2 floors or fewer; 24,692 f |
| F36 | OS | none | 90.1-2016: baseline at the proposed WWR — Table G3.1.1-1 may require another value (offices 5,000–50,000 ft²: 31%) | BASE-WWR-2016 REVIEW | ✅ Baseline WWR 21.2%. Under 90.1-2016, building types listed in Table G3.1 #5(c) and Table G3.1.1-1 take their p |

## Clean sets

- **OS**: 0 FAIL, 2 REVIEW
  - REVIEW BASE-SIZING : The baseline sizing factors are not 1.25 for heating and 1.15 for cooling in every baseline model. If the capacities were entered by hand at those ratios instead, say so in the narrative; otherwise se
  - REVIEW LEED-PROCESS : Process energy (interior and exterior equipment, refrigeration) is 25% of baseline site energy. LEED asks for documentation when process energy cost is under 25% of the baseline energy cost (cost basi
- **RS**: 1 FAIL, 1 REVIEW
  - REVIEW LEED-PROCESS : Process energy (interior and exterior equipment, refrigeration) is 14% of baseline site energy. LEED asks for documentation when process energy cost is under 25% of the baseline energy cost (cost basi
  - FAIL BASE-ECON : 12 baseline air systems have an economizer; the baseline has none in climate zone 1A.
- **OM**: 6 FAIL, 6 REVIEW
  - FAIL BASE-SYSTEM (true finding, not counted): The prototype's packaged VAV uses electric reheat; System 5 requires hot-water reheat from a fossil boiler, so the clean baseline is genuinely not System 5.
  - REVIEW HEALTH-WARN proposed: 1 kind of warning may change results (or are frequent and not in the knowledge base) and are likely to draw a review comment.
  - REVIEW HEALTH-WARN B000: 1 kind of warning may change results (or are frequent and not in the knowledge base) and are likely to draw a review comment.
  - REVIEW HEALTH-WARN B090: 1 kind of warning may change results (or are frequent and not in the knowledge base) and are likely to draw a review comment.
  - REVIEW HEALTH-WARN B180: 1 kind of warning may change results (or are frequent and not in the knowledge base) and are likely to draw a review comment.
  - REVIEW HEALTH-WARN B270: 1 kind of warning may change results (or are frequent and not in the knowledge base) and are likely to draw a review comment.
  - REVIEW BASE-SIZING : The baseline sizing factors are not 1.25 for heating and 1.15 for cooling in every baseline model. If the capacities were entered by hand at those ratios instead, say so in the narrative; otherwise se
  - FAIL UMLH-300 proposed: 344.2 unmet load hours: time with at least one zone outside setpoint while occupied (limit 300 for the proposed and each baseline). Main contributor: PERIMETER_TOP_ZN_2 (cooling, 109 h) — The air syst
  - FAIL UMLH-300 B000: 353.8 unmet load hours: time with at least one zone outside setpoint while occupied (limit 300 for the proposed and each baseline). Main contributor: PERIMETER_TOP_ZN_2 (cooling, 120 h) — The air syst
  - FAIL UMLH-300 B090: 321.0 unmet load hours: time with at least one zone outside setpoint while occupied (limit 300 for the proposed and each baseline). Main contributor: PERIMETER_TOP_ZN_2 (cooling, 136 h) — The air syst
  - FAIL UMLH-300 B180: 361.0 unmet load hours: time with at least one zone outside setpoint while occupied (limit 300 for the proposed and each baseline). Main contributor: PERIMETER_TOP_ZN_4 (cooling, 125 h) — The air syst
  - FAIL UMLH-300 B270: 312.2 unmet load hours: time with at least one zone outside setpoint while occupied (limit 300 for the proposed and each baseline). Main contributor: PERIMETER_TOP_ZN_4 (cooling, 138 h) — The air syst
  - FAIL BASE-ECON : 12 baseline air systems have an economizer; the baseline has none in climate zone 1A.


## Chicago (cold), EnergyPlus 25.2

- Seeded faults detected with the right rule (and zone/cause where specified): **5 / 5**
- FAIL findings on clean proposed/baseline sets: **0** (2 buildings × proposed + 4 baseline orientations)

| Fault | Building | Seeded in | What was seeded | Expected | Result |
|---|---|---|---|---|---|
| C01 | RS | proposed | Furnace hard-sized at 40% of design (Back_Space) | UMLH-300 * zone BACK_SPACE cause hard_sized_below_design | ✅ top contributor BACK_SPACE (heating): hard_sized_below_design |
| C02 | RS | proposed | Furnace never available (Front_Retail) | UMLH-300 FAIL zone FRONT_RETAIL cause never_delivers | ✅ top contributor FRONT_RETAIL (heating): never_delivers |
| C03 | OS | proposed | Heating sized on a +2 °C design day instead of the 99.6% condition | UMLH-300 * cause beyond_design_day; SIZE-DD FAIL | ✅ top contributor PERIMETER_ZN_3 (heating): beyond_design_day / Sizing design days do not match the simulated climate: heating design day 2.0 °C vs -19.8 °C in the weather fi |
| C04 | OS | proposed | 10 °C night setback with no night cycling (morning warm-up) | UMLH-300 * cause morning_recovery; CONS-TSTAT-HTG FAIL | ✅ top contributor PERIMETER_ZN_3 (heating): morning_recovery / Heating setpoint schedule differs between proposed and baseline in 4 zones (4 baseline runs). |
| C05 | OS | proposed | Heat pump backup heater hard-sized at 20% (Perimeter_ZN_1) | UMLH-300 * zone PERIMETER_ZN_1 cause hard_sized_below_design | ✅ top contributor PERIMETER_ZN_1 (heating): hard_sized_below_design |

## Clean sets

- **OS**: 0 FAIL, 3 REVIEW
  - REVIEW BASE-SIZING : The baseline sizing factors are not 1.25 for heating and 1.15 for cooling in every baseline model. If the capacities were entered by hand at those ratios instead, say so in the narrative; otherwise se
  - REVIEW BASE-ECON : 20 baseline air systems have no economizer; baseline Systems 3 to 8 have one in climate zone 5A unless an exception to G3.1.2.6 applies.
  - REVIEW BASE-FAN : Baseline fan power is above the formula without pressure-drop adjustments on 1 of 20 air systems checked (highest: PSZ-AC:5 [B270], 105% of the formula). That is right only if the difference is the ad
- **RS**: 0 FAIL, 2 REVIEW
  - REVIEW BASE-ECON : 4 baseline air systems have no economizer; baseline Systems 3 to 8 have one in climate zone 5A unless an exception to G3.1.2.6 applies.
  - REVIEW LEED-PROCESS : Process energy (interior and exterior equipment, refrigeration) is 12% of baseline site energy. LEED asks for documentation when process energy cost is under 25% of the baseline energy cost (cost basi
