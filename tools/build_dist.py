# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Build the files people download: dist/prereview.pyz (the whole tool in one file, runs with any
Python 3.9+, nothing to install) and dist/prereview_report/ (the OpenStudio measure with prereview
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
    shutil.copytree(os.path.join(SRC, "prereview"), os.path.join(dest, "prereview"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for name in ("LICENSE", "NOTICE"):
        if os.path.isfile(os.path.join(ROOT, name)):
            shutil.copyfile(os.path.join(ROOT, name), os.path.join(dest, name))


def main() -> None:
    shutil.rmtree(DIST, ignore_errors=True)
    stage = os.path.join(DIST, "_stage")
    os.makedirs(stage)
    _copy_package(stage)
    pyz = os.path.join(DIST, "prereview.pyz")
    zipapp.create_archive(stage, pyz, interpreter="/usr/bin/env python3", main="prereview.cli:main",
                          compressed=True)
    shutil.rmtree(stage)
    measure = os.path.join(DIST, "prereview_report")
    shutil.copytree(os.path.join(ROOT, "integrations", "openstudio", "prereview_report"), measure)
    os.makedirs(os.path.join(measure, "resources"))
    _copy_package(os.path.join(measure, "resources"))
    with zipfile.ZipFile(os.path.join(DIST, "prereview_report.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for folder, _, files in os.walk(measure):
            for f in files:
                p = os.path.join(folder, f)
                z.write(p, os.path.relpath(p, DIST))
    # the download most people take: the program, two launchers, the licence
    with zipfile.ZipFile(os.path.join(DIST, "prereview.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        z.write(pyz, "prereview/prereview.pyz")
        for name in sorted(os.listdir(os.path.join(ROOT, "launch"))):
            z.write(os.path.join(ROOT, "launch", name), "prereview/" + name)
        for name in ("LICENSE", "NOTICE"):
            z.write(os.path.join(ROOT, name), "prereview/" + name)
    print(pyz, os.path.getsize(pyz), "bytes")


if __name__ == "__main__":
    main()
