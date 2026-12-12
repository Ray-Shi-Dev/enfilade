# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Rule packs, baseline power/envelope/lighting rules, precheck, fixes, the Excel writer and the package."""

import io
import json
import os
import zipfile

import pytest

from enfilade import fix, guidance, package, precheck, xlsx
from enfilade.idf import Idf
from enfilade.model import ModelRun
from enfilade.rules import baseline as baseline_rules, envelope, lighting, systems
from enfilade.rules.base import FAIL, INFO, PASS, REVIEW, SKIPPED, Context, Finding, ProjectInfo
from enfilade.rulesets import editions, get_pack
from enfilade.rulesets.tables import MOTOR_EFF_2010, MOTOR_EFF_FIXED

from synth import SynthSql, err_text, write

ABUPS = "AnnualBuildingUtilityPerformanceSummary"


def run(tmp, name, role="baseline", north=0.0, roof_u="0.360", wall_u="0.705", lpd_w=968.75, fan_w=None,
        elec_gj=(100.0, 50.0), attic=False, wwr=None):
    folder = os.path.join(str(tmp), name)
    os.makedirs(folder, exist_ok=True)
    s = SynthSql(os.path.join(folder, "eplusout.sql"), hours=24, timesteps=4)
    s.general(weather="Lab", hours=8760.0, north=north)
    s.zone(1, "Z1", 100.0)
    s.tab(ABUPS, "Building Area", "Net Conditioned Building Area", "Area", "100.00", "m2")
    s.tab(ABUPS, "Building Area", "Total Building Area", "Area", "100.00", "m2")
    s.tab(ABUPS, "End Uses", "Interior Lighting", "Electricity", f"{elec_gj[0]}", "GJ")
    s.tab(ABUPS, "End Uses", "Interior Equipment", "Electricity", f"{elec_gj[1]}", "GJ")
    s.tab(ABUPS, "End Uses", "Total End Uses", "Electricity", f"{sum(elec_gj)}", "GJ")
    ivrs = "InputVerificationandResultsSummary"
    s.tab(ivrs, "Zone Summary", "Z1", "Conditioned (Y/N)", "Yes")
    s.tab(ivrs, "Zone Summary", "ATTIC", "Conditioned (Y/N)", "No")
    for surf, cons, zone, u, tilt in (("ROOF1", "ROOFCON", "Z1", roof_u, "0.00"),
                                      ("WALL1", "WALLCON", "Z1", wall_u, "90.00")) + (
            (("DECK", "DECKCON", "ATTIC", "2.900", "20.00"),) if attic else ()):
        for col, val, units in (("Construction", cons, ""), ("Zone", zone, ""), ("U-Factor with Film", u, "W/m2-K"),
                                ("U-Factor no Film", f"{1 / (1 / float(u) - 0.15):.3f}", "W/m2-K"),
                                ("Net Area", "50.00", "m2"), ("Tilt", tilt, "deg")):
            s.tab("EnvelopeSummary", "Opaque Exterior", surf, col, val, units)
    for col, val, units in (("Zone Name", "Z1", ""), ("Lighting Power Density", f"{lpd_w / 100:.4f}", "W/m2"),
                            ("Space Area", "100.00", "m2"), ("Total Power", f"{lpd_w}", "W")):
        s.tab("LightingSummary", "Interior Lighting", "Z1 LIGHTS", col, val, units)
    if wwr is not None:                                  # the same window share on all four sides
        for row, val in (("Above Ground Window-Wall Ratio", wwr), ("Window Opening Area", wwr)):
            for col in ("Total", "North (315 to 45 deg)", "East (45 to 135 deg)", "South (135 to 225 deg)",
                        "West (225 to 315 deg)"):
                s.tab("InputVerificationandResultsSummary", "Window-Wall Ratio", row, col,
                      f"{wwr if col == 'Total' or row.startswith('Above') else wwr / 4}", "")
    if fan_w is not None:
        for col, val, units in (("Type", "Fan:VariableVolume", ""), ("Max Air Flow Rate", f"{10000 / 2118.88:.5f}", "m3/s"),
                                ("Rated Electricity Rate", f"{fan_w}", "W"), ("Airloop Name", "VAV1", "")):
            s.tab("EquipmentSummary", "Fans", "VAV1 FAN", col, val, units)
    s.close()
    write(os.path.join(folder, "eplusout.err"), err_text([], completed=True))
    return ModelRun.load(folder, role, name)


def context(tmp, edition="2010", **kw):
    project = {k: kw.pop(k) for k in list(kw) if k in ProjectInfo.__dataclass_fields__}
    p = run(tmp, "proposed", role="proposed", lpd_w=700.0, elec_gj=(80.0, 50.0), wwr=kw.pop("proposed_wwr", None))
    b = [run(tmp, f"B{r:03d}", north=float(r), **kw) for r in (0, 90, 180, 270)]
    return Context(p, b, ProjectInfo(edition=edition, **project))


