# Changelog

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
