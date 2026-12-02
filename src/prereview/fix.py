# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Corrected baseline IDFs for the few findings that have exactly one right answer.

Only three things are changed, and only in baseline models: fan pressure rise (so fan power equals the
Appendix G formula), exterior roof and wall constructions (one lightweight assembly at the baseline
U-factor), and interior lighting level (the Building Area Method value). The original file is never
overwritten, and every change is listed with its old and new value so it can be reviewed and reported.

Anything that depends on design intent (schedules, system type, window layout) is left to the modeler.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .idf import Idf, format_object
from .rules.base import Context, Finding

FAN_PRESSURE_FIELD = {"FAN:VARIABLEVOLUME": 3, "FAN:CONSTANTVOLUME": 3, "FAN:ONOFF": 3, "FAN:SYSTEMMODEL": 7}
SURFACE_CONSTRUCTION_FIELD = {"BUILDINGSURFACE:DETAILED": 2, "WALL:EXTERIOR": 1, "ROOF": 1, "ROOFCEILING:DETAILED": 1,
                              "WALL:DETAILED": 1}
LIGHTS_LEVEL_FIELD = {"LIGHTINGLEVEL": 4, "WATTS/AREA": 5, "WATTS/PERSON": 6}


@dataclass
class Change:
    model: str
    rule_id: str
    obj: str          # "Class “Name”"
    field: str
    old: str
    new: str
    why: str

    def to_dict(self) -> Dict[str, str]:
        return dict(self.__dict__)


def _find_any(idf: Idf, classes, name: str):
    for o in idf.objects:
        if o.key in classes and o.name.upper() == name.upper():
            return o
    return None


def _fix_fans(idf: Idf, label: str, f: Finding, changes: List[Change], skipped: List[str]) -> Idf:
    for a in f.data.get("fans", []):
        if a["model"] != label or a["modeled_w"] <= 0 or abs(a["modeled_w"] / a["target_w"] - 1) <= 0.005:
            continue
        factor = a["target_w"] / a["modeled_w"]
        for name in a["fans"]:
            o = _find_any(idf, FAN_PRESSURE_FIELD, name)
            if o is None:
                skipped.append(f"{label}: fan “{name}” not found as a Fan:* object with a pressure rise field.")
                continue
            if o.key == "FAN:SYSTEMMODEL" and o.get(11, "").strip().upper() == "POWERPERFLOW":
                skipped.append(f"{label}: Fan:SystemModel “{name}” sizes its power per flow; set its Electric "
                               f"Power Per Unit Flow Rate to give {a['target_w']:,.0f} W by hand.")
                continue
            i = FAN_PRESSURE_FIELD[o.key]
            try:
                old = float(o.get(i))
            except (TypeError, ValueError):
                skipped.append(f"{label}: fan “{name}” has no numeric pressure rise.")
                continue
            new = old * factor
            idf = idf.set_field(o, i, f"{new:.2f}")
            changes.append(Change(label, f.rule_id, f"{o.cls} “{o.name}”", "Pressure Rise {Pa}", f"{old:.2f}",
                                  f"{new:.2f}", f"System {a['system']} at {a['cfm']:,.0f} cfm: fan power "
                                  f"{a['modeled_w']:,.0f} W → {a['target_w']:,.0f} W (formula, no pressure-drop "
                                  f"adjustment)"))
    return idf