# ----------------------------------------------------------------------------- rule packs
def test_packs_and_review_cap(tmp_path):
    assert editions() == ("2010", "2016", "2019")
    assert all(get_pack(e).verified for e in editions())           # 2016 and 2019 compared with their text
    with pytest.raises(ValueError):
        get_pack("2007")
    table = {"2010": "ASHRAE 90.1-2010 X", "2016": "ASHRAE 90.1-2016 Y"}
    assert get_pack("2019").clause(table) == "ASHRAE 90.1-2019 Y"
    c10, c19 = context(tmp_path / "a"), context(tmp_path / "b", edition="2019")
    assert c10.firm(FAIL) == FAIL and c19.firm(FAIL) == FAIL and c19.firm(PASS) == PASS
    # a pack whose tables are not yet compared with its text can say REVIEW at most
    import dataclasses
    from enfilade import rulesets
    real = rulesets.packs()["2019"]
    rulesets.packs()["2019"] = dataclasses.replace(real, verified=False)
    try:
        assert c19.firm(FAIL) == REVIEW and c19.firm(PASS) == PASS
    finally:
        rulesets.packs()["2019"] = real


# ----------------------------------------------------------------------------- fan power (hand calculations)
def test_fan_formula_by_hand():
    # System 5, 10,000 cfm: 0.0013 x 10,000 = 13 bhp -> next motor 15 hp (92.4%) -> 13 x 746 / 0.924
    w, bhp, motor, eff = systems.baseline_fan_power(10000, 5, MOTOR_EFF_2010)
    assert (round(bhp, 3), motor, eff) == (13.0, 15, 92.4) and w == pytest.approx(10495.67, abs=0.01)
    # System 3, 2,000 cfm: 0.00094 x 2,000 = 1.88 bhp -> 2 hp (86.5%)
    w, bhp, motor, eff = systems.baseline_fan_power(2000, 3, MOTOR_EFF_2010)
    assert motor == 2 and w == pytest.approx(1.88 * 746 / 0.865, abs=0.01)
    # the fixed-baseline motor table is less efficient, so the same airflow gets more fan power
    assert systems.baseline_fan_power(10000, 5, MOTOR_EFF_FIXED)[0] == pytest.approx(13 * 746 / 0.91, abs=0.01)
    # a brake horsepower exactly at a motor size takes the next size up
    assert systems.baseline_fan_power(2 / 0.00094, 3, MOTOR_EFF_2010)[2] == 3
    assert systems.baseline_fan_power(1000, 1, MOTOR_EFF_2010)[0] == pytest.approx(300.0)


@pytest.mark.parametrize("fan_w,status", [(10495.7, PASS), (7000.0, FAIL), (14000.0, REVIEW)])
def test_fan_rule(tmp_path, monkeypatch, fan_w, status):
    monkeypatch.setattr(systems, "loop_systems", lambda model: {"VAV1": 5})
    from enfilade.rules import baseline
    monkeypatch.setattr(baseline, "modeled_systems", lambda model: {5: ["Z1"]})
    f = systems._fan_finding(context(tmp_path, fan_w=fan_w))
    assert f.status == status
    if status != PASS:
        assert f.data["fixable"] and f.data["fans"][0]["target_w"] == pytest.approx(10495.67, abs=0.01)
    if status == REVIEW:  # the implied adjustment is reported: 14000 x 0.924 / 746 - 13
        assert f.evidence[0]["Implied adjustment A (bhp)"] == f"{14000 * 0.924 / 746 - 13:.1f}"


def test_pump_loop_kind():
    assert systems._loop_kind(["PUMP:VARIABLESPEED", "CHILLER:ELECTRIC:EIR"]) == "chilled"
    assert systems._loop_kind(["COOLINGTOWER:SINGLESPEED"]) == "condenser"
    assert systems._loop_kind(["BOILER:HOTWATER"]) == "hot"
    assert systems._loop_kind(["WATERHEATER:MIXED"]) is None


