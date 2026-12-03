# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Baseline HVAC system power: fan power and pump power.

Both follow formulas in Appendix G, so a baseline has one right answer once the design airflow or water
flow is known. The numbers and section labels come from the rule pack.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from ..model import ModelRun
from ..sqlout import to_float, to_si
from ..topology import plant_loops, zone_services
from .base import FAIL, PASS, REVIEW, SKIPPED, Context, Finding

CFM_PER_M3S = 2118.88
GPM_PER_M3S = 15850.32
FAN_TOL = 0.05      # modeled fan power within 5% of the formula counts as equal
PUMP_TOL = 0.10


# ----------------------------------------------------------------------------- fans
def baseline_fan_power(cfm: float, system: int, motor_table: Dict[float, float], a_bhp: float = 0.0
                       ) -> Tuple[float, float, float, float]:
    """(watts, brake horsepower, motor size hp, motor efficiency %) for a baseline supply airflow.

    Systems 1 and 2, and the supply fan of Systems 9 and 10: 0.3 W per cfm. Brake horsepower for the others
    (Table G3.1.2.9): 0.00094 x cfm + A for constant-volume Systems 3, 4, 12 and 13; 0.0013 x cfm + A for
    variable-volume Systems 5 to 8; 0.00062 x cfm + A for System 11. Watts = bhp x 746 / motor efficiency,
    with the efficiency of the next motor size above the brake horsepower. A is the pressure-drop adjustment
    (0 when none is claimed).

    Systems 11 to 13 exist from the 2016 edition. The 2016 table heads its constant-volume column "Systems 3
    to 4" while the formula above it names Systems 12 and 13 as well; the 2019 table names all four. The
    non-mechanical cooling fan of Systems 9 and 10 (0.054 W per cfm) is not handled here."""
    if system in (1, 2, 9, 10):
        return 0.3 * cfm, 0.0, 0.0, 0.0
    k = 0.00094 if system in (3, 4, 12, 13) else 0.00062 if system == 11 else 0.0013
    bhp = k * cfm + a_bhp
    sizes = sorted(motor_table)
    motor = next((s for s in sizes if s > bhp), sizes[-1])
    eff = motor_table[motor]
    return bhp * 746.0 / (eff / 100.0), bhp, motor, eff


def _fan_rows(model: ModelRun) -> List[Dict]:
    out = []
    table = model.sql.tabular("EquipmentSummary", "Fans")
    for name, cols in table.items():
        c = {k.strip().lower(): v for k, v in cols.items()}

        def num(*keys: str, expect: str) -> Optional[float]:
            for k in keys:
                if k in c:
                    v, si = to_si(to_float(c[k][0]), c[k][1] or expect)
                    if v is not None and (si or expect).lower() == expect.lower():
                        return v
            return None

        watts = num("rated electricity rate", "rated electric power", expect="W")
        flow = num("max air flow rate", expect="m3/s")
        if not name.strip() or name.strip().lower() == "none" or watts is None or flow is None:
            continue
        loop = (c.get("airloop name", ("", ""))[0] or "").strip()
        out.append({"name": name.strip(), "type": (c.get("type", ("", ""))[0] or "").strip(),
                    "watts": watts, "m3s": flow, "loop": "" if loop.upper() in ("N/A", "NONE") else loop,
                    "has_loop_column": "airloop name" in c})
    return out


def loop_systems(model: ModelRun) -> Dict[str, int]:
    """Upper-case air loop name -> baseline system number (only loops recognised as a baseline system)."""
    from .baseline import classify_systems
    zone_system: Dict[str, int] = {}
    for key, (zones, _, _) in classify_systems(model).items():
        if isinstance(key, int):
            for z in zones:
                zone_system[z.upper()] = key
    out: Dict[str, int] = {}
    for zone, svc in zone_services(model.sql).items():
        for loop in svc.air_loops:
            if zone.upper() in zone_system:
                out.setdefault(loop.upper(), zone_system[zone.upper()])
    return out


