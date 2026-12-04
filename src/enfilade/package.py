# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""The submittal package: the figures a LEED energy submittal needs, each with where it came from.

Built from the same runs the review uses. Every figure names its EnergyPlus source (report, table, row,
column), figures the tool could not cross-check are flagged, and the sign-off list lets a person accept
or reject each finding and figure with a reason. Output: one Excel workbook and one HTML page.

The package gives the values to enter in the rating system's own calculator; it does not reproduce
that calculator.
"""

from __future__ import annotations

import datetime as _dt
import html as _html
import json
from typing import Any, Dict, List, Optional, Tuple

from . import __version__, brandmark, xlsx
from .rules.base import FAIL, REVIEW, Context, Finding

KWH_PER_GJ = 277.7778
UNREGULATED = ("INTERIOR EQUIPMENT", "EXTERIOR EQUIPMENT", "REFRIGERATION")
ABUPS = "AnnualBuildingUtilityPerformanceSummary"
SRC_END_USE = f"{ABUPS} › End Uses"


def _title(s: str) -> str:
    return " ".join(w.capitalize() for w in s.split())


# ----------------------------------------------------------------------------- gather
def energy_rows(ctx: Context) -> Tuple[List[Dict[str, Any]], List[str]]:
    """One row per end use and energy type: each baseline run, the baseline average, the proposed model."""
    flags: List[str] = []
    baselines = ctx.complete_baselines()
    models = [ctx.proposed] + baselines
    uses = {m.label: m.end_uses_gj() for m in models}
    keys: List[Tuple[str, str]] = []
    for u in uses.values():
        for end_use, fuels in u.items():
            if end_use == "TOTAL END USES":
                continue
            for fuel, gj in fuels.items():
                if abs(gj) > 1e-9 and (end_use, fuel) not in keys:
                    keys.append((end_use, fuel))
    rows = []
    for end_use, fuel in keys:
        row: Dict[str, Any] = {"End use": _title(end_use), "Energy type": fuel,
                               "Unregulated": "yes" if end_use in UNREGULATED else "no"}
        vals = []
        for b in baselines:
            v = uses[b.label].get(end_use, {}).get(fuel, 0.0) * KWH_PER_GJ
            row[f"{b.label} (kWh)"] = round(v, 1)
            vals.append(v)
        base = sum(vals) / len(vals) if vals else 0.0
        prop = uses[ctx.proposed.label].get(end_use, {}).get(fuel, 0.0) * KWH_PER_GJ
        row["Baseline average (kWh)"] = round(base, 1)
        row["Proposed (kWh)"] = round(prop, 1)
        row["Saving (kWh)"] = round(base - prop, 1)
        row["Saving (%)"] = round(100 * (base - prop) / base, 1) if base else ""
        row["EnergyPlus source"] = f"{SRC_END_USE} › row “{_title(end_use)}”, column “{fuel}” (GJ × 277.78)"
        rows.append(row)
    for m in models:
        total = uses[m.label].get("TOTAL END USES", {})
        for fuel, gj in total.items():
            s = sum(f.get(fuel, 0.0) for k, f in uses[m.label].items() if k != "TOTAL END USES")
            if abs(gj) > 1e-6 and abs(s / gj - 1) > 0.005:
                flags.append(f"{m.label}: end uses for {fuel} add up to {s:,.1f} GJ but the report total is "
                             f"{gj:,.1f} GJ.")
    return rows, flags


def _tariff_cost(model) -> Dict[str, float]:
    """Annual cost by energy type from EnergyPlus's own tariff calculation, when the model has tariffs."""
    from .sqlout import to_float
    t = model.sql.tabular("Economics Results Summary Report", "Annual Cost")
    out = {}
    for row, cols in t.items():
        if row.strip().lower() == "cost":
            for col, (val, _) in cols.items():
                v = to_float(val)
                if v is not None and col.strip().lower() != "total":
                    out[col.strip().lower()] = v
    return out