# ----------------------------------------------------------------------------- envelope
def test_envelope_rule(tmp_path):
    c = context(tmp_path / "ok", climate_zone="1A", attic=True)
    f = envelope.check(c)[0]
    assert f.status == PASS and all(r["Construction"] != "DECKCON" for r in f.evidence)  # attic deck ignored
    f = envelope.check(context(tmp_path / "bad", climate_zone="1A", wall_u="0.300"))[0]
    assert f.status == FAIL and f.objects == ["WALLCON"] and f.data["constructions"][0]["target_u"] == 0.705
    # zone 4 under 2010 needs U-0.365 walls and U-0.273 roofs, so the zone-1 values fail there
    assert envelope.check(context(tmp_path / "z4", climate_zone="4A"))[0].status == FAIL
    # 2019, Table G3.4-1: 0.124 Btu/h-ft2-F = 0.704 W/m2-K, so 0.300 is wrong; without a climate zone nothing is claimed
    assert envelope.check(context(tmp_path / "p19", edition="2019", climate_zone="1A", wall_u="0.300"))[0].status == FAIL
    assert envelope.check(context(tmp_path / "nocz"))[0].status == SKIPPED


# ----------------------------------------------------------------------------- lighting
def test_lighting_rule(tmp_path):
    # 968.75 W over 100 m2 = 9.6875 W/m2 = 0.900 W/ft2: the 2010 office value
    assert lighting.check(context(tmp_path / "a", lighting_building_type="office"))[0].status == PASS
    f = lighting.check(context(tmp_path / "b", lighting_building_type="retail"))[0]
    assert f.status == FAIL and f.data["target_w_ft2"] == 1.40 and f.data["fixable"]
    assert lighting.check(context(tmp_path / "c"))[0].status == INFO
    assert lighting.check(context(tmp_path / "d", lpd_w=700.0))[0].status == REVIEW      # equals the proposed
    assert lighting.check(context(tmp_path / "e", lighting_building_type="castle"))[0].status == SKIPPED
    # 2019: office is 1.0 W/ft2 in the fixed baseline, and the pack is unverified
    assert lighting.check(context(tmp_path / "f", edition="2019", lighting_building_type="office"))[0].status == FAIL


# ----------------------------------------------------------------------------- precheck and fixes
IDF = """Version,25.2;
RunPeriod,RP,1,1,,3,31,,Sunday,No,No,No,Yes,Yes,No;
Timestep,1;
Lights,L1,Z1,S,Watts/Area,,10.0,,0,0.4,0.2;
Fan:VariableVolume,VAV1 FAN,S,0.6,1000.0,Autosize;
"""


def test_precheck(tmp_path):
    f = {x.rule_id: x for x in precheck.check_idf(Idf(IDF), "m.idf")}
    assert f["PRE-YEAR"].status == FAIL and f["PRE-SQL"].status == REVIEW and f["PRE-TIMESTEP"].status == REVIEW
    assert f["PRE-DESIGNDAYS"].status == FAIL                      # autosized fan, no design days
    good = IDF.replace(",3,31,", ",12,31,").replace("Timestep,1;", "Timestep,4;\nOutput:SQLite,SimpleAndTabular;")
    f = {x.rule_id: x for x in precheck.check_idf(Idf(good))}
    assert f["PRE-YEAR"].status == PASS and f["PRE-SQL"].status == PASS and "PRE-TIMESTEP" not in f


def test_precheck_compares_the_set(tmp_path):
    first, second = tmp_path / "baseline.idf", tmp_path / "proposed.idf"
    first.write_text("Timestep,4;\nRunPeriod,Year,1,1,,12,31;\n"
                     "OutputControl:ReportingTolerances,0.2,0.2;\n"
                     "Site:Location,Base,40,10,1,100;\nZone,A;\nZone,B;")
    # Labels, zone order, letter case and equivalent numbers do not change the settings.
    second.write_text(first.read_text().replace("Year", "Annual").replace("Base,40", "City,40.0")
                      .replace("Zone,A;\nZone,B;", "Zone,b;\nZone,a;"))
    assert precheck.check_set([first]) == []
    assert precheck.check_set([first, second]) == []
    second.write_text("Timestep,6;\nRunPeriod,Annual,2,1,,12,31;\n"
                      "Site:Location,City,41,10,1,100;\nZone,A;")
    findings = precheck.check_set([first, second])
    assert {f.objects[0] for f in findings} == {
        "Timestep", "RunPeriod", "OutputControl:ReportingTolerances", "Site:Location", "Zone",
    }
    assert all(f.status == REVIEW and "baseline.idf" in f.message and "proposed.idf" in f.message
               for f in findings)
    assert [f for f in precheck.check_files([first, second]) if f.rule_id == "PRE-SET"] == findings
    # Evidence is plain text a table can show: what each file has that the other lacks.
    zone = next(f for f in findings if f.objects[0] == "Zone")
    assert zone.evidence == [{"File": "baseline.idf", "Only in this file": "b"},
                             {"File": "proposed.idf", "Only in this file": "nothing the other file lacks"}]
    assert all(isinstance(v, str) for f in findings for row in f.evidence for v in row.values())


