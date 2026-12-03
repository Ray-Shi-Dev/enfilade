# 2016 and 2019 rule packs compared with their text

December 2026. Every number the 2016 and 2019 rule packs use was compared with the I-P text of that
edition. The two editions were read separately and agree on all of them. This page records what was
compared and what came out; the standard's text is not reproduced here.

| What | Where in the standard | Result |
|---|---|---|
| Baseline system type by building type, floors, area and climate zone | Table G3.1.1-3 | Matches. Public assembly and hospital rows are not encoded; those building types are sent to a hand check. |
| Baseline window percentage by building area type (15 rows) | Table G3.1 #5(c), Table G3.1.1-1 | Newly encoded. Used when the project names its building type. |
| Skylight limit, 3% of roof | Table G3.1 #5(e) | Matches. |
| Fan power: 0.3 W/cfm for Systems 1 and 2; brake horsepower 0.00094 × cfm + A for Systems 3 and 4, 0.0013 × cfm + A for Systems 5 to 8 | G3.1.2.9, Table G3.1.2.9 | Matches. Systems 9 to 13 are not checked. |
| Motor efficiency, 19 motor sizes | Table G3.9.1 | Matches, all rows. |
| Roof (insulation above deck) and steel-framed wall U-factors, nonresidential, climate zones 0 to 8 | Tables G3.4-1 to G3.4-8 | Matches. Now stored as the standard's I-P values and converted. The residential column is newly encoded. |
| Lighting power density, Building Area Method, 32 rows | Table G3.1 #6, Table G3.8 | **Two values were wrong and are corrected:** hotel/motel is 1.09 W/ft² (was 1.0) and manufacturing facility is 1.17 W/ft² (was 1.3). The other 30 match. |
| Pump power: hot water 19, chilled water 22 in total (9 primary + 13 secondary), condenser water 19 W/gpm | G3.1.3.5, G3.1.3.10, G3.1.3.11 | Matches. **The exceptions were missing in every edition, 2010 included:** 14 W/gpm where heat is purchased and 16 W/gpm where chilled water is purchased. Added. |

What follows from it:

- Findings that rest on these tables can now be reported as FAIL under 2016 and 2019. Before, they stopped
  at REVIEW.
- Climate zone 0 exists from the 2016 edition (Table 5.5-0, and Table G3.4-1 covers zones 0 and 1). The 2010
  edition has zones 1 to 8.

Not encoded, so still a hand check: the semiheated envelope column, the Space-by-Space lighting table
(Table G3.7), the 3 W/gpm added for a computer-room fluid economizer, and recognising Systems 11 to 13 in a
model. Public assembly and hospital rows and the fan power of Systems 9 to 13 were encoded in 0.4.4 after a
second comparison with an independent source ([CROSSCHECK.md](CROSSCHECK.md)).

How to redo this: `tests/test_v02.py::test_fixed_baseline_tables_as_compared_with_the_2016_and_2019_text`
holds the numbers as they were read. Changing a table means changing that test, which means going back to
the text.