def performance(ctx: Context, rows: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[str], Dict[str, Any]]:
    """Totals, cost, and the improvement figure of the edition (percentage saving, or Performance Cost
    Index against its target)."""
    flags: List[str] = []
    pj = ctx.project
    cur = pj.currency or "cost units"
    fuels = list(dict.fromkeys(r["Energy type"] for r in rows))
    base_kwh = {f: sum(r["Baseline average (kWh)"] for r in rows if r["Energy type"] == f) for f in fuels}
    prop_kwh = {f: sum(r["Proposed (kWh)"] for r in rows if r["Energy type"] == f) for f in fuels}
    unreg_kwh = {f: sum(r["Baseline average (kWh)"] for r in rows
                        if r["Energy type"] == f and r["Unregulated"] == "yes") for f in fuels}
    out: List[Dict[str, Any]] = []

    def add(item, value, unit, source, flag=False):
        out.append({"Figure": item, "Value": value, "Unit": unit, "How it was obtained": source,
                    "Check": "CONFIRM" if flag else "ok"})

    bt, pt = sum(base_kwh.values()), sum(prop_kwh.values())
    add("Baseline site energy (average of the baseline runs)", round(bt, 0), "kWh", f"Sum of {SRC_END_USE}")
    add("Proposed site energy", round(pt, 0), "kWh", f"Sum of {SRC_END_USE}")
    if bt:
        add("Site energy saving", round(100 * (bt - pt) / bt, 2), "%", "(baseline − proposed) ÷ baseline")
    basis, base_cost, prop_cost, unreg_cost = "", None, None, None
    rates = {k.lower(): v for k, v in (pj.rates or {}).items()}
    if rates:
        missing = [f for f in fuels if f.lower() not in rates and (base_kwh[f] or prop_kwh[f])]
        if missing:
            flags.append("No rate given for " + ", ".join(missing) + "; cost figures leave it out.")
        base_cost = sum(base_kwh[f] * rates.get(f.lower(), 0.0) for f in fuels)
        prop_cost = sum(prop_kwh[f] * rates.get(f.lower(), 0.0) for f in fuels)
        unreg_cost = sum(unreg_kwh[f] * rates.get(f.lower(), 0.0) for f in fuels)
        basis = "flat rates from the project file: " + ", ".join(f"{k} {v:g} {cur}/kWh" for k, v in rates.items())
    else:
        tb = [_tariff_cost(b) for b in ctx.complete_baselines()]
        tp = _tariff_cost(ctx.proposed)
        if tp and tb and all(tb):
            base_cost = sum(sum(t.values()) for t in tb) / len(tb)
            prop_cost = sum(tp.values())
            basis = "EnergyPlus tariff calculation (Economics Results Summary Report › Annual Cost)"
            flags.append("Costs come from the tariffs in the models; the unregulated share was split by energy, "
                         "not by tariff.")
            unreg_cost = base_cost * (sum(unreg_kwh.values()) / bt) if bt else None
    summary: Dict[str, Any] = {"basis": basis, "baseline_cost": base_cost, "proposed_cost": prop_cost}
    if base_cost is None:
        flags.append("No energy cost: give rates in the project file ([rates] electricity = …, per kWh) or model "
                     "the tariffs in EnergyPlus. The rating system's result is on cost, not site energy.")
        add("Energy cost", "", cur, "Not available — see the flag above", True)
        return out, flags, summary
    add("Baseline energy cost", round(base_cost, 2), cur, basis)
    add("Proposed energy cost", round(prop_cost, 2), cur, basis)
    if ctx.pack.param("improvement_metric") == "pci":
        pci = prop_cost / base_cost if base_cost else None
        add("Performance Cost Index (PCI)", round(pci, 4) if pci is not None else "", "–",
            "proposed cost ÷ baseline cost")
        bbuec, bbrec = unreg_cost or 0.0, base_cost - (unreg_cost or 0.0)
        add("Baseline unregulated energy cost", round(bbuec, 2), cur,
            "Interior equipment, exterior equipment and refrigeration end uses of the baseline; move other "
            "unregulated loads here if the project has them", True)
        add("Baseline regulated energy cost", round(bbrec, 2), cur, "baseline cost − unregulated cost", True)
        if pj.bpf:
            pcit = (bbuec + pj.bpf * bbrec) / base_cost
            add("Building performance factor", pj.bpf, "–", "Project file (from the rating system's table for the "
                "building type and climate zone)", True)
            add("PCI target", round(pcit, 4), "–", "(unregulated + factor × regulated) ÷ baseline cost")
            add("Improvement beyond the target", round(100 * (pcit - pci) / pcit, 2), "%", "(target − PCI) ÷ target")
            summary.update(pci=pci, pci_target=pcit)
        else:
            flags.append("No building performance factor (bpf) in the project file, so the PCI target was not "
                         "calculated.")
            add("PCI target", "", "–", "Needs bpf in the project file", True)
    else:
        saving = 100 * (base_cost - prop_cost) / base_cost if base_cost else None
        add("Energy cost saving", round(saving, 2) if saving is not None else "", "%",
            "(baseline cost − proposed cost) ÷ baseline cost")
        summary.update(saving_pct=saving)
    return out, flags, summary