def test_fix_writes_new_file_and_lists_changes(tmp_path):
    c = context(tmp_path, fan_w=7000.0)
    for b in c.baselines:
        b.idf_path = os.path.join(b.path, "in.idf")
        write(b.idf_path, IDF)
        b.idf = Idf.from_file(b.idf_path)
    fan = Finding("BASE-FAN", "t", FAIL, "m", data={"fixable": True, "fans": [
        {"model": b.label, "loop": "VAV1", "system": 5, "cfm": 10000.0, "modeled_w": 7000.0, "target_w": 10500.0,
         "fans": ["VAV1 FAN"]} for b in c.baselines]})
    lpd = Finding("BASE-LPD", "t", FAIL, "m", data={"fixable": True, "target_w_ft2": 0.9, "baseline_w_ft2": 0.6})
    changes, skipped, written = fix.apply(c, [fan, lpd], str(tmp_path / "fixed"))
    assert not skipped and len(written) == 4 and len(changes) == 8
    out = Idf.from_file(written["B000"])
    assert float(out.find("Fan:VariableVolume", "VAV1 FAN").get(3)) == pytest.approx(1500.0)
    assert float(out.find("Lights", "L1").get(5)) == pytest.approx(15.0)
    assert "1000.0" in open(c.baselines[0].idf_path).read()         # the original is untouched
    assert fix.apply(c, [Finding("X", "t", PASS, "m")], str(tmp_path / "none")) == ([], [], {})


def test_guidance_attached_only_to_actionable_findings():
    f = [Finding("BASE-FAN", "t", FAIL, "m"), Finding("BASE-FAN", "t", PASS, "m"), Finding("CONS-TSTAT-CLG", "t", REVIEW, "m")]
    guidance.attach(f)
    assert set(f[0].data["where"]) == set(guidance.TOOLS) and "where" not in f[1].data and "where" in f[2].data


# ----------------------------------------------------------------------------- Excel writer and package
def test_xlsx_is_a_valid_minimal_workbook():
    buf = io.BytesIO()
    xlsx.write(buf, [xlsx.Sheet("A/B", [10]).title("T").header(["x"]).row(["<&>", ]).row([1.5]).row([("f", xlsx.FLAG)]),
                     xlsx.Sheet("a b").table([{"k": 1}])])
    z = zipfile.ZipFile(buf)
    assert {"[Content_Types].xml", "xl/workbook.xml", "xl/styles.xml", "xl/worksheets/sheet2.xml"} <= set(z.namelist())
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    assert "&lt;&amp;&gt;" in sheet and "<v>1.5</v>" in sheet and 's="2"' in sheet
    assert 'name="AB"' in z.read("xl/workbook.xml").decode()
    import xml.dom.minidom
    for n in z.namelist():
        xml.dom.minidom.parseString(z.read(n))


def test_package_figures(tmp_path):
    c = context(tmp_path, rates={"electricity": 0.10}, currency="USD")
    pkg = package.build(c, [Finding("BASE-X", "Title", FAIL, "msg")])
    row = next(r for r in pkg["energy"] if r["End use"] == "Interior Lighting")
    assert row["Baseline average (kWh)"] == pytest.approx(27777.8, abs=0.1) and row["Saving (%)"] == 20.0
    perf = {r["Figure"]: r for r in pkg["performance"]}
    # baseline 150 GJ, proposed 130 GJ at 0.10 per kWh
    assert perf["Baseline energy cost"]["Value"] == pytest.approx(150 * 277.7778 * 0.10, abs=0.01)
    assert perf["Energy cost saving"]["Value"] == pytest.approx(13.33, abs=0.01)
    assert pkg["flags"][0].startswith("1 review finding") and pkg["signoff"][0]["id"] == "F001"
    buf = io.BytesIO()
    package.to_xlsx(pkg, buf)
    names = zipfile.ZipFile(buf).read("xl/workbook.xml").decode()
    assert all(n in names for n in ("Performance", "Energy by end use", "Sign-off", "Calculator map"))
    assert "exportSignoff" in package.to_html(pkg) and json.dumps(pkg, default=str)


def test_package_pci_and_missing_cost(tmp_path):
    c = context(tmp_path / "a", edition="2019", rates={"electricity": 0.10}, bpf=0.6)
    perf = {r["Figure"]: r["Value"] for r in package.build(c, [])["performance"]}
    # PCI = 130/150; target = (50 + 0.6 x 100) / 150 (interior equipment is unregulated)
    assert perf["Performance Cost Index (PCI)"] == pytest.approx(0.8667, abs=1e-4)
    assert perf["PCI target"] == pytest.approx(0.7333, abs=1e-4)
    pkg = package.build(context(tmp_path / "b"), [])
    assert any("No energy cost" in f for f in pkg["flags"])


