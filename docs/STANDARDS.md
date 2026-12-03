# Which edition of ASHRAE 90.1 applies

Checked in December 2026. LEED changes; confirm against the current rating system and addenda before
relying on this table.

| Rating system | Energy modeling reference (Appendix G) | How compliance is shown | Rule pack |
|---|---|---|---|
| LEED v4 BD+C | 90.1-2010 | Percentage cost saving against the baseline | `2010` |
| LEED v4 BD+C, projects registered from 1 March 2024 (energy update) | 90.1-2016 or later, through the v4.1 credit substitution | Performance Cost Index | `2016` |
| LEED v4.1 BD+C | 90.1-2016 | Performance Cost Index against its target, on cost and on greenhouse gas emissions | `2016` |
| LEED v5 BD+C, registered before 2028 | 90.1-2019 (with the envelope backstop addendum) | Performance Cost Index with LEED's own building performance factors, on a source energy metric | `2019` |
| LEED v5 BD+C, registered from 2028 | 90.1-2022 | as above | not yet |

Registration for LEED v4 and v4.1 has been extended to 30 June 2027, so projects under 90.1-2010 and
90.1-2016 will be in documentation and review for years after that.

Sources: USGBC rating system language as summarised on LEEDuser (v4, v4.1 and v5 Minimum Energy
Performance / Minimum Energy Efficiency pages and the LEED v4 2024 energy update), and trade summaries
of the v5 requirements and of the registration extension.

## What changes between editions for a checker

- **2010 → 2016.** The baseline becomes fixed: its envelope, lighting and motor values stay at the
  level of 90.1-2004 whatever the edition, the baseline system is chosen by climate zone instead of
  heating fuel, building types listed in the standard take their window-to-wall ratio from a table,
  and the result is expressed as a Performance Cost Index.
- **2016 → 2019.** The baseline rules enfilade checks are unchanged in structure. The performance
  factors change, and LEED v5 replaces them with its own, so the factor is a project fact
  (`bpf` in `project.toml`).

## Status of the rule packs

| Pack | Tables | Consequence |
|---|---|---|
| `2010` | Encoded from the 2010 edition | Table-based rules can report FAIL |
| `2016` | Compared with the I-P text of the 2016 edition, December 2026 ([record](VERIFICATION-2016-2019.md)) | Table-based rules can report FAIL |
| `2019` | Compared with the I-P text of the 2019 edition, December 2026 (same record) | Same |
| LEED v5 BD+C, registered from 2028 | 90.1-2022 | as above | not yet |

Registration for LEED v4 and v4.1 has been extended to 30 June 2027, so projects under 90.1-2010 and
90.1-2016 will be in documentation and review for years after that.

Sources: USGBC rating system language as summarised on LEEDuser (v4, v4.1 and v5 Minimum Energy
Performance / Minimum Energy Efficiency pages and the LEED v4 2024 energy update), and trade summaries
of the v5 requirements and of the registration extension.

## What changes between editions for a checker

- **2010 → 2016.** The baseline becomes fixed: its envelope, lighting and motor values stay at the
  level of 90.1-2004 whatever the edition, the baseline system is chosen by climate zone instead of
  heating fuel, building types listed in the standard take their window-to-wall ratio from a table,
  and the result is expressed as a Performance Cost Index.
- **2016 → 2019.** The baseline rules enfilade checks are unchanged in structure. The performance
  factors change, and LEED v5 replaces them with its own, so the factor is a project fact
  (`bpf` in `project.toml`).

## Status of the rule packs

| Pack | Tables | Consequence |
|---|---|---|
| `2010` | Encoded from the 2010 edition | Table-based rules can report FAIL |
| `2016` | Fixed-baseline values taken from the 90.1-2004 tables they reproduce; not yet compared with the 2016 text | Table-based rules report REVIEW instead of FAIL |
| `2019` | Same as `2016`; not yet compared with the 2019 text | Same |

Formula-based rules (fan power, pump power) and the rules that compare the baseline with the proposed
model do not depend on these tables, except for the motor efficiency used in fan power.

Regional practice (which edition projects in a given country actually use) is not documented here: it
follows the registration date of each project, not the country.