def unmet_rows(ctx: Context) -> List[Dict[str, Any]]:
    from .sqlout import to_float
    rows = []
    for m in [ctx.proposed] + ctx.complete_baselines():
        t = m.sql.tabular("SystemSummary", "Time Setpoint Not Met")
        fac = next((c for r, c in t.items() if r.strip().lower() == "facility"), {})
        c = {k.strip().lower(): to_float(v[0]) for k, v in fac.items()}
        h, k = c.get("during occupied heating"), c.get("during occupied cooling")
        rows.append({"Model": m.label, "Occupied heating not met (h)": h, "Occupied cooling not met (h)": k,
                     "Sum (h)": (h or 0) + (k or 0) if h is not None or k is not None else "",
                     "EnergyPlus source": "SystemSummary › Time Setpoint Not Met › row “Facility”"})
    return rows


def health_rows(ctx: Context) -> List[Dict[str, Any]]:
    rows = []
    for m in ctx.models:
        e = m.err
        rows.append({"Model": m.label, "Completed": "yes" if m.completed else "NO",
                     "Hours simulated": m.hours_simulated() or "",
                     "Warnings": e.warnings_total if e and e.warnings_total is not None else "",
                     "Severe errors": e.severe_total if e and e.severe_total is not None else "",
                     "EnergyPlus version": (m.sql.version() if m.sql else "") or "",
                     "Weather file": m.weather(), "Source": "eplusout.err summary line; "
                     "InputVerificationandResultsSummary › General"})
    return rows


def input_tables(ctx: Context) -> Dict[str, List[Dict[str, Any]]]:
    """Modeling inputs as EnergyPlus reports them, with an empty source column for the modeler (or a
    drawing-reading step) to fill: this is the skeleton of the modeling narrative."""
    from .rules.envelope import surface_classes
    from .rules.lighting import building_lpd
    from .rules.systems import _fan_rows, pump_assessment
    from .sqlout import to_float
    SRC = "Source (drawing, schedule, document)"
    models = [ctx.proposed] + ctx.complete_baselines()[:1]
    general, envelope, lighting, fans, pumps, glazing = [], [], [], [], [], []
    for m in models:
        g = m.general()
        lpd, watts, area = building_lpd(m)
        wwr = m.sql.tab_float("InputVerificationandResultsSummary", "Window-Wall Ratio",
                              "Gross Window-Wall Ratio", "Total")
        general.append({"Model": m.label, "Total floor area (m²)": m.total_area(),
                        "Conditioned floor area (m²)": m.conditioned_area(),
                        "Gross window-wall ratio (%)": wwr, "North axis (°)": g.get("North Axis Angle", ""),
                        "Zones": len(m.sql.zones()), "Lighting power density (W/m²)": round(lpd, 2) if lpd else "",
                        SRC: ("", xlsx.INPUT)})
        for cls, groups in surface_classes(m).items():
            for x in sorted(groups, key=lambda x: -x["area"]):
                envelope.append({"Model": m.label, "Surface class": cls, "Construction": x["construction"],
                                 "Area (m²)": round(x["area"], 1), "U with films (W/m²·K)": round(x["u"], 3),
                                 "EnergyPlus source": "EnvelopeSummary › Opaque Exterior", SRC: ("", xlsx.INPUT)})
        agg: Dict[str, Dict[str, float]] = {}
        for cols in m.sql.tabular("EnvelopeSummary", "Exterior Fenestration").values():
            c = {k.strip().lower(): v[0] for k, v in cols.items()}
            a, u, s = (to_float(c.get(k)) for k in ("area of multiplied openings", "glass u-factor", "glass shgc"))
            if not a or not c.get("construction"):
                continue
            d = agg.setdefault(c["construction"], {"a": 0.0, "u": u or 0.0, "s": s or 0.0})
            d["a"] += a
        for cons, d in agg.items():
            glazing.append({"Model": m.label, "Construction": cons, "Area (m²)": round(d["a"], 1),
                            "Glass U (W/m²·K)": d["u"], "Glass SHGC": d["s"],
                            "EnergyPlus source": "EnvelopeSummary › Exterior Fenestration", SRC: ("", xlsx.INPUT)})
        mult = {z.name.upper(): z.multiplier for z in m.sql.zones()}
        for name, cols in m.sql.tabular("LightingSummary", "Interior Lighting").items():
            c = {k.strip().lower(): v[0] for k, v in cols.items()}
            if "total" in name.lower() or not c.get("zone name"):
                continue
            lighting.append({"Model": m.label, "Lights object": name.strip(), "Zone": c.get("zone name"),
                             "Zone multiplier": mult.get((c.get("zone name") or "").upper(), 1),
                             "W/m²": to_float(c.get("lighting power density")),
                             "Area (m²)": to_float(c.get("space area", c.get("zone area"))),
                             "Power (W)": to_float(c.get("total power")), "Schedule": c.get("schedule name", ""),
                             "EnergyPlus source": "LightingSummary › Interior Lighting", SRC: ("", xlsx.INPUT)})
        for f in _fan_rows(m):
            fans.append({"Model": m.label, "Fan": f["name"], "Type": f["type"], "Air loop": f["loop"],
                         "Max airflow (m³/s)": round(f["m3s"], 3), "Rated power (W)": round(f["watts"], 1),
                         "W per L/s": round(f["watts"] / (f["m3s"] * 1000), 3) if f["m3s"] else "",
                         "EnergyPlus source": "EquipmentSummary › Fans", SRC: ("", xlsx.INPUT)})
        for p in pump_assessment(m):
            pumps.append({"Model": m.label, "Loop": p["loop"], "Kind": p["kind"], "Pumps": ", ".join(p["pumps"]),
                          "Design flow (gpm)": round(p["gpm"], 1), "Pump power (W)": round(p["watts"], 1),
                          "W/gpm": round(p["w_per_gpm"], 2), "EnergyPlus source": "EquipmentSummary › Pumps; "
                          "ComponentSizes", SRC: ("", xlsx.INPUT)})
    return {"General": general, "Opaque envelope": envelope, "Fenestration": glazing, "Lighting": lighting,
            "Fans": fans, "Pumps": pumps}