def fan_assessment(model: ModelRun, motor_table: Dict[float, float]) -> List[Dict]:
    """One entry per baseline air loop (or packaged terminal unit fan): modeled and formula fan power."""
    fans = _fan_rows(model)
    if not fans or not any(f["has_loop_column"] for f in fans):
        return []
    systems = loop_systems(model)
    out: List[Dict] = []
    by_loop: Dict[str, List[Dict]] = {}
    for f in fans:
        if f["loop"]:
            by_loop.setdefault(f["loop"].upper(), []).append(f)
    for loop, members in sorted(by_loop.items()):
        system = systems.get(loop)
        if system is None or system not in (3, 4, 5, 6, 7, 8):
            continue
        cfm = max(m["m3s"] for m in members) * CFM_PER_M3S
        modeled = sum(m["watts"] for m in members)
        if cfm <= 0:
            continue
        target, bhp, motor, eff = baseline_fan_power(cfm, system, motor_table)
        out.append({"loop": loop, "system": system, "cfm": cfm, "modeled_w": modeled, "target_w": target,
                    "bhp": bhp, "motor_hp": motor, "motor_eff": eff, "ratio": modeled / target,
                    "fans": [m["name"] for m in members]})
    from .baseline import modeled_systems
    packaged = {n for n in modeled_systems(model) if n in (1, 2)}
    if packaged:
        system = min(packaged)
        for f in fans:
            if f["loop"] or "EXHAUST" in f["type"].upper() or f["m3s"] <= 0:
                continue
            cfm = f["m3s"] * CFM_PER_M3S
            out.append({"loop": f["name"], "system": system, "cfm": cfm, "modeled_w": f["watts"],
                        "target_w": 0.3 * cfm, "bhp": 0.0, "motor_hp": 0.0, "motor_eff": 0.0,
                        "ratio": f["watts"] / (0.3 * cfm), "fans": [f["name"]]})
    return out


def _fan_finding(ctx: Context) -> Optional[Finding]:
    section = ctx.pack.param("fan_section", "G3.1.2.9")
    clause = (f"{ctx.pack.title} {section} — baseline system fan power follows from the design supply airflow "
              f"(0.3 W/cfm for Systems 1–2; brake horsepower formulas and the baseline motor efficiency for "
              f"Systems 3–8)")
    motor = ctx.pack.param("motor_efficiency")
    rows, low, high, data = [], [], [], []
    checked = 0
    for b in ctx.baselines:
        for a in fan_assessment(b, motor):
            checked += 1
            state = "ok"
            if a["ratio"] < 1 - FAN_TOL:
                state = "below formula"
                low.append(a)
            elif a["ratio"] > 1 + FAN_TOL:
                state = "above formula"
                high.append(a)
            a["model"] = b.label
            data.append({k: a[k] for k in ("model", "loop", "system", "cfm", "modeled_w", "target_w", "fans")})
            implied_a = ""
            if a["system"] >= 3 and a["ratio"] > 1 + FAN_TOL and a["motor_eff"]:
                implied_a = f"{a['modeled_w'] * a['motor_eff'] / 100 / 746 - a['bhp']:.1f}"
            if state != "ok" or len(rows) < 8:
                rows.append({"Baseline run": b.label, "Air system": a["loop"], "System": a["system"],
                             "Supply airflow (cfm)": f"{a['cfm']:,.0f}",
                             "Modeled fan power (W)": f"{a['modeled_w']:,.0f}",
                             "Formula, no adjustment (W)": f"{a['target_w']:,.0f}",
                             "Modeled / formula": f"{a['ratio']:.2f}",
                             "Implied adjustment A (bhp)": implied_a, "Result": state})
    if not checked:
        return Finding("BASE-FAN", "Baseline fan power", SKIPPED,
                       "No baseline air system with a recognised baseline system type and fan sizes in the "
                       "equipment summary (needs the Equipment Summary report with air loop names, EnergyPlus "
                       "9.6 or later).", clause=clause)
    rows.sort(key=lambda r: r["Result"] == "ok")
    note = ("" if ctx.pack.verified else " The motor efficiency table of this rule pack is pending a check "
            "against the edition's text, so this is reported for review.")
    if low:
        worst = min(low, key=lambda a: a["ratio"])
        return Finding("BASE-FAN", "Baseline fan power", ctx.firm(FAIL),
                       f"Baseline fan power is below the Appendix G formula on {len(low)} of {checked} air systems "
                       f"checked. Lowest: {worst['loop']} [{worst['model']}] at {worst['modeled_w']:,.0f} W against "
                       f"{worst['target_w']:,.0f} W ({worst['ratio']:.0%}). The formula sets the baseline fan power; "
                       f"it is not an upper limit, and pressure-drop adjustments only add to it." + note,
                       clause=clause, evidence=rows, objects=sorted({f for a in low for f in a["fans"]}),
                       fixes=["Set each baseline fan's power from the formula: brake horsepower from the design "
                              "supply airflow, divided by the baseline motor efficiency. In EnergyPlus, fan power "
                              "is flow × pressure rise ÷ total efficiency, so set the pressure rise (and "
                              "efficiencies) to give that power.",
                              "Split the system total between supply, return, exhaust and relief fans in the "
                              "same proportion as the proposed design.",
                              "enfilade can write a corrected baseline IDF: `enfilade fix`."],
                       data={"fans": data, "fixable": True})
    if high:
        worst = max(high, key=lambda a: a["ratio"])
        return Finding("BASE-FAN", "Baseline fan power", REVIEW,
                       f"Baseline fan power is above the formula without pressure-drop adjustments on {len(high)} of "
                       f"{checked} air systems checked (highest: {worst['loop']} [{worst['model']}], "
                       f"{worst['ratio']:.0%} of the formula). That is right only if the difference is the "
                       f"adjustment A for devices in the proposed design (for example fully ducted return, "
                       f"high-efficiency filters, heat recovery). The table shows the adjustment each system "
                       f"implies; reviewers ask for its calculation.", clause=clause, evidence=rows,
                       objects=sorted({f for a in high for f in a["fans"]}),
                       fixes=["Attach the pressure-drop adjustment calculation (device by device, at the baseline "
                              "design airflow) to the submittal.",
                              "If no adjustment applies, set the fan power to the formula value: "
                              "`enfilade fix` writes a corrected baseline IDF."],
                       data={"fans": data, "fixable": True})
    return Finding("BASE-FAN", "Baseline fan power", PASS,
                   f"Baseline fan power matches the Appendix G formula on all {checked} air systems checked "
                   f"(within {FAN_TOL:.0%}, no pressure-drop adjustment).", clause=clause, evidence=rows,
                   data={"fans": data})