# ----------------------------------------------------------------------------- 2016 and 2019 tables against their text
def test_fixed_baseline_tables_as_compared_with_the_2016_and_2019_text():
    """The numbers below were read from the I-P text of both editions; this test is the record of that
    comparison. A change to a table has to change this test, which means going back to the text."""
    from enfilade.rulesets.tables import WWR_NOT_LISTED
    for edition in ("2016", "2019"):
        pack = get_pack(edition)
        lpd = pack.param("lpd_building")                                   # Table G3.8
        assert (lpd["hotel/motel"], lpd["hotel"], lpd["manufacturing facility"], lpd["office"], lpd["retail"],
                lpd["parking garage"], lpd["dining: family"]) == (1.09, 1.09, 1.17, 1.0, 1.5, 0.3, 1.6)
        env = pack.param("envelope")                                       # Tables G3.4-1 to G3.4-8, I-P x 5.678263
        assert [round(env["roof"][z] / 5.678263, 3) for z in range(9)] == [0.063] * 8 + [0.048]
        assert [round(env["wall"][z] / 5.678263, 3) for z in range(9)] == [0.124] * 5 + [0.084] * 2 + [0.064] * 2
        res = pack.param("envelope_residential")["wall"]
        assert [round(res[z] / 5.678263, 3) for z in range(9)] == [0.124] * 3 + [0.084] + [0.064] * 4 + [0.055]
        motor = pack.param("motor_efficiency")                             # Table G3.9.1
        assert len(motor) == 19 and (motor[1], motor[10], motor[25], motor[200]) == (82.5, 89.5, 92.4, 95.0)
        pump = pack.param("pump_w_per_gpm")                                # G3.1.3.5, G3.1.3.10, G3.1.3.11
        assert pump == {"chilled": 22.0, "condenser": 19.0, "hot": 19.0, "purchased_chilled": 16.0, "purchased_hot": 14.0}
        wwr = pack.param("wwr_by_type")                                    # Table G3.1.1-1
        assert len(wwr) == 15 and wwr["office (5,000 to 50,000 ft2)"] == 31.0 and wwr["warehouse (nonrefrigerated)"] == 6.0
        assert pack.param("skylight_cap_pct") == 3.0 and WWR_NOT_LISTED not in wwr
    assert get_pack("2010").param("pump_w_per_gpm")["purchased_hot"] == 14.0   # the exceptions are in 2010 too


def test_purchased_energy_loops_use_the_exception_values():
    assert systems._loop_kind(["DISTRICTHEATING"]) == "purchased_hot"
    assert systems._loop_kind(["DISTRICTCOOLING"]) == "purchased_chilled"
    assert systems._loop_kind(["BOILER:HOTWATER"]) == "hot" and systems._loop_kind(["CHILLER:ELECTRIC:EIR"]) == "chilled"


def test_residential_envelope_column_from_2016(tmp_path):
    u = lambda ip: f"{ip * 5.678263:.3f}"
    ok = envelope.check(context(tmp_path / "a", edition="2016", building_type="residential", climate_zone="4A",
                                roof_u=u(0.063), wall_u=u(0.064)))[0]
    assert ok.status == PASS and "residential column" in ok.clause
    # the nonresidential wall of zone 4 (0.124) is wrong for a residential building
    assert envelope.check(context(tmp_path / "b", edition="2016", building_type="residential", climate_zone="4A",
                                  roof_u=u(0.063), wall_u=u(0.124)))[0].status == FAIL
    assert envelope.check(context(tmp_path / "c", building_type="residential", climate_zone="4A"))[0].status == SKIPPED  # 2010


def test_baseline_window_ratio_from_the_building_type_table(tmp_path):
    kw = dict(edition="2016", proposed_wwr=55.0)
    office = "office (5,000 to 50,000 ft2)"
    def wwr(folder, baseline, **more):
        return [f for f in baseline_rules._wwr_findings(context(tmp_path / folder, wwr=baseline, **kw, **more)) if f.rule_id.startswith("BASE-WWR")]
    assert [f.status for f in wwr("a", 31.0)] == [REVIEW]                                   # type not given: cannot be judged
    assert [f.status for f in wwr("b", 31.0, wwr_building_type=office)] == [PASS]
    bad = wwr("c", 40.0, wwr_building_type=office)                                          # 40% is the rule for unlisted types
    assert [f.status for f in bad] == [FAIL] and "31%" in bad[0].message
    assert [f.status for f in wwr("d", 40.0, wwr_building_type="not listed in the table")] == [PASS]