CALCULATOR_MAP = [
    # (calculator tab, what it asks for, package sheet that holds the values)
    ("General Information", "Building areas, climate zone, standard edition, simulation program and weather file",
     "Inputs – General; Simulation health"),
    ("Opaque Assemblies", "Baseline and proposed roof, wall and floor assemblies with U-factors", "Inputs – Opaque envelope"),
    ("Shading and Fenestration", "Window areas by orientation, U-factor and SHGC", "Inputs – Fenestration; Inputs – General"),
    ("Lighting", "Interior lighting power by space or building, baseline and proposed", "Inputs – Lighting"),
    ("Process Loads", "Receptacle and process energy, identical in both models", "Energy by end use (unregulated rows)"),
    ("Air-Side HVAC", "System types, fan power and airflow, baseline and proposed", "Inputs – Fans; review findings BASE-SYSTEM, BASE-FAN"),
    ("Water-Side HVAC", "Plant equipment and pump power", "Inputs – Pumps; review finding BASE-PUMP"),
    ("Performance_Outputs_1", "Energy by end use and energy type for each baseline orientation and the proposed model; "
                              "unmet load hours; energy rates and cost", "Energy by end use; Performance; Unmet hours"),
]


# ----------------------------------------------------------------------------- build
def build(ctx: Context, findings: List[Finding]) -> Dict[str, Any]:
    ready = ctx.pair_ready
    pkg: Dict[str, Any] = {
        "enfilade": __version__, "created": _dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "project": ctx.project.name, "edition": ctx.pack.title, "leed": ctx.pack.leed,
        "pack_verified": ctx.pack.verified, "flags": [], "ready": ready,
        "findings": [f.to_dict() for f in findings],
    }
    if not ready:
        pkg["flags"].append("The proposed model and at least one baseline run must have completed; only the "
                            "review findings are included.")
        pkg.update(energy=[], performance=[], unmet=[], health=health_rows(ctx), inputs={}, summary={})
    else:
        energy, f1 = energy_rows(ctx)
        perf, f2, summary = performance(ctx, energy)
        pkg.update(energy=energy, performance=perf, unmet=unmet_rows(ctx), health=health_rows(ctx),
                   inputs=input_tables(ctx), summary=summary)
        pkg["flags"].extend(f1 + f2)
        n = len(ctx.complete_baselines())
        if n != 4 and not ctx.project.rotation_exception:
            pkg["flags"].append(f"The baseline average uses {n} run{'s' if n != 1 else ''}, not the four "
                                f"orientations.")
    fails = [f for f in findings if f.status == FAIL]
    if fails:
        pkg["flags"].insert(0, f"{len(fails)} review finding{'s' if len(fails) != 1 else ''} at FAIL: the figures "
                               f"below describe models that a reviewer would send back. Fix those first.")
    if not ctx.pack.verified:
        pkg["flags"].append(f"The {ctx.pack.edition} rule pack's tables are pending a check against the edition's "
                            f"text; table-based findings are reported as REVIEW.")
    items = []
    for i, f in enumerate(findings):
        if f.status in (FAIL, REVIEW):
            items.append({"id": f"F{i + 1:03d}", "kind": "finding", "ref": f.rule_id,
                          "what": f"[{f.status}] {f.title}" + (f" — {f.model}" if f.model else ""),
                          "detail": f.message, "needs_attention": True})
    for i, r in enumerate(pkg["performance"]):
        items.append({"id": f"P{i + 1:03d}", "kind": "figure", "ref": "Performance", "what": r["Figure"],
                      "detail": f"{r['Value']} {r['Unit']} — {r['How it was obtained']}",
                      "needs_attention": r["Check"] != "ok"})
    for i, text in enumerate(pkg["flags"]):
        items.append({"id": f"X{i + 1:03d}", "kind": "flag", "ref": "Package", "what": text, "detail": "",
                      "needs_attention": True})
    pkg["signoff"] = [dict(it, decision="", reason="", by="", date="") for it in items]
    return pkg


