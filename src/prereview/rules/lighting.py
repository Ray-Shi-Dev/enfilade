# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Baseline interior lighting power density (Building Area Method).

The space-by-space method needs the space type of every zone, which the models do not state, so this
rule checks the whole-building value when the project file names the building area type, and reports
both models' lighting power density otherwise.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

from ..model import ModelRun
from ..sqlout import to_float
from .base import FAIL, INFO, PASS, REVIEW, SKIPPED, Context, Finding

FT2_PER_M2 = 10.7639
LPD_TOL = 0.02


def building_lpd(model: ModelRun) -> Tuple[Optional[float], float, float]:
    """(W/m2, watts, m2) of interior lighting over the lit floor area, zone multipliers applied."""
    table = model.sql.tabular("LightingSummary", "Interior Lighting")
    mult = {z.name.upper(): z.multiplier for z in model.sql.zones()}
    watts = 0.0
    areas = {}
    for name, cols in table.items():
        c = {k.strip().lower(): v for k, v in cols.items()}
        zone = (c.get("zone name", c.get("zone", ("", "")))[0] or "").strip().upper()
        w = to_float(c.get("total power", ("", ""))[0])
        a = to_float(c.get("space area", c.get("zone area", ("", "")))[0])
        if not zone or w is None or a is None or "TOTAL" in name.upper():
            continue
        if (c.get("space area", c.get("zone area", ("", "")))[1] or "").lower() == "ft2":
            a *= 0.09290304
        m = mult.get(zone, 1.0)
        watts += w * m
        areas[zone] = a * m
    area = sum(areas.values())
    return (watts / area if area > 0 else None), watts, area


def check(ctx: Context) -> List[Finding]:
    if not ctx.pair_ready:
        return []
    baselines = ctx.complete_baselines()
    tables = ctx.pack.param("lpd_tables", "Table G3.1 #6")
    clause = (f"{ctx.pack.title} {tables} — baseline interior lighting power from the standard's lighting power "
              f"densities, not from the design")
    title = "Baseline lighting power density"
    p_lpd, _, _ = building_lpd(ctx.proposed)
    rows, values = [], []
    for b in baselines:
        lpd, watts, area = building_lpd(b)
        if lpd is None:
            continue
        values.append(lpd)
        rows.append({"Model": b.label, "Lighting power (W)": f"{watts:,.0f}", "Lit floor area (m²)": f"{area:,.0f}",
                     "LPD (W/m²)": f"{lpd:.2f}", "LPD (W/ft²)": f"{lpd / FT2_PER_M2:.3f}"})
    if not values or p_lpd is None:
        return [Finding("BASE-LPD", title, SKIPPED, "No Lighting Summary table in the results.", clause=clause)]
    rows.insert(0, {"Model": "Proposed", "Lighting power (W)": "", "Lit floor area (m²)": "",
                    "LPD (W/m²)": f"{p_lpd:.2f}", "LPD (W/ft²)": f"{p_lpd / FT2_PER_M2:.3f}"})
    b_lpd = sum(values) / len(values)
    b_ip = b_lpd / FT2_PER_M2
    table = ctx.pack.param("lpd_building", {})
    btype = (ctx.project.lighting_building_type or "").strip().lower()
    if btype and btype not in table:
        return [Finding("BASE-LPD", title, SKIPPED,
                        f"Building area type “{btype}” is not in this rule pack's table. Known types: "
                        f"{', '.join(sorted(table))}.", clause=clause, evidence=rows)]
    if btype:
        target = table[btype]
        if abs(b_ip / target - 1) <= LPD_TOL:
            return [Finding("BASE-LPD", title, PASS,
                            f"Baseline lighting power density {b_ip:.2f} W/ft² matches the Building Area Method "
                            f"value for {btype} ({target:.2f} W/ft²).", clause=clause, evidence=rows,
                            data={"target_w_ft2": target})]
        note = ("" if ctx.pack.verified else " The lighting table of this rule pack is pending a check against "
                "the edition's text, so this is reported for review.")
        return [Finding("BASE-LPD", title, ctx.firm(FAIL),
                        f"Baseline lighting power density is {b_ip:.2f} W/ft² ({b_lpd:.1f} W/m²); the Building Area "
                        f"Method value for {btype} is {target:.2f} W/ft² ({target * FT2_PER_M2:.1f} W/m²). "
                        f"Proposed: {p_lpd / FT2_PER_M2:.2f} W/ft²." + note, clause=clause, evidence=rows,
                        fixes=[f"Set baseline lighting to {target:.2f} W/ft² over the lit floor area (Building Area "
                               f"Method), or use the Space-by-Space Method consistently and document the space "
                               f"types; then remove lighting_building_type from the project file.",
                               "Use the same method (building area or space-by-space) that the proposed "
                               "design's lighting compliance uses.",
                               "prereview can write a corrected baseline IDF: `prereview fix`."],
                        data={"target_w_ft2": target, "baseline_w_ft2": b_ip, "fixable": True})]
    if abs(b_lpd / p_lpd - 1) <= 0.005:
        return [Finding("BASE-LPD", title, REVIEW,
                        f"Baseline and proposed lighting power density are the same ({b_ip:.2f} W/ft²). The baseline "
                        f"takes the standard's lighting power density, so identical values usually mean the design "
                        f"lighting was copied into the baseline (or the design sits exactly at the allowance).",
                        clause=clause, evidence=rows,
                        fixes=["Set baseline lighting from the standard's table for each space type or for the "
                               "building area type.",
                               "Name the building area type in the project file (lighting_building_type) and "
                               "prereview checks the value."])]
    return [Finding("BASE-LPD", title, INFO,
                    f"Baseline lighting power density {b_ip:.2f} W/ft² ({b_lpd:.1f} W/m²); proposed "
                    f"{p_lpd / FT2_PER_M2:.2f} W/ft². Name the building area type in the project file "
                    f"(lighting_building_type) to have the baseline value checked; space-by-space baselines are "
                    f"checked by hand.", clause=clause, evidence=rows)]
