# Contributing

Three ways to help, in rising order of effort. The first two need no agreement and no code.

1. **Try it on a finished model and tell us what was wrong or missing.** A false alarm, a check you
   expected, a fix pointer that does not match your version of OpenStudio, DesignBuilder or Honeybee.
   Use the issue forms.
2. **Share a reviewer comment, anonymised.** Real review comments decide which rules get written
   next. The form asks only for the gist of the comment and the kind of project, nothing that
   identifies the project.
3. **Add or correct a rule.** See "Adding a rule" below.

## Before you share anything

- **No client or project files.** Never attach an IDF, results file, drawing or report from a real
  project. Rule codes and numbers are enough for a bug report; the seeded-fault lab reproduces
  problems on public prototype models.
- **No text from standards.** ASHRAE standards, LEED reference guides and similar publications are
  copyrighted. Describe a requirement in your own words and name the section ("based on 90.1-2010
  G3.1.2.10").
- **If you are employed by an engineering or consulting firm,** code you write may belong to your
  employer under your contract, even outside office hours. Get written permission before sending
  code, or take part through issues and discussions instead. Feedback and ideas are always welcome.

## Contributor licence agreement

The first time you open a pull request, a bot asks you to sign the [CLA](CLA.md) with one comment. You
keep your copyright; the agreement lets the maintainer distribute your contribution under the
project's licence and under other licences. Pull requests cannot be merged without it. Organisations
can sign [CLA-corporate.md](CLA-corporate.md).

## Set up

```bash
git clone https://github.com/Ray-Shi-Dev/eplus-prereview && cd eplus-prereview
pip install -e ".[dev]"      # Python 3.9 or later; the tool itself has no dependencies
pytest -q
```

The fault lab needs EnergyPlus and is optional for most changes: see `docs/FAULTLAB.md`.

## Adding a rule

Read `docs/ARCHITECTURE.md` first (ten minutes). Then:

1. Pick the module in `src/prereview/rules/` that fits, or add one and list it in
   `rulesets/__init__.py`.
2. Write a function that takes the `Context` and returns `Finding` objects. A finding needs: a rule
   code, a status, a message with the numbers, the clause in your own words, evidence rows, the
   objects involved, and what to do about it.
3. Numbers that differ between editions of the standard go in the rule packs (`rulesets/`), not in
   the rule.
4. If you cannot be sure, report REVIEW, not FAIL. A FAIL must be something a reviewer would reject.
5. Add a unit test with a hand-calculated expected value, and, if you can run EnergyPlus, a fault-lab
   case. Clean sets must still produce no FAIL.
6. Add the rule to `docs/RULES.md` and its inputs to `docs/TRACE.md` and `guidance.py`.

```python
def _my_finding(ctx: Context) -> Finding:
    clause = f"{ctx.pack.title} G3.x.y — the requirement in your own words"
    value = ...                      # read from ctx.baselines[i].sql, never guessed
    if value_is_wrong:
        return Finding("BASE-MYRULE", "Short title", ctx.firm(FAIL), f"What is wrong, with {value:.1f} in it.",
                       clause=clause, evidence=[{"Baseline run": "...", "Value": "..."}],
                       objects=["Object name"], fixes=["What to change."])
    return Finding("BASE-MYRULE", "Short title", PASS, "What was checked.", clause=clause)
```

## Style

Plain Python, standard library only in `src/`. Commit messages say what changed and why in one line.
Do not commit generated reports, model files or tool-specific assistant configuration.

## Conduct and security

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) and [SECURITY.md](SECURITY.md).

Questions are welcome in Discussions; you do not need to be sure something is a bug to ask.