def to_xlsx(pkg: Dict[str, Any], path_or_file) -> None:
    S = xlsx.Sheet
    sheets = []
    s = S("Read me", [110]).image(brandmark.LOCKUP_PNG, *brandmark.LOCKUP_PNG_SIZE).blank().blank().blank()
    s.title(f"{pkg['project']} — submittal package")
    s.note(f"{pkg['edition']} ({pkg['leed']}) · enfilade {pkg['enfilade']} · {pkg['created']}")
    s.blank().note("What this is: the figures an energy submittal needs, each with its EnergyPlus source. Enter them "
                   "in the rating system's calculator; this workbook does not replace it.")
    s.note("Red cells: the tool could not confirm the figure, or a person has to decide. Yellow cells: for you to "
           "fill in (drawing or document each input came from; sign-off decisions).")
    s.blank().header(["Needs attention"])
    for f in pkg["flags"] or ["Nothing flagged."]:
        s.row([f], xlsx.FLAG if pkg["flags"] else xlsx.PLAIN)
    sheets.append(s)
    if pkg["performance"]:
        s = S("Performance", [48, 16, 12, 70, 10]).title("Performance summary")
        s.header(["Figure", "Value", "Unit", "How it was obtained", "Check"])
        for r in pkg["performance"]:
            st = xlsx.FLAG if r["Check"] != "ok" else xlsx.PLAIN
            s.row([r["Figure"], r["Value"], r["Unit"], r["How it was obtained"], r["Check"]], st)
        sheets.append(s)
    if pkg["energy"]:
        sheets.append(S("Energy by end use", [22, 16, 12] + [16] * 9 + [70]).title(
            "Annual energy by end use and energy type").table(pkg["energy"]))
    if pkg["unmet"]:
        sheets.append(S("Unmet hours", [18, 24, 24, 12, 60]).title("Unmet load hours").note(
            "EnergyPlus adds heating and cooling; the review finding UMLH-300 gives the any-zone figure the "
            "standard defines.").table(pkg["unmet"]))
    sheets.append(S("Simulation health", [18, 10, 14, 10, 12, 16, 46, 50]).title("Simulation health").table(pkg["health"]))
    for name, rows in pkg["inputs"].items():
        if rows:
            sheets.append(S(f"Inputs – {name}", [18, 26, 26, 14, 14, 14, 14, 26, 40, 40]).title(
                f"Modeling inputs: {name.lower()}").note(
                "As EnergyPlus reports them. Fill the yellow column with where each value comes from.").table(rows))
    s = S("Calculator map", [26, 70, 60]).title("Where these figures go in the LEED v4 Minimum Energy Performance "
                                                "Calculator")
    s.note("Tab names are those of the calculator workbook; cell positions differ between calculator versions, so "
           "match by table title.")
    s.header(["Calculator tab", "What it asks for", "Sheet in this workbook"])
    for row in CALCULATOR_MAP:
        s.row(list(row))
    sheets.append(s)
    s = S("Review findings", [8, 18, 34, 16, 90, 60, 70]).title("Review findings")
    s.header(["Status", "Rule", "Title", "Model", "Finding", "Based on", "What to do"])
    for f in sorted(pkg["findings"], key=lambda f: {"FAIL": 0, "REVIEW": 1}.get(f["status"], 2)):
        st = xlsx.FLAG if f["status"] == "FAIL" else xlsx.PLAIN
        s.row([f["status"], f["rule_id"], f["title"], f["model"], f["message"], f["clause"],
               "\n".join(f["fixes"])], st)
    sheets.append(s)
    s = S("Sign-off", [8, 10, 16, 60, 70, 16, 40, 16, 12]).title("Sign-off record")
    s.note("Decision: accept, or not adopted with a reason. Items the tool is unsure of are red; the rest need "
           "only a glance.")
    s.header(["ID", "Kind", "Reference", "Item", "Detail", "Decision", "Reason", "By", "Date"])
    for it in sorted(pkg["signoff"], key=lambda it: not it["needs_attention"]):
        st = xlsx.FLAG if it["needs_attention"] else xlsx.PLAIN
        s.row([(it["id"], st), (it["kind"], st), (it["ref"], st), (it["what"], st), (it["detail"], st),
               ("", xlsx.INPUT), ("", xlsx.INPUT), ("", xlsx.INPUT), ("", xlsx.INPUT)])
    sheets.append(s)
    xlsx.write(path_or_file, sheets)