def test_precheck_flags_different_energy_rates(tmp_path):
    """Dictated pain point: the tariff is set by hand in each model. G2.1 asks for the same rates in both."""
    base = "Timestep,4;\nRunPeriod,Year,1,1,,12,31;\nZone,A;\nUtilityCost:Tariff,T,Electricity:Facility,kWh;\n"
    first, second, third = (tmp_path / n for n in ("proposed.idf", "baseline.idf", "same.idf"))
    first.write_text(base + "UtilityCost:Charge:Simple,E,T,totalEnergy,Annual,EnergyCharges,3.1;\n")
    second.write_text(base + "UtilityCost:Charge:Simple,E,T,totalEnergy,Annual,EnergyCharges,2.8;\n")
    third.write_text(first.read_text())
    found = [f for f in precheck.check_set([first, second]) if f.rule_id == "PRE-SET"]
    assert len(found) == 1 and "G2.1" in found[0].clause and found[0].objects == ["UtilityCost:Charge:Simple"]
    assert "3.1" in found[0].evidence[0]["Only in this file"] and "2.8" in found[0].evidence[1]["Only in this file"]
    assert not [f for f in precheck.check_set([first, third]) if f.rule_id == "PRE-SET"]


def test_baseline_sizing_factors_g3122():
    """G3.1.2.2: 1.25 heating and 1.15 cooling in every baseline; a zone's own factor replaces the global one."""
    from types import SimpleNamespace
    from enfilade.idf import Idf
    from enfilade.rules import baseline as rb

    zone = "Sizing:Zone,Z1,SupplyAirTemperature,12.8,,SupplyAirTemperature,40,,0.008,0.008,DSOA,{h},{c};\n"

    def run(text):
        ctx = SimpleNamespace(baselines=[SimpleNamespace(label="Baseline 0°", idf=Idf(text))], clause=lambda t: t["2010"])
        return rb._sizing_factor_finding(ctx)

    assert run("Sizing:Parameters,1.25,1.15,6;\n" + zone.format(h="", c="")).status == "PASS"
    wrong = run("Sizing:Parameters,1.5,1.15,6;\n" + zone.format(h="", c=""))
    assert wrong.status == "REVIEW" and "G3.1.2.2" in wrong.clause and wrong.evidence[0]["Heating sizing factor"] == "1.50"
    assert run(zone.format(h="", c="")).status == "REVIEW"                      # no object: EnergyPlus sizes at 1.0
    assert run("Sizing:Parameters,1.25,1.15,6;\n" + zone.format(h="1.25", c="1.3")).status == "REVIEW"
    assert run("Sizing:Parameters,1,1,6;\n" + zone.format(h="1.25", c="1.15")).status == "PASS"
    assert rb._sizing_factor_finding(SimpleNamespace(baselines=[SimpleNamespace(label="b", idf=None)], clause=str)) is None


def test_public_assembly_hospital_rows_and_fan_power_of_later_systems():
    """Table G3.1.1-3 (2016, 2019) and Table G3.1.2.9, as read in the text and as openstudio-standards has them."""
    from enfilade.rules.baseline import expected_system as es
    from enfilade.rules.systems import baseline_fan_power as fp
    from enfilade.rulesets.tables import MOTOR_EFF_FIXED as M
    assert es("2016", "public_assembly", 2, 119999, "fossil")[0] == 3
    assert es("2016", "public_assembly", 2, 119999, "electric")[0] == 4
    assert es("2016", "public_assembly", 9, 120000, "fossil")[0] == 12
    assert es("2016", "public_assembly", 1, 500000, "electric")[0] == 13
    for heat in ("fossil", "electric"):                      # hospitals: System 5 or 7 in every climate zone
        assert es("2016", "hospital", 2, 20000, heat)[0] == 5
        assert es("2016", "hospital", 5, 150000, heat)[0] == 5
        assert es("2016", "hospital", 6, 20000, heat)[0] == 7
        assert es("2016", "hospital", 3, 150001, heat)[0] == 7
    assert fp(10000, 9, M)[0] == 3000 and fp(10000, 10, M)[0] == 3000            # 0.3 W/cfm
    assert abs(fp(10000, 12, M)[1] - 9.4) < 1e-9 and abs(fp(10000, 13, M)[1] - 9.4) < 1e-9
    assert abs(fp(10000, 11, M)[1] - 6.2) < 1e-9 and abs(fp(10000, 5, M)[1] - 13.0) < 1e-9
    w, bhp, motor, eff = fp(10000, 11, M)                                         # 6.2 bhp -> 7.5 hp motor, 89.5%
    assert (motor, eff) == (7.5, 89.5) and abs(w - 6.2 * 746 / 0.895) < 1e-6