# ----------------------------------------------------------------------------- pumps
def _loop_kind(supply_types: List[str]) -> Optional[str]:
    t = " ".join(supply_types)
    if "CHILLER" in t:
        return "chilled"
    if "DISTRICTCOOLING" in t:
        return "purchased_chilled"         # exception to G3.1.3.10: purchased chilled water
    if "COOLINGTOWER" in t or "FLUIDCOOLER" in t:
        return "condenser"
    if "BOILER" in t:
        return "hot"
    if "DISTRICTHEATING" in t:
        return "purchased_hot"             # exception to G3.1.3.5: purchased heat
    return None


def pump_assessment(model: ModelRun) -> List[Dict]:
    table = model.sql.tabular("EquipmentSummary", "Pumps")
    loops = plant_loops(model.sql)
    design_flow: Dict[str, float] = {}
    for r in model.sql.component_sizes():
        if (r["type"] or "").upper() in ("PLANTLOOP", "CONDENSERLOOP") and "Maximum Loop Flow Rate" in (r["desc"] or ""):
            if r["value"]:
                design_flow[r["name"].upper()] = float(r["value"])
    by_loop: Dict[str, List[Dict]] = {}
    for name, cols in table.items():
        c = {k.strip().lower(): v for k, v in cols.items()}
        loop = (c.get("plantloop name", ("", ""))[0] or "").strip().upper()
        w, _ = to_si(to_float(c.get("electricity rate", c.get("electric power", ("", "")))[0]),
                     (c.get("electricity rate", c.get("electric power", ("", "W")))[1] or "W"))
        f = to_float(c.get("water flow", ("", ""))[0])
        units = (c.get("water flow", ("", "m3/s"))[1] or "m3/s").strip().lower()
        if f is not None and units == "gal/min":
            f = f / GPM_PER_M3S
        if not loop or loop in ("N/A", "NONE") or w is None or f is None:
            continue
        by_loop.setdefault(loop, []).append({"name": name.strip(), "watts": w, "m3s": f})
    out = []
    for loop, pumps in sorted(by_loop.items()):
        kind = _loop_kind([c["type"] for c in loops.get(loop, {}).get("supply", [])])
        if kind is None:
            continue
        flow = design_flow.get(loop)
        exact = flow is not None or len(pumps) == 1
        if flow is None:
            flow = max(p["m3s"] for p in pumps)
        if flow <= 0:
            continue
        gpm = flow * GPM_PER_M3S
        watts = sum(p["watts"] for p in pumps)
        out.append({"loop": loop, "kind": kind, "gpm": gpm, "watts": watts, "w_per_gpm": watts / gpm,
                    "pumps": [p["name"] for p in pumps], "exact": exact})
    return out