# ----------------------------------------------------------------------------- HTML
_CSS = """body{margin:0;font:15px/1.55 -apple-system,"Segoe UI",Roboto,"Noto Sans TC",Arial,sans-serif;color:#101828;background:#f6f7f9}
main{max-width:1180px;margin:0 auto;padding:28px 22px 60px}h1{font-size:25px;margin:0 0 4px}h2{font-size:18px;margin:30px 0 10px;border-bottom:1px solid #e4e7ec;padding-bottom:6px}
.sub{color:#475467;margin:0 0 16px}table{border-collapse:collapse;width:100%;background:#fff;font-size:13px}th,td{border-bottom:1px solid #e4e7ec;padding:5px 8px;text-align:left;vertical-align:top}
th{background:#f9fafb;color:#475467}tr.flag td{background:#fef3f2}.flags{background:#fffaeb;border:1px solid #fedf89;border-radius:10px;padding:10px 14px 10px 30px}
.ok{background:#ecfdf3;border:1px solid #abefc6;border-radius:10px;padding:10px 14px}details{background:#fff;border:1px solid #e4e7ec;border-radius:10px;padding:8px 12px;margin:8px 0}
summary{cursor:pointer;font-weight:600}select,input{font:inherit;padding:2px 4px;max-width:100%}input.reason{width:100%}button{font:inherit;padding:8px 14px;border-radius:8px;border:1px solid #1d4ed8;background:#1d4ed8;color:#fff;cursor:pointer}
.scroll{overflow-x:auto}.made{margin:0 0 22px}.made svg{height:22px;width:auto;display:block}"""

_JS = """function exportSignoff(){var rows=[].slice.call(document.querySelectorAll('tr[data-id]')).map(function(tr){
return {id:tr.dataset.id,kind:tr.dataset.kind,ref:tr.dataset.ref,what:tr.dataset.what,decision:tr.querySelector('select').value,
reason:tr.querySelector('input.reason').value}});var who=document.getElementById('who').value;
var missing=rows.filter(function(r){return r.decision==='not adopted'&&!r.reason});
if(missing.length){document.getElementById('msg').textContent=missing.length+' item(s) marked not adopted need a reason.';return}
var blob=new Blob([JSON.stringify({project:PKG.project,edition:PKG.edition,enfilade:PKG.enfilade,package_created:PKG.created,
signed_by:who,signed_on:new Date().toISOString().slice(0,10),items:rows},null,1)],{type:'application/json'});
var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='enfilade-signoff.json';a.click();
document.getElementById('msg').textContent='Saved enfilade-signoff.json';}
function acceptRest(){[].slice.call(document.querySelectorAll('tr[data-id]:not(.flag) select')).forEach(function(s){if(!s.value)s.value='accept'})}"""


