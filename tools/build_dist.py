# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Build the files people download: dist/enfilade.pyz (the whole tool in one file, runs with any
Python 3.9+, nothing to install) and dist/enfilade_report/ (the OpenStudio measure with enfilade
bundled).

    python tools/build_dist.py
"""

import os
import shutil
import zipapp
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DIST = os.path.join(ROOT, "dist")


def _copy_package(dest: str) -> None:
    shutil.copytree(os.path.join(SRC, "enfilade"), os.path.join(dest, "enfilade"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for name in ("LICENSE", "NOTICE"):
        if os.path.isfile(os.path.join(ROOT, name)):
            shutil.copyfile(os.path.join(ROOT, name), os.path.join(dest, name))


def main() -> None:
    shutil.rmtree(DIST, ignore_errors=True)
    stage = os.path.join(DIST, "_stage")
    os.makedirs(stage)
    _copy_package(stage)
    pyz = os.path.join(DIST, "enfilade.pyz")
    zipapp.create_archive(stage, pyz, interpreter="/usr/bin/env python3", main="enfilade.cli:main",
                          compressed=True)
    shutil.rmtree(stage)
    measure = os.path.join(DIST, "enfilade_report")
    shutil.copytree(os.path.join(ROOT, "integrations", "openstudio", "enfilade_report"), measure)
    os.makedirs(os.path.join(measure, "resources"))
    _copy_package(os.path.join(measure, "resources"))
    with zipfile.ZipFile(os.path.join(DIST, "enfilade_report.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for folder, _, files in os.walk(measure):
            for f in files:
                p = os.path.join(folder, f)
                z.write(p, os.path.relpath(p, DIST))
    # the download most people take: the program, two launchers, the licence
    with zipfile.ZipFile(os.path.join(DIST, "enfilade.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        z.write(pyz, "enfilade/enfilade.pyz")
        for name in sorted(os.listdir(os.path.join(ROOT, "launch"))):
            z.write(os.path.join(ROOT, "launch", name), "enfilade/" + name)
        for name in ("LICENSE", "NOTICE", "TRADEMARKS.md"):
            z.write(os.path.join(ROOT, name), "enfilade/" + name)
    print(pyz, os.path.getsize(pyz), "bytes")


if __name__ == "__main__":
    main()