def _fake_ctx(proposed_idf, baseline_idfs, fixed=False):
    from types import SimpleNamespace
    from enfilade.idf import Idf
    mk = lambda label, text: SimpleNamespace(label=label, idf=Idf(text), end_uses_gj=lambda: {})
    return SimpleNamespace(proposed=mk("Proposed", proposed_idf),
                           baselines=[mk(f"Baseline {i}", t) for i, t in enumerate(baseline_idfs)],
                           pack=SimpleNamespace(fixed_baseline=fixed))


def test_water_heating_fuel_same_in_2010_only():
    """Table G3.1 #11 (2010): the baseline water heater uses the proposed one's energy source."""
    from enfilade.rules import consistency as c
    wh = "WaterHeater:Mixed,WH,0.15,Sch,2,82,Cycle,11000,,,,{fuel},{eff};\n"
    same = c._water_heating_fuel(_fake_ctx(wh.format(fuel="electricity", eff=1), [wh.format(fuel="Electricity", eff=1)]))
    assert same.status == "PASS"
    diff = c._water_heating_fuel(_fake_ctx(wh.format(fuel="electricity", eff=1), [wh.format(fuel="NaturalGas", eff=0.8)]))
    assert diff.status == "FAIL" and "#11" in diff.clause and diff.evidence[0]["Baseline water heating energy"] == "natural gas"
    assert c._water_heating_fuel(_fake_ctx(wh.format(fuel="electricity", eff=1), [wh.format(fuel="NaturalGas", eff=0.8)], fixed=True)) is None
    assert c._water_heating_fuel(_fake_ctx("Zone,Z;\n", ["Zone,Z;\n"])) is None    # no water heater: nothing to say


def test_exterior_lighting_missing_from_one_model_is_raised_but_a_saving_is_not():
    from enfilade.rules import consistency as c
    el = "Exterior:Lights,Facade,Sch,{w},AstronomicalClock;\n"
    assert c._exterior_lighting(_fake_ctx(el.format(w=300), [el.format(w=445.5)])).status == "PASS"   # lower power: a saving
    zero = c._exterior_lighting(_fake_ctx(el.format(w=0), [el.format(w=445.5)]))
    assert zero.status == "REVIEW" and zero.evidence[0]["Proposed W"] == "0.0" and zero.objects == ["FACADE"]
    gone = c._exterior_lighting(_fake_ctx("Zone,Z;\n", [el.format(w=445.5)]))
    assert gone.status == "REVIEW" and gone.evidence[0]["Proposed W"] == "missing"
    assert c._exterior_lighting(_fake_ctx(el.format(w=300), ["Zone,Z;\n"])).status == "REVIEW"
    assert c._exterior_lighting(_fake_ctx("Zone,Z;\n", ["Zone,Z;\n"])) is None


def test_equipment_that_is_never_available():
    from enfilade import precheck
    from enfilade.idf import Idf
    base = ("Schedule:Compact,ALWAYS_OFF,Fraction,Through: 12/31,For: AllDays,Until: 24:00,0.0;\n"
            "Schedule:Compact,ALWAYS_ON,Fraction,Through: 12/31,For: AllDays,Until: 24:00,1.0;\n"
            "Schedule:Compact,NIGHT_OFF,Fraction,Through: 12/31,For: AllDays,Until: 7:00,0,Until: 24:00,1;\n"
            "Schedule:Constant,ZERO,Fraction,0;\n")
    coil = "Coil:Heating:Fuel,{n},{s},NaturalGas,0.8,Autosize,In,Out;\n"
    ids = lambda text: [f for f in precheck.check_idf(Idf(text), "p") if f.rule_id == "PRE-OFF"]
    assert not ids(base + coil.format(n="A", s="ALWAYS_ON") + coil.format(n="B", s="NIGHT_OFF"))
    hit = ids(base + coil.format(n="A", s="always_off") + "Fan:OnOff,F1,ZERO,0.6,600,Autosize,0.9,1,In,Out;\n")
    assert len(hit) == 1 and hit[0].status == "REVIEW" and "A" in hit[0].message and "F1" in hit[0].message


def test_baseline_economizer_by_climate_zone():
    """Table G3.1.2.6A (2010): none in 1A, 1B, 2A, 3A, 4A; an economizer elsewhere."""
    from types import SimpleNamespace
    from enfilade.idf import Idf
    from enfilade.rules import baseline as rb
    oa = "Controller:OutdoorAir,C1,Rel,Ret,Mix,Act,autosize,autosize,{t},ModulateFlow;\n"

    def run(cz, kind):
        ctx = SimpleNamespace(project=SimpleNamespace(climate_zone=cz), clause=lambda t: t["2010"], firm=lambda s: s,
                              baselines=[SimpleNamespace(label="Baseline 0°", idf=Idf(oa.format(t=kind)))])
        return rb._economizer_finding(ctx)

    assert run("1A", "NoEconomizer").status == "PASS" and run("5A", "DifferentialDryBulb").status == "PASS"
    hot = run("1A", "FixedDryBulb")
    assert hot.status == "FAIL" and "G3.1.2.6" in hot.clause and hot.objects == ["C1"]
    assert run("5A", "NoEconomizer").status == "REVIEW"          # exceptions exist, so not a FAIL
    assert run("4A", "DifferentialEnthalpy").status == "FAIL" and run("4B", "NoEconomizer").status == "REVIEW"
    assert run(None, "FixedDryBulb") is None and run("0A", "FixedDryBulb") is None
    assert rb._economizer_finding(SimpleNamespace(project=SimpleNamespace(climate_zone="5A"), baselines=[
        SimpleNamespace(label="b", idf=Idf("Zone,Z;\n"))])) is None


