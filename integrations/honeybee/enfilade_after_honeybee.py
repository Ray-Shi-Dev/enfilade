# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Review Honeybee simulation folders with enfilade.

Use it two ways:

1. From a terminal, with any Python 3.9 or later (the one installed with Ladybug Tools works):

       python enfilade_after_honeybee.py PROPOSED_FOLDER BASELINE_FOLDER [BASELINE_FOLDER ...]

   Each folder is the one that holds eplusout.sql for that simulation: for a Honeybee run, the
   "run" folder inside the simulation folder that "HB Run IDF" or "HB Model to OSM" reports.

2. Inside Grasshopper (Rhino 8 Python 3 script component): paste this file, add the inputs
   `proposed` (text), `baselines` (text list) and `out_dir` (text), and wire the folders in. The
   outputs `report` and `package` are the paths of the HTML report and the submittal package.

enfilade.pyz (or the enfilade package) must be importable: put enfilade.pyz next to this file,
or set the environment variable ENFILADE_PYZ to its path.
"""

import os
import sys


def _import_enfilade():
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    for cand in (os.environ.get("ENFILADE_PYZ"), os.path.join(here, "enfilade.pyz")):
        if cand and os.path.isfile(cand) and cand not in sys.path:
            sys.path.insert(0, cand)
    import enfilade  # noqa: F401
    from enfilade import api, cli
    from enfilade.report.html import render
    return api, cli, render


def review(proposed, baselines, out_dir, project_file=None, edition=None):
    """Write enfilade.html and the submittal package to out_dir. Returns (report path, package folder,
    number of FAIL findings)."""
    api, cli, render = _import_enfilade()
    args = type("Args", (), {"edition": edition})()
    project = cli.project_from(project_file, args)
    ctx, findings = api.review(proposed, list(baselines), project)
    os.makedirs(out_dir, exist_ok=True)
    report = os.path.join(out_dir, "enfilade.html")
    with open(report, "w", encoding="utf-8") as fh:
        fh.write(render(ctx, findings))
    package_dir = os.path.join(out_dir, "package")
    cli.write_package(ctx, findings, package_dir)
    return report, package_dir, sum(1 for f in findings if f.status == "FAIL")


if "proposed" in globals() and "baselines" in globals():          # running as a Grasshopper script component
    if proposed and baselines:                                     # noqa: F821
        report, package, fails = review(proposed, baselines,       # noqa: F821
                                        globals().get("out_dir") or os.path.join(proposed, "enfilade"))  # noqa: F821
elif __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    r, p, n = review(sys.argv[1], sys.argv[2:], os.path.join(sys.argv[1], "enfilade"))
    print(r, p, f"{n} FAIL", sep="\n")