def _film_resistance(model, cls: str) -> Optional[float]:
    """Air-film resistance (m2-K/W) EnergyPlus adds for this surface class, from the model's own table."""
    from .sqlout import to_float
    table = model.sql.tabular("EnvelopeSummary", "Opaque Exterior")
    vals = []
    for cols in table.values():
        c = {k.strip().lower(): v for k, v in cols.items()}
        tilt, uf, un = (to_float(c.get(k, ("", ""))[0]) for k in ("tilt", "u-factor with film", "u-factor no film"))
        if None in (tilt, uf, un) or uf <= 0 or un <= 0 or "btu" in (c.get("u-factor with film", ("", ""))[1] or "").lower():
            continue
        if (cls == "roof") == (tilt < 60) and tilt <= 120:
            vals.append(1.0 / uf - 1.0 / un)
    vals = [v for v in vals if v > 0]
    return sorted(vals)[len(vals) // 2] if vals else None


def _fix_envelope(idf: Idf, model, f: Finding, changes: List[Change], skipped: List[str]) -> Idf:
    done: Dict[str, str] = {}
    for c in f.data.get("constructions", []):
        if c["model"] != model.label:
            continue
        cls = c["class"]
        film = _film_resistance(model, cls)
        if film is None:
            skipped.append(f"{model.label}: could not read EnergyPlus's air-film resistance for {cls}s.")
            continue
        if cls not in done:
            r = 1.0 / c["target_u"] - film
            mat = f"PREREVIEW Baseline {cls.title()} Insulation"
            con = f"PREREVIEW Baseline {cls.title()}"
            idf = idf.append(
                format_object("Material:NoMass", [mat, "MediumRough", f"{r:.4f}", "0.9", "0.7", "0.7"]),
                format_object("Construction", [con, mat]))
            done[cls] = con
        for sname in c["surfaces"]:
            o = _find_any(idf, SURFACE_CONSTRUCTION_FIELD, sname)
            if o is None:
                skipped.append(f"{model.label}: surface “{sname}” not found; assign “{done[cls]}” by hand.")
                continue
            i = SURFACE_CONSTRUCTION_FIELD[o.key]
            old = o.get(i)
            idf = idf.set_field(o, i, done[cls])
            changes.append(Change(model.label, f.rule_id, f"{o.cls} “{o.name}”", "Construction Name", old,
                                  done[cls], f"Baseline {cls} U-{c['target_u']:.3f} W/m²·K with films (was "
                                  f"U-{c['u']:.3f})"))
    return idf


def _fix_lighting(idf: Idf, label: str, f: Finding, changes: List[Change], skipped: List[str]) -> Idf:
    target, current = f.data.get("target_w_ft2"), f.data.get("baseline_w_ft2")
    if not target or not current:
        return idf
    factor = target / current
    for name in [o.name for o in idf.by_class("Lights")]:
        o = idf.find("Lights", name)
        i = LIGHTS_LEVEL_FIELD.get(o.get(3, "").strip().upper())
        try:
            old = float(o.get(i)) if i is not None else None
        except (TypeError, ValueError):
            old = None
        if old is None:
            skipped.append(f"{label}: Lights “{name}” has no numeric design level.")
            continue
        new = old * factor
        idf = idf.set_field(o, i, f"{new:.6g}")
        changes.append(Change(label, f.rule_id, f"Lights “{name}”", o.get(3), f"{old:.6g}", f"{new:.6g}",
                              f"Building lighting power density {current:.3f} → {target:.3f} W/ft²"))
    return idf


def apply(ctx: Context, findings: List[Finding], out_dir: str,
          only: Optional[List[str]] = None) -> Tuple[List[Change], List[str], Dict[str, str]]:
    """Write corrected copies of the baseline IDFs. Returns (changes, things left to do by hand,
    {model label: path of the corrected IDF})."""
    fixable = [f for f in findings if f.data.get("fixable") and f.status in ("FAIL", "REVIEW")
               and (not only or f.rule_id in only)]
    changes: List[Change] = []
    skipped: List[str] = []
    written: Dict[str, str] = {}
    if not fixable:
        return changes, skipped, written
    os.makedirs(out_dir, exist_ok=True)
    reference = ctx.complete_baselines()[0] if ctx.complete_baselines() else None
    for b in ctx.baselines:
        if b.idf is None or not b.idf_path:
            skipped.append(f"{b.label}: no IDF next to the results, so nothing could be written.")
            continue
        idf = Idf.from_file(b.idf_path)
        before = len(changes)
        for f in fixable:
            if f.rule_id == "BASE-FAN":
                idf = _fix_fans(idf, b.label, f, changes, skipped)
            elif f.rule_id == "BASE-ENVELOPE" and reference is not None:
                # constructions were checked on the first complete run; the same surfaces exist in the others
                g = Finding(f.rule_id, f.title, f.status, f.message, data={
                    "constructions": [dict(c, model=b.label) for c in f.data.get("constructions", [])]})
                idf = _fix_envelope(idf, type("M", (), {"label": b.label, "sql": reference.sql})(), g, changes,
                                    skipped)
            elif f.rule_id == "BASE-LPD":
                idf = _fix_lighting(idf, b.label, f, changes, skipped)
        if len(changes) > before:
            safe = "".join(ch if ch.isalnum() else "_" for ch in b.label).strip("_")
            path = os.path.join(out_dir, f"{safe}.fixed.idf")
            idf.write(path)
            written[b.label] = path
    return changes, skipped, written