def test_baselines_identical_apart_from_orientation():
    from types import SimpleNamespace
    from enfilade.idf import Idf
    from enfilade.rules import baseline as rb
    text = ("Building,B,{north},City,0.04,0.4,FullExterior,25,6;\n"
            "Fan:OnOff,F1,On,0.6,{pa},autosize,0.9,1,In,Out;\n"
            "Lights,L1,Z1,Sch,Watts/Area,,{lpd},,0,0.7,0.2,1;\n"
            "Output:Variable,*,Zone Mean Air Temperature,{freq};\n")

    def run(*variants):
        bl = [SimpleNamespace(label=f"Baseline {i}", idf=Idf(text.format(**v))) for i, v in enumerate(variants)]
        return rb._baselines_alike(SimpleNamespace(baselines=bl, clause=lambda t: t["2010"]))

    a = dict(north=0, pa=600, lpd="9.6875", freq="hourly")
    # orientation, the fan pressure that follows sizing, and output requests may differ
    assert run(a, dict(a, north=90, pa=655.2, freq="timestep"), dict(a, north=180, lpd="9.68750")).status == "PASS"
    hit = run(a, dict(a, north=90, lpd="10.76"))
    assert hit.status == "REVIEW" and hit.objects == ["Lights “L1”"] and hit.evidence[0]["Other value"] == "10.76"
    assert "#5(a)" in hit.clause
    assert run(a) is None                                   # one baseline: nothing to compare
    missing = rb._baselines_alike(SimpleNamespace(clause=lambda t: t["2010"], baselines=[
        SimpleNamespace(label="b0", idf=Idf(text.format(**a))), SimpleNamespace(label="b1", idf=Idf(text.format(**a) + "Zone,Extra;\n"))]))
    assert missing.status == "REVIEW" and missing.evidence[0]["Field"] == "whole object"


def test_workbook_carries_a_picture_and_the_brand_module_is_whole():
    import io
    import zipfile
    from enfilade import brandmark, xlsx
    assert brandmark.LOCKUP_PNG[:8] == b"\x89PNG\r\n\x1a\n" and "<text" not in brandmark.LOCKUP_ON_LIGHT
    assert all("M4.0534 48.4A24 24" in s for s in (brandmark.MARK, brandmark.MARK_SMALL, brandmark.LOCKUP_ON_LIGHT))
    buf = io.BytesIO()
    xlsx.write(buf, [xlsx.Sheet("A").image(brandmark.LOCKUP_PNG, 264, 40).blank().title("t"), xlsx.Sheet("B").title("no picture")])
    z = zipfile.ZipFile(buf)
    names = set(z.namelist())
    assert {"xl/media/image1.png", "xl/drawings/drawing1.xml", "xl/worksheets/_rels/sheet1.xml.rels",
            "xl/drawings/_rels/drawing1.xml.rels"} <= names and "xl/drawings/drawing2.xml" not in names
    assert b'<drawing r:id="rId1"/>' in z.read("xl/worksheets/sheet1.xml") and b"<drawing" not in z.read("xl/worksheets/sheet2.xml")
    assert b'Extension="png"' in z.read("[Content_Types].xml") and z.read("xl/media/image1.png") == brandmark.LOCKUP_PNG
    import xml.dom.minidom
    for n in names:
        if n.endswith((".xml", ".rels")):
            xml.dom.minidom.parseString(z.read(n))


def test_source_parses_on_the_oldest_supported_python():
    """Newer Pythons accept f-strings that 3.9 to 3.11 reject; the program promises 3.9."""
    import ast
    from pathlib import Path
    import enfilade
    for path in Path(enfilade.__file__).parent.rglob("*.py"):
        src = path.read_text(encoding="utf-8")
        ast.parse(src, feature_version=(3, 9))
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.JoinedStr):
                for part in node.values:
                    if isinstance(part, ast.FormattedValue):
                        assert "\\" not in (ast.get_source_segment(src, part.value) or ""), f"{path.name}:{node.lineno}"
