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

from enfilade.idf import Idf
from enfilade.ui import geometry, server, strings
from enfilade.ui.project import ProjectFile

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
    page = pkgutil.get_data("enfilade.ui", "app.html").decode("utf-8")
    # Nothing is loaded from the network: no outside src, stylesheet, import or fetch target.
    assert not re.search(r"""src\s*=\s*["']https?://""", page) and "@import" not in page
    assert not re.search(r"""<link[^>]+href\s*=\s*["']https?://""", page)
    # The only outside addresses are reading links a person has to click, opened in a new tab without a referrer.
    for m in re.finditer(r"""<a\b[^>]*href\s*=\s*["']https?://[^>]*>""", page):
        assert 'target="_blank"' in m.group(0) and 'rel="noopener noreferrer"' in m.group(0), m.group(0)
    outside = set(re.findall(r"""https?://[^\s"'`<>)\]]+""", page))
    assert all(u.startswith(("https://unmethours.com/", "https://leeduser.buildinggreen.com/", "https://www.buildinggreen.com/",
                             "http://www.w3.org/")) for u in outside), outside
    assert re.findall(r"url\(([^)]*)\)", page) == ['"/font.woff2"']          # the only fetch is the bundled typeface
    assert len(pkgutil.get_data("enfilade.ui", "InstrumentSans.woff2")) > 20000
    assert b"Open Font License" in pkgutil.get_data("enfilade.ui", "InstrumentSans-OFL.txt")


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


# ----------------------------------------------------------------------------- threads and errors
def _client(tmp_path):
    p = run(tmp_path, "proposed", role="proposed", lpd_w=700.0, elec_gj=(80.0, 50.0))
    b = run(tmp_path, "B000")
    srv, url = server.start(server.Session())
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base, token = url.split("/?t=")

    def call(path, data=None, raw=False):
        req = urllib.request.Request(base + path, json.dumps(data).encode() if data is not None else None, {"X-Token": token})
        try:
            body = urllib.request.urlopen(req).read()
            return body if raw else json.loads(body)
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read() or b"{}")
    call("/api/runs", {"proposed": p.path, "baselines": [b.path]})
    return srv, call


def test_review_payload_export_download_from_different_threads_100_times(tmp_path):
    """The server answers every request on a new thread. A result opened by one request is read by the
    next ones, so each step here runs on a thread of its own, and several rounds overlap."""
    srv, call = _client(tmp_path)
    errors = []

    def step(fn):
        box = []
        t = threading.Thread(target=lambda: box.append(fn()))
        t.start(); t.join()
        return box[0]

    def one_round(i):
        try:
            if i % 10 == 0:                                   # a fresh review now and then replaces the open results
                assert step(lambda: call("/api/review", {}))["summary"]["PASS"] > 0
            assert step(lambda: call("/api/payload"))["findings"]
            assert len(step(lambda: call("/api/export", {}))["files"]) == 4
            assert step(lambda: call("/api/download?file=submittal.xlsx", raw=True))[:2] == b"PK"
        except Exception as exc:                              # noqa: BLE001 - collected and reported below
            errors.append(f"round {i}: {exc!r}")
    try:
        step(lambda: call("/api/review", {}))
        for start in range(0, 100, 4):                        # four rounds at a time, 100 in all
            threads = [threading.Thread(target=one_round, args=(i,)) for i in range(start, start + 4)]
            [t.start() for t in threads]
            [t.join() for t in threads]
        assert not errors, errors[:3]
    finally:
        srv.shutdown()
        srv.server_close()


def test_an_unforeseen_error_gets_a_clear_reply_and_a_local_log(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path)); monkeypatch.setenv("USERPROFILE", str(tmp_path))
    srv, call = _client(tmp_path)

    def broken(*a, **k):
        raise RuntimeError("disk on fire")
    try:
        call("/api/review", {})
        monkeypatch.setattr(server.package, "to_xlsx", broken)
        for path, data in (("/api/export", {}), ("/api/download?file=submittal.xlsx", None)):
            code, body = call(path, data)                    # POST and GET both answer instead of dropping the line
            assert code == 500 and body["unexpected"] and "RuntimeError: disk on fire" in body["error"]
            log = open(body["log"], encoding="utf-8").read()
            assert "Traceback" in log and "disk on fire" in log and str(tmp_path) in body["log"]
        assert call("/api/fact", {"value": 1}) == (400, {"error": "The request is missing 'key'."})
        assert call("/api/state")["version"]                 # and the server is still alive
    finally:
        srv.shutdown()
        srv.server_close()


def test_climate_zones_follow_the_edition():
    from enfilade.ui.project import climate_zones
    z10, z16 = climate_zones("2010"), climate_zones("2016")
    assert z10[0] == "1A" and "0A" not in z10 and z16[:2] == ["0A", "0B"] and climate_zones("2019") == z16
    assert z16[-2:] == ["7", "8"] and "6C" not in z16 and "5C" in z16 and len(z10) == 17
    p = ProjectFile()
    p.set_fact("climate_zone", "7a")                               # an older file's "7A" is zone 7
    assert p.value("climate_zone") == "7"
    with pytest.raises(ValueError, match="zone 0 starts with the 2016 edition"):
        p.set_fact("climate_zone", "0A")                           # no edition set: 2010
    p.set_fact("edition", "2016"); p.set_fact("climate_zone", "0A")
    with pytest.raises(ValueError, match="Change the climate zone first"):
        p.set_fact("edition", "2010")
    assert server.Session(p).state()["fact_defs"]["climate_zone"]["choices"] == z16
