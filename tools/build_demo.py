# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Build the public demonstration: the real interface as one static page, on a sample building.

    python tools/build_demo.py OUT_DIR PROPOSED_RUN BASELINE_RUN [BASELINE_RUN ...] [--download URL]

The runs must come from a public model (the fault lab's prototype buildings), never from a project.
Folder paths are replaced before anything is written. The page needs no server: the interface answers
its own requests from the embedded data.
"""

import json
import os
import pkgutil
import sys

from prereview import __version__
from prereview.ui import server

FACTS = [("name", "Sample office", "confirmed", "Sample project"),
         ("floors_above_grade", 1, "confirmed", "A-201 rev B, building section"),
         ("climate_zone", "1A", "confirmed", "ASHRAE 169, weather file location"),
         ("heating_source", "electric", "assumed", "Heating plant not selected yet"),
         ("lighting_building_type", "office", "to_confirm", ""),
         ("currency", "USD", "confirmed", "Client instruction"),
         ("rate_electricity", 0.12, "assumed", "Placeholder until the tariff is confirmed")]


def main(argv):
    download = "https://github.com/Ray-Shi-Dev/eplus-prereview/releases/latest/download/prereview.zip"
    if "--download" in argv:
        i = argv.index("--download")
        download = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    out, proposed, baselines = argv[0], argv[1], argv[2:]
    session = server.Session()
    session.project.proposed, session.project.baselines = proposed, baselines     # no project file is written
    session.project.set_fact("edition", "2010")
    for key, value, state, source in FACTS:
        session.project.set_fact(key, value, state, source)
    payload = session.review()
    state = session.state()
    shown = "C:\\Projects\\Sample office\\runs"
    state.update(project_path=shown[:-5] + "\\project.prj.json", home="", reviewed=True,
                 runs={"proposed": shown + "\\proposed", "baselines": [f"{shown}\\baseline-{r:03d}" for r in (0, 90, 180, 270)][:len(baselines)]})
    data = json.dumps({"state": state, "payload": payload, "download": download}, default=str, ensure_ascii=False)
    for path in sorted({proposed, *baselines, os.path.dirname(proposed), os.path.expanduser("~")}, key=len, reverse=True):
        data = data.replace(json.dumps(path)[1:-1], shown)
    assert os.path.expanduser("~") not in data
    page = pkgutil.get_data("prereview.ui", "app.html").decode("utf-8")
    page = page.replace("__TOKEN__", "").replace("__VERSION__", __version__).replace('url("/font.woff2")', 'url("font.woff2")')
    csp = ("<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; "
           "script-src 'unsafe-inline'; font-src 'self'; img-src data:; base-uri 'none'; form-action 'none'\">\n"
           "<meta name=\"robots\" content=\"noindex\">\n")
    page = page.replace("<title>prereview</title>", csp + "<title>prereview by Ray Shi: the whole life of a LEED energy model, live demonstration</title>")
    page = page.replace('<script>\n"use strict";', "<script>window.__DEMO__=" + data.replace("</", "<\\/") + ";</script>\n<script>\n\"use strict\";", 1)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page)
    with open(os.path.join(out, "font.woff2"), "wb") as fh:
        fh.write(pkgutil.get_data("prereview.ui", "InstrumentSans.woff2"))
    print(out, len(page), "bytes")


if __name__ == "__main__":
    main(sys.argv[1:])