def _pump_finding(ctx: Context) -> Optional[Finding]:
    targets = ctx.pack.param("pump_w_per_gpm", {})
    sections = ctx.pack.param("pump_sections", {})
    clause = (f"{ctx.pack.title} " + ", ".join(sorted(set(sections.values()))) +
              " — baseline pump power per unit of design flow (chilled water 22 W/gpm, condenser water and hot "
              "water 19 W/gpm; purchased chilled water 16 W/gpm and purchased heat 14 W/gpm by the exceptions "
              "to G3.1.3.10 and G3.1.3.5)")
    words = {"chilled": "chilled water", "condenser": "condenser water", "hot": "hot water",
             "purchased_chilled": "purchased chilled water", "purchased_hot": "purchased heat"}
    rows, bad, soft, checked = [], [], [], 0
    for b in ctx.baselines:
        for a in pump_assessment(b):
            target = targets.get(a["kind"])
            if not target:
                continue
            checked += 1
            ratio = a["w_per_gpm"] / target
            ok = abs(ratio - 1) <= PUMP_TOL
            if not ok:
                (bad if a["exact"] else soft).append((b.label, a, target))
            rows.append({"Baseline run": b.label, "Loop": a["loop"], "Kind": words[a["kind"]],
                         "Design flow (gpm)": f"{a['gpm']:,.0f}", "Pump power (W)": f"{a['watts']:,.0f}",
                         "W/gpm": f"{a['w_per_gpm']:.1f}", "Baseline value": f"{target:.0f}",
                         "Result": "ok" if ok else "differs"})
    if not checked:
        return None  # baseline systems without chilled, condenser or hot water loops: nothing to check
    rows.sort(key=lambda r: r["Result"] == "ok")
    fixes = ["Set the baseline pumps so that total pump power on the loop equals the baseline value times the "
             "loop design flow. In EnergyPlus, pump power is flow × head ÷ (impeller × motor efficiency): 22 W/gpm "
             "is about 224 kPa head at 65% combined efficiency, and 19 W/gpm about 179 kPa at 60%.",
             "With primary and secondary chilled-water pumps the baseline value is the total of both."]
    if bad:
        label, a, target = bad[0]
        return Finding("BASE-PUMP", "Baseline pump power", ctx.firm(FAIL),
                       f"Baseline pump power differs from the Appendix G value on {len(bad) + len(soft)} of "
                       f"{checked} loops checked. {a['loop']} [{label}]: {a['w_per_gpm']:.1f} W/gpm against "
                       f"{target:.0f} W/gpm for {words[a['kind']]}.", clause=clause, evidence=rows,
                       objects=sorted({p for _, x, _ in bad + soft for p in x["pumps"]}), fixes=fixes)
    if soft:
        label, a, target = soft[0]
        return Finding("BASE-PUMP", "Baseline pump power", REVIEW,
                       f"Baseline pump power may differ from the Appendix G value: {a['loop']} [{label}] has "
                       f"{a['w_per_gpm']:.1f} W/gpm against {target:.0f} W/gpm for {words[a['kind']]}. The loop "
                       f"design flow was not reported, so the largest pump flow was used; check by hand.",
                       clause=clause, evidence=rows, fixes=fixes)
    return Finding("BASE-PUMP", "Baseline pump power", PASS,
                   f"Baseline pump power matches the Appendix G values on all {checked} loops checked "
                   f"(within {PUMP_TOL:.0%}).", clause=clause, evidence=rows)


def check(ctx: Context) -> List[Finding]:
    if not ctx.pair_ready:
        return []
    ctx = Context(ctx.proposed, ctx.complete_baselines(), ctx.project)
    out = []
    for f in (_fan_finding(ctx), _pump_finding(ctx)):
        if f is not None:
            out.append(f)
    return out
