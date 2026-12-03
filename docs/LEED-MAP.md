# Which LEED credit asks for what

How the energy prerequisite and credit of each LEED BD+C version map to an edition of ASHRAE 90.1 and to
what enfilade computes. Written from the USGBC reference guides in my own words; section and table names
are given so each line can be checked. Items marked **to confirm** were not settled by this reading.

| | LEED v4 | LEED v4.1 | LEED v5 |
|---|---|---|---|
| Prerequisite | EA Prerequisite, Minimum Energy Performance | EA Prerequisite, Minimum Energy Performance | EAp2, Minimum Energy Efficiency |
| Credit | EA Credit, Optimize Energy Performance | EA Credit, Optimize Energy Performance | EAc3, Enhanced Energy Efficiency (up to 10 points, New Construction) |
| 90.1 edition | 2010 | 2016 | 2019 for projects registered before 1 January 2028; 2022 after (Option 1, Option 2) |
| enfilade rule pack | `2010` | `2016` | `2019`. There is no `2022` pack yet. |
| What is compared | Proposed against baseline, percentage improvement | Performance Cost Index against its target (90.1 Section 4.2.1.1) | Performance index against its target, on a future source energy metric |
| Metric | Energy cost | Energy cost and greenhouse gas emissions, each with its own points table | Future source energy; electricity counted at 2.0 times site energy for the U.S. |
| Performance factors | not used | 90.1-2016 Table 4.2.1.1 | Replaced by the guide's own table (EAp2 Table 1, repeated as EAc3 Table 5), by building type and climate zone |
| Prerequisite threshold | 5% new construction, 3% major renovation, 2% core and shell | Index at or below its target | Index at or below its target |

## Points

**LEED v4**, new construction, percentage improvement in cost (credit Table 1): 6% is 1 point and each
further 2% adds one up to 26% (11 points); 29% is 12. Major renovation and core and shell have their own
columns, 2 and 3 points lower at the start. The rows above 29% were not re-read in this pass: **to confirm**.

**LEED v4.1**, new construction, two tables added together. Cost (Table 1): 5, 10, 15, 20, 25, 30, 35, 40
and 45% below the target give 1 to 9 points. Greenhouse gas (Table 2): 5, 10, 16, 24, 32 and 40% give 1 to
6 points, and the table continues. The columns for schools and healthcare could not be read reliably from
the extracted text: **to confirm**.

**LEED v5**, new construction, energy simulation option (EAc3 Table 4). Without on-site renewables: every
3% below the target is a point, from 3% (1 point) to 30% (10 points). With on-site renewables: every 10%,
from 10% to 100%.

## What this means for enfilade today

- v4 and v4.1 on cost: computed today.
- v4.1 greenhouse gas metric: not computed. It needs emission factors per fuel: **to confirm** where a
  project should take them from.
- v5 future source energy metric: not computed. The guide gives the factor for electricity only; the
  factors for other fuels are **to confirm**. The performance factor is entered by hand as the project fact
  `bpf`; the guide's table could fill it in from building type and climate zone once the metric exists.
- v5 also has a prescriptive route (EAc3 Option 1) that needs no simulation. enfilade does not cover it.
- Related v5 items that touch the model but are not checked: EAp1 (operational carbon projection), EAc1
  (electrification), EAc2 (peak thermal loads), EAc4 (renewable energy), EAc6 (grid interactive).