def _e(x) -> str:
    if isinstance(x, tuple):
        x = x[0]
    return _html.escape("" if x is None else str(x))


def _tbl(rows: List[Dict[str, Any]], flag=lambda r: False) -> str:
    if not rows:
        return "<p class='sub'>No data.</p>"
    cols = list(dict.fromkeys(k for r in rows for k in r))
    head = "".join(f"<th>{_e(c)}</th>" for c in cols)
    body = "".join(f"<tr{' class=flag' if flag(r) else ''}>" + "".join(f"<td>{_e(r.get(c, ''))}</td>" for c in cols)
                   + "</tr>" for r in rows)
    return f"<div class='scroll'><table><tr>{head}</tr>{body}</table></div>"


def to_html(pkg: Dict[str, Any]) -> str:
    o = [f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,"
         f"initial-scale=1'><title>{_e(pkg['project'])} — submittal package</title><style>{_CSS}</style></head><body><main>"
         f"<div class='made' title='Drafted with enfilade'>{brandmark.LOCKUP_ON_LIGHT}</div>"
         f"<h1>{_e(pkg['project'])}</h1><p class='sub'>Submittal package · {_e(pkg['edition'])} ({_e(pkg['leed'])}) · "
         f"enfilade {_e(pkg['enfilade'])} · {_e(pkg['created'])}</p>"]
    if pkg["flags"]:
        o.append("<h2>Needs attention</h2><ul class='flags'>" + "".join(f"<li>{_e(f)}</li>" for f in pkg["flags"]) + "</ul>")
    else:
        o.append("<p class='ok'>Nothing flagged. Glance through the sign-off list and export the record.</p>")
    if pkg["performance"]:
        o.append("<h2>Performance</h2>" + _tbl(pkg["performance"], lambda r: r["Check"] != "ok"))
    o.append("<h2>Sign-off</h2><p class='sub'>Red rows need a decision. “Accept the rest” fills in the others.</p>"
             "<div class='scroll'><table><tr><th>ID</th><th>Item</th><th>Detail</th><th>Decision</th><th>Reason</th></tr>")
    for it in sorted(pkg["signoff"], key=lambda it: not it["needs_attention"]):
        o.append(f"<tr data-id='{_e(it['id'])}' data-kind='{_e(it['kind'])}' data-ref='{_e(it['ref'])}' "
                 f"data-what='{_e(it['what'])}'{' class=flag' if it['needs_attention'] else ''}><td>{_e(it['id'])}</td>"
                 f"<td>{_e(it['what'])}</td><td>{_e(it['detail'][:400])}</td><td><select><option value=''>—</option>"
                 f"<option>accept</option><option>not adopted</option></select></td>"
                 f"<td><input class='reason' placeholder='required when not adopted'></td></tr>")
    o.append("</table></div><p><input id='who' placeholder='Your name'> <button onclick='acceptRest()'>Accept the rest"
             "</button> <button onclick='exportSignoff()'>Export sign-off (JSON)</button> <span id='msg'></span></p>")
    for title, key in (("Energy by end use", "energy"), ("Unmet load hours", "unmet"), ("Simulation health", "health")):
        if pkg.get(key):
            o.append(f"<details><summary>{title}</summary>{_tbl(pkg[key])}</details>")
    for name, rows in pkg["inputs"].items():
        if rows:
            o.append(f"<details><summary>Modeling inputs: {_e(name.lower())}</summary>{_tbl(rows)}</details>")
    o.append("<details><summary>Where the figures go in the LEED calculator</summary>" + _tbl(
        [{"Calculator tab": a, "What it asks for": b, "Section of this package": c} for a, b, c in CALCULATOR_MAP])
        + "</details>")
    slim = {k: pkg[k] for k in ("project", "edition", "enfilade", "created")}
    o.append(f"<script>var PKG={json.dumps(slim)};{_JS}</script></main></body></html>")
    return "".join(o)
