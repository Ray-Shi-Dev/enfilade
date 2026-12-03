# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Baseline opaque envelope: roof and above-grade wall U-factors by climate zone.

Appendix G gives the baseline one assembly per surface class (roofs with insulation entirely above deck,
steel-framed walls) at the U-factor of the climate zone. EnergyPlus reports each surface's U-factor with
air films in the Envelope Summary, which is what the standard's assembly U-factors include. Only
surfaces of conditioned zones are checked: a roof deck over an unconditioned attic is not the thermal
envelope.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional

from ..model import ModelRun
from ..sqlout import to_float
from .base import FAIL, PASS, SKIPPED, Context, Finding

U_TOL = 0.05                       # 5%: EnergyPlus film coefficients differ slightly from the standard's
IP_PER_SI = 1.0 / 5.678263         # Btu/h-ft2-F per W/m2-K


def climate_zone_number(text: Optional[str]) -> Optional[int]:
    m = re.match(r"^\s*([0-8])\s*[ABCabc]?\s*$", text or "")
    return int(m.group(1)) if m else None


def conditioned_zones(model: ModelRun) -> Optional[set]:
    """Upper-case names of conditioned zones from the Zone Summary; None when the table is missing."""
    t = model.sql.tabular("InputVerificationandResultsSummary", "Zone Summary")
    out, seen = set(), False
    for zone, cols in t.items():
        for col, (val, _) in cols.items():
            if col.strip().lower().startswith("conditioned"):
                seen = True
                if val.strip().lower().startswith("y"):
                    out.add(zone.strip().upper())
    return out if seen else None


def surface_classes(model: ModelRun) -> Dict[str, List[Dict]]:
    """{"roof": [...], "wall": [...]}: exterior opaque constructions with area and U-factor (W/m2-K)."""
    table = model.sql.tabular("EnvelopeSummary", "Opaque Exterior")
    conditioned = conditioned_zones(model)
    groups: Dict[tuple, Dict] = {}
    for name, cols in table.items():
        c = {k.strip().lower(): v for k, v in cols.items()}
        tilt = to_float(c.get("tilt", ("", ""))[0])
        u = to_float(c.get("u-factor with film", ("", ""))[0])
        area = to_float(c.get("net area", c.get("gross area", ("", "")))[0])
        units = (c.get("u-factor with film", ("", ""))[1] or "").lower()
        if tilt is None or u is None or not area:
            continue
        zone = (c.get("zone", ("", ""))[0] or "").strip().upper()
        if conditioned is not None and zone and zone not in conditioned:
            continue  # attics, plenums and other unconditioned zones are not the conditioned envelope
        if "btu" in units:
            u = u / IP_PER_SI
        if (c.get("net area", ("", ""))[1] or "").lower() == "ft2":
            area *= 0.09290304
        cls = "roof" if tilt < 60 else ("wall" if tilt <= 120 else None)
        if cls is None:
            continue
        cons = (c.get("construction", ("", ""))[0] or "").strip()
        g = groups.setdefault((cls, cons.upper(), round(u, 3)),
                              {"cls": cls, "construction": cons, "u": u, "area": 0.0, "surfaces": []})
        g["area"] += area
        g["surfaces"].append(name.strip())
    out: Dict[str, List[Dict]] = {"roof": [], "wall": []}
    for g in groups.values():
        out[g["cls"]].append(g)
    return out


