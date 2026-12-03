# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Checks on the input file alone, before any simulation time is spent.

A full set of Appendix G runs can take hours. These checks catch the mistakes that would make that set
unusable for review (a partial year, missing sizing days, no SQL output) and tell the modeler which
outputs enfilade's diagnosis will be missing.
"""

from __future__ import annotations

import os
from decimal import Decimal, InvalidOperation
from typing import List

from .idf import Idf
from .rules.base import FAIL, INFO, PASS, REVIEW, Finding


def _f(rule, title, status, msg, clause="", fixes=None, objects=None) -> Finding:
    return Finding(rule, title, status, msg, clause=clause, fixes=fixes or [], objects=objects or [])


def _never_on(idf: Idf) -> set:
    """Names (upper case) of schedules whose value is zero for the whole year."""
    names = set()
    for o in idf.by_class("Schedule:Constant"):
        try:
            if float(o.get(2) or 0) == 0:
                names.add(o.get(0).strip().upper())
        except ValueError:
            pass
    for o in idf.by_class("Schedule:Compact"):
        vals = []
        for f in o.fields[2:]:
            for part in f.split(","):
                t = part.strip()
                if not t or t.lower().startswith(("through", "for", "until", "interpolate")):
                    continue
                vals.append(t)
        try:
            if vals and all(float(v) == 0 for v in vals):
                names.add(o.get(0).strip().upper())
        except ValueError:
            pass
    return names


def check_idf(idf: Idf, label: str = "") -> List[Finding]:
    out: List[Finding] = []
    # run period
    rps = idf.by_class("RunPeriod")
    full = False
    for o in rps:
        try:
            full |= (int(o.get(1)), int(o.get(2)), int(o.get(4)), int(o.get(5))) == (1, 1, 12, 31)
        except (TypeError, ValueError):
            pass
    sc = idf.first("SimulationControl")
    runs_weather = sc is None or sc.get(4, "Yes").strip().upper() != "NO"
    cl = "ASHRAE 90.1 Appendix G G2.2.1 — the simulation covers all 8,760 hours of the year"
    if not rps or not full:
        out.append(_f("PRE-YEAR", "Full-year run period", FAIL,
                      "No RunPeriod from 1 January to 31 December" +
                      (f" ({len(rps)} run period{'s' if len(rps) != 1 else ''} found)." if rps else " (none found)."),
                      cl, ["Use one RunPeriod: begin month 1, day 1; end month 12, day 31."],
                      [f"RunPeriod “{o.name}”" for o in rps]))
    elif not runs_weather:
        out.append(_f("PRE-YEAR", "Full-year run period", FAIL,
                      "SimulationControl has “Run Simulation for Weather File Run Periods” set to No, so only the "
                      "sizing periods would run.", cl,
                      ["Set SimulationControl field 5 (Run Simulation for Weather File Run Periods) to Yes."]))
    else:
        out.append(_f("PRE-YEAR", "Full-year run period", PASS, "A RunPeriod covers 1 January to 31 December."))
    # design days
    dds = idf.by_class("SizingPeriod:DesignDay")
    autosized = any("AUTOSIZE" in (v or "").upper() for o in idf.objects for v in o.fields[:40])
    types = " ".join(x.upper() for o in dds for x in o.fields)
    has_h, has_c = "WINTERDESIGNDAY" in types, "SUMMERDESIGNDAY" in types
    cl = "ASHRAE 90.1 Appendix G G3.1.2.2.1 — equipment sized on heating and cooling design days"
    if autosized and not (has_h and has_c):
        missing = " and ".join(x for x, ok in (("a heating (winter)", has_h), ("a cooling (summer)", has_c)) if not ok)
        out.append(_f("PRE-DESIGNDAYS", "Sizing design days", FAIL,
                      f"The model has autosized fields but lacks {missing} design day, so EnergyPlus cannot size "
                      f"the equipment.", cl,
                      ["Add the 99.6% heating and 1% cooling design days from the .ddy file of the weather "
                       "location."]))
    elif dds:
        out.append(_f("PRE-DESIGNDAYS", "Sizing design days", PASS,
                      f"{len(dds)} design day{'s' if len(dds) != 1 else ''} present (heating and cooling)."))
    # SQL output
    sq = idf.first("Output:SQLite")
    if sq is None or sq.get(0, "").strip().upper() != "SIMPLEANDTABULAR":
        out.append(_f("PRE-SQL", "SQL output for review", REVIEW,
                      "No Output:SQLite with option SimpleAndTabular. enfilade reads results from eplusout.sql; "
                      "`enfilade run` adds this for you, a run started elsewhere needs it in the model.", "",
                      ["Add Output:SQLite, SimpleAndTabular; and Output:Table:SummaryReports, AllSummary;"]))
    else:
        out.append(_f("PRE-SQL", "SQL output for review", PASS, "Output:SQLite (SimpleAndTabular) is requested."))
    rep = " ".join(v.upper() for o in idf.by_class("Output:Table:SummaryReports") for v in o.fields)
    if sq is not None and "ALLSUMMARY" not in rep:
        out.append(_f("PRE-REPORTS", "Summary reports", REVIEW,
                      "Output:Table:SummaryReports does not ask for AllSummary; several checks and the submittal "
                      "package need the equipment, envelope, lighting and HVAC topology summaries.", "",
                      ["Add AllSummary to Output:Table:SummaryReports."]))
    # timestep
    ts = idf.first("Timestep")
    try:
        n = int(ts.get(0)) if ts is not None else None
    except (TypeError, ValueError):
        n = None
    if n is not None and n < 4:
        out.append(_f("PRE-TIMESTEP", "Timesteps per hour", REVIEW,
                      f"{n} timestep{'s' if n != 1 else ''} per hour. EnergyPlus recommends at least 4 for models "
                      f"with HVAC; fewer makes unmet-hour counts and controls coarse.", "",
                      ["Set Timestep to 4 or 6 in every model of the set (the same value in all)."]))
    # unmet-hours tolerance
    tol = idf.first("OutputControl:ReportingTolerances")
    if tol is not None:
        try:
            vals = [float(tol.get(i)) for i in (0, 1) if tol.get(i, "").strip()]
        except ValueError:
            vals = []
        if any(v > 1.11 for v in vals):
            out.append(_f("PRE-TOL", "Unmet-hours reporting tolerance", REVIEW,
                          f"OutputControl:ReportingTolerances is {max(vals):.2f} K. A tolerance wider than 1.11 K "
                          f"(2 °F) hides unmet hours and draws review comments; fix the cause instead.", "",
                          ["Keep the tolerance at or below 1.11 K and use the same value in every model."]))
    # equipment that is never available
    off = _never_on(idf)
    dead = [f"{o.cls} “{o.get(0)}”" for o in idf.objects
            if (o.cls.upper().startswith("COIL:") or o.cls.upper().startswith("FAN:")) and o.get(1).strip().upper() in off]
    if dead:
        out.append(_f("PRE-OFF", "Equipment that is never available", REVIEW,
                      f"{len(dead)} coil{'s' if len(dead) != 1 else ''} or fan{'s' if len(dead) != 1 else ''} "
                      f"with an availability schedule that is zero all year: {'; '.join(dead[:6])}"
                      f"{' and more' if len(dead) > 6 else ''}. A component switched off this way does nothing; "
                      "the zone it serves can lose heating or cooling without passing the unmet-hours limit.", "",
                      ["Give the component the schedule it is designed to follow, or remove it from the model."]))
    # HVACTemplate
    if idf.has_class_prefix("HVACTemplate:"):
        out.append(_f("PRE-TEMPLATE", "HVACTemplate objects", INFO,
                      "The model uses HVACTemplate objects. They are expanded when EnergyPlus runs; `enfilade run` "
                      "expands them first so the diagnosis can name the real coils and fans."))
    for f in out:
        f.model = label
    return out


# Tariff objects: what a kilowatt-hour costs. Compared across the set because of G2.1.
RATE_CLASSES = ("UtilityCost:Tariff", "UtilityCost:Charge:Simple", "UtilityCost:Charge:Block")


def _settings(idf, cls):
    """Return comparable settings in a stable order."""
    rows = []
    for obj in idf.by_class(cls):
        if cls == "Zone":
            rows.append((obj.name.casefold(),))
            continue
        fields = obj.fields[1:] if cls in ("RunPeriod", "Site:Location") else obj.fields[:]
        while fields and not fields[-1]:
            fields.pop()
        values = []
        for field in fields:
            try:
                number = Decimal(field)
                values.append(str(number.normalize()) if number else "0")
            except InvalidOperation:
                values.append(field.casefold())
        rows.append(tuple(values))
    return sorted(rows)


def _only(rows, other, limit=30):
    """The settings one file has and the other lacks, as one readable line."""
    extra = [r for r in rows if r not in other]
    if not extra:
        return "nothing the other file lacks"
    text = "; ".join(", ".join(r) for r in extra[:limit])
    return text + (f"; and {len(extra) - limit} more" if len(extra) > limit else "")


def _compare_set(models):
    findings = []
    if len(models) < 2:
        return findings
    reference_path, reference = models[0]
    for cls in ("Timestep", "RunPeriod", "OutputControl:ReportingTolerances", "Site:Location", "Zone") + RATE_CLASSES:
        expected = _settings(reference, cls)
        for path, idf in models[1:]:
            actual = _settings(idf, cls)
            if actual == expected:
                continue
            if cls in RATE_CLASSES:
                # Appendix G, G2.1: proposed and baseline are calculated with the same energy rates.
                finding = _f("PRE-SET", "Model set consistency", REVIEW,
                             f"Energy rates ({cls}) differ between {reference_path} and {path}. Proposed and "
                             f"baseline must be priced with the same rates.",
                             clause="Appendix G, G2.1 — the same energy rates for proposed and baseline",
                             objects=[cls], fixes=["Copy the tariff objects from one input to the other so both "
                                                   "runs are priced identically, then run again."])
            else:
                finding = _f("PRE-SET", "Model set consistency", REVIEW,
                             f"{cls} differs between {reference_path} and {path}.", objects=[cls],
                             fixes=[f"Compare {cls} in these inputs before running the simulations."])
            finding.model = os.path.basename(path)
            finding.evidence = [
                {"File": os.path.basename(str(reference_path)), "Only in this file": _only(expected, actual)},
                {"File": os.path.basename(str(path)), "Only in this file": _only(actual, expected)},
            ]
            findings.append(finding)
    return findings


def check_set(paths: List[str]) -> List[Finding]:
    """Report differences across the supplied IDFs before simulation."""
    return _compare_set([(p, Idf.from_file(p)) for p in paths])


def check_files(paths: List[str]) -> List[Finding]:
    models = [(p, Idf.from_file(p)) for p in paths]
    findings: List[Finding] = []
    for path, idf in models:
        findings.extend(check_idf(idf, os.path.basename(path)))
    return findings + _compare_set(models)
