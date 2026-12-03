# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""The interface: project file with provenance, geometry for the 3-D view, the local-only server."""

import json
import pkgutil
import re
import threading
import urllib.error
import urllib.request

import pytest

from prereview.idf import Idf
from prereview.ui import geometry, server, strings
from prereview.ui.project import ProjectFile

from test_v02 import run


# ----------------------------------------------------------------------------- provenance
def test_a_value_is_confirmed_only_with_a_source(tmp_path):
    p = ProjectFile()
    with pytest.raises(ValueError):
        p.set_fact("climate_zone", "2A", "confirmed")
    p.set_fact("climate_zone", "2A", "confirmed", "ASHRAE 169, weather file location")
    p.set_fact("heating_source", "electric", "assumed", "plant not selected")
    p.set_fact("floors_above_grade", "12")                       # no source: stays open
    assert p.facts["floors_above_grade"].value == 12 and p.facts["floors_above_grade"].state == "to_confirm"
    assert sorted(p.open_facts()) == ["floors_above_grade", "heating_source"]
    with pytest.raises(ValueError):
        p.set_fact("colour", "blue")
    path = p.save(str(tmp_path / "project.prj.json"))
    q = ProjectFile.load(path)
    assert q.to_dict() == p.to_dict()
    info = q.to_project_info()
    assert (info.climate_zone, info.floors_above_grade, info.heating_source, info.edition) == ("2A", 12, "electric", "2010")
    p.set_fact("floors_above_grade", "")                          # clearing removes the fact
    assert "floors_above_grade" not in p.facts


# ----------------------------------------------------------------------------- geometry
IDF = """GlobalGeometryRules,UpperLeftCorner,Counterclockwise,Relative;
Zone,Z1,0,10,20,0,1,1;
BuildingSurface:Detailed,W1,Wall,C,Z1,,Outdoors,,SunExposed,WindExposed,0.5,4,0,0,3,0,0,0,5,0,0,5,0,3;
BuildingSurface:Detailed,P1,Wall,C,Z1,,Surface,P1b,NoSun,NoWind,,4,0,0,3,0,0,0,0,5,0,0,5,3;
FenestrationSurface:Detailed,G1,Window,GC,W1,,AutoCalculate,,1,4,1,0,2,1,0,1,4,0,1,4,0,2;
"""


def test_geometry_reads_vertices_and_applies_zone_origin():
    g = geometry.building(Idf(IDF))
    assert [s["name"] for s in g["surfaces"]] == ["W1"]            # the interior partition is left out
    assert g["surfaces"][0]["pts"] == [[10, 20, 3], [10, 20, 0], [15, 20, 0], [15, 20, 3]]
    assert g["windows"][0]["zone"] == "Z1" and g["windows"][0]["pts"][0] == [11, 20, 2]
    assert geometry.building(None) == {"surfaces": [], "windows": []}


# ----------------------------------------------------------------------------- strings and page
def test_every_rule_has_bilingual_title_and_reason():
    for rule in ("HEALTH-RUN", "HEALTH-YEAR", "HEALTH-INFO", "UMLH-300", "UMLH-TOL", "SIZE-DD", "CONS-PEOPLE", "CONS-PLUG",
                 "CONS-TSTAT-CLG", "CONS-HVAC-SCHED", "CONS-INFIL", "CONS-OA", "CONS-SITE", "BASE-ROTATION", "BASE-WWR-2016",
                 "BASE-SKYLIGHT", "BASE-SYSTEM", "BASE-FAN", "BASE-PUMP", "BASE-ENVELOPE", "BASE-LPD", "LEED-PROCESS", "PRE-YEAR"):
        s = strings.for_rule(rule)
        assert s.get("zh") and s.get("why_en") and s.get("why_zh"), rule
    assert strings.for_rule("CONS-TSTAT-CLG") is strings.RULES["CONS-TSTAT"]


def test_page_is_self_contained():
    page = pkgutil.get_data("prereview.ui", "app.html").decode("utf-8")
    assert not re.search(r"""(src|href)\s*=\s*["']https?://""", page) and "@import" not in page
    assert re.findall(r"url\(([^)]*)\)", page) == ['"/font.woff2"']          # the only fetch is the bundled typeface
    assert len(pkgutil.get_data("prereview.ui", "InstrumentSans.woff2")) > 20000
    assert b"Open Font License" in pkgutil.get_data("prereview.ui", "InstrumentSans-OFL.txt")


# ----------------------------------------------------------------------------- server
def test_server_is_local_only_and_needs_the_token(tmp_path):
    p = run(tmp_path, "proposed", role="proposed", lpd_w=700.0, elec_gj=(80.0, 50.0))
    b = run(tmp_path, "B000")
    session = server.Session()
    srv, url = server.start(session)
    assert srv.server_address[0] == "127.0.0.1"
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base, token = url.split("/?t=")

    def call(path, data=None, tok=token, host=None):
        headers = {"X-Token": tok, **({"Host": host} if host else {})}
        req = urllib.request.Request(base + path, json.dumps(data).encode() if data is not None else None, headers)
        try:
            return json.loads(urllib.request.urlopen(req).read())
        except urllib.error.HTTPError as exc:
            return exc.code
    try:
        assert call("/api/state", tok="wrong") == 403
        assert call("/api/state", host="attacker.example") == 403          # DNS rebinding
        assert call("/api/runs", {"proposed": str(tmp_path)}) == 400       # not a results folder
        st = call("/api/runs", {"proposed": p.path, "baselines": [b.path]})
        assert st["facts"]["edition"] == {**st["facts"]["edition"], "value": "2010", "state": "to_confirm"}
        assert st["project_path"].endswith("project.prj.json")
        assert call("/api/fact", {"key": "currency", "value": "TWD", "state": "confirmed"}) == 400
        call("/api/fact", {"key": "rate_electricity", "value": "0.1", "state": "assumed", "source": "placeholder"})
        assert [d["name"] for d in call("/api/browse?path=" + str(tmp_path))["dirs"] if d["is_run"]] == ["B000", "proposed"]
        pay = call("/api/review", {})
        assert pay["summary"]["PASS"] > 0 and {a["key"] for a in pay["assumed"]} >= {"rate_electricity", "edition"}
        assert all(f["title_zh"] for f in pay["findings"] if f["status"] in ("FAIL", "REVIEW"))
        item = pay["package"]["signoff"][0]["id"]
        assert call("/api/signoff", {"id": item, "decision": "not adopted"}) == 400
        assert call("/api/signoff", {"id": item, "decision": "not adopted", "reason": "superseded"})["item"]["reason"] == "superseded"
        assert set(call("/api/export", {})["files"]) == {"submittal.xlsx", "submittal.html", "review.html", "signoff.json"}
        # the project file remembers everything for the next session
        saved = ProjectFile.load(st["project_path"])
        assert saved.proposed == p.path and saved.facts["rate_electricity"].state == "assumed" and saved.signoff
    finally:
        srv.shutdown()
        srv.server_close()