def check(ctx: Context) -> List[Finding]:
    if not ctx.pair_ready:
        return []
    baselines = ctx.complete_baselines()
    tables = ctx.pack.param("envelope_tables", "Table G3.1 #5(b)")
    clause = (f"{ctx.pack.title} {tables} — baseline roofs (insulation entirely above deck) and above-grade "
              f"walls (steel-framed) at the U-factor of the climate zone")
    title = "Baseline roof and wall U-factors"
    btype = (ctx.project.building_type or "nonresidential").lower()
    residential = btype == "residential"
    if btype == "heated_only_storage" or (residential and not ctx.pack.param("envelope_residential")):
        return [Finding("BASE-ENVELOPE", title, SKIPPED,
                        "Only the nonresidential, conditioned-space values are encoded for this edition; check the "
                        "residential or semiheated column by hand.", clause=clause)]
    if residential:
        clause += " (residential column)"
    zone = climate_zone_number(ctx.project.climate_zone)
    if zone is None:
        return [Finding("BASE-ENVELOPE", title, SKIPPED,
                        "Needs the ASHRAE climate zone as a project fact (climate_zone in project.toml, for "
                        "example \"1A\"); the baseline U-factors depend on it.", clause=clause)]
    table = ctx.pack.param("envelope_residential" if residential else "envelope", {})
    targets = {}
    for cls in ("roof", "wall"):
        z = zone if zone in table.get(cls, {}) else ctx.pack.param("envelope_zone0_as", zone)
        if z in table.get(cls, {}):
            targets[cls] = table[cls][z]
    words = {"roof": "Roof", "wall": "Above-grade wall"}
    rows, bad, data = [], [], []
    for b in baselines:
        if b is not baselines[0]:
            continue  # the four orientation runs share their constructions; the first complete run is checked
        classes = surface_classes(b)
        for cls in ("roof", "wall"):
            target = targets.get(cls)
            if target is None:
                continue
            for g in sorted(classes[cls], key=lambda g: -g["area"]):
                ok = abs(g["u"] / target - 1) <= U_TOL
                if not ok:
                    bad.append((cls, g, target))
                    data.append({"model": b.label, "class": cls, "construction": g["construction"],
                                 "u": g["u"], "target_u": target, "surfaces": g["surfaces"]})
                rows.append({"Baseline run": b.label, "Surface class": words[cls],
                             "Construction": g["construction"], "Area (m²)": f"{g['area']:,.0f}",
                             "U with films (W/m²·K)": f"{g['u']:.3f}", "Baseline U (W/m²·K)": f"{target:.3f}",
                             "Baseline U (Btu/h·ft²·°F)": f"{target * IP_PER_SI:.3f}",
                             "Result": "ok" if ok else "differs"})
    if not rows:
        return [Finding("BASE-ENVELOPE", title, SKIPPED,
                        "No Envelope Summary (Opaque Exterior) table in the baseline results.", clause=clause)]
    rows.sort(key=lambda r: r["Result"] == "ok")
    if bad:
        cls, g, target = max(bad, key=lambda x: x[1]["area"])
        note = ("" if ctx.pack.verified else " The U-factor table of this rule pack is pending a check against "
                "the edition's text, so this is reported for review.")
        return [Finding("BASE-ENVELOPE", title, ctx.firm(FAIL),
                        f"{len(bad)} baseline exterior construction{'s differ' if len(bad) != 1 else ' differs'} from the "
                        f"climate zone {zone} baseline U-factor. Largest: {words[cls].lower()} construction "
                        f"“{g['construction']}” at U-{g['u']:.3f} W/m²·K against U-{target:.3f} "
                        f"({g['area']:,.0f} m²). Mass walls, wood framing or the proposed constructions do not carry "
                        f"over to the baseline." + note, clause=clause, evidence=rows,
                        objects=sorted({x[1]["construction"] for x in bad}),
                        fixes=["Give all baseline exterior roofs one lightweight construction with insulation "
                               "entirely above deck, and all above-grade exterior walls one steel-framed "
                               "construction, each at the baseline U-factor for the climate zone.",
                               "Semiheated spaces and residential spaces use other columns of the table; if the "
                               "flagged surfaces belong to such spaces, document it.",
                               "enfilade can write a corrected baseline IDF: `enfilade fix`."],
                        data={"constructions": data, "fixable": True, "targets": targets})]
    return [Finding("BASE-ENVELOPE", title, PASS,
                    f"Baseline roofs and above-grade walls are at the climate zone {zone} baseline U-factors "
                    f"(within {U_TOL:.0%}).", clause=clause, evidence=rows, data={"targets": targets})]
