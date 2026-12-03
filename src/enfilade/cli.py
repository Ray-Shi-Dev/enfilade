# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Command line: `enfilade run` (simulate, then review) and `enfilade check` (review existing runs)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Optional

from . import __version__
from .rules.base import FAIL, REVIEW, ProjectInfo


def _load_toml(path: str) -> Dict:
    try:
        import tomllib  # Python 3.11+
        with open(path, "rb") as fh:
            return tomllib.load(fh)
    except ImportError:  # minimal fallback: flat key = value pairs
        data: Dict = {}
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.split("#", 1)[0].strip()
                if "=" not in line or line.startswith("["):
                    continue
                k, v = (x.strip() for x in line.split("=", 1))
                if v.lower() in ("true", "false"):
                    data[k] = v.lower() == "true"
                elif v.strip('"').strip("'") != v:
                    data[k] = v.strip('"').strip("'")
                else:
                    try:
                        data[k] = int(v)
                    except ValueError:
                        data[k] = v
        return data


def project_from(path: Optional[str], args: argparse.Namespace) -> ProjectInfo:
    raw: Dict = _load_toml(path) if path else {}
    d = dict(raw.get("project", raw))
    if "rates" in raw and "rates" not in d:
        d["rates"] = raw["rates"]
    pj = ProjectInfo(
        name=d.get("name", "Untitled project"),
        edition=str(d.get("edition", "2010")),
        building_type=d.get("building_type"),
        floors_above_grade=d.get("floors_above_grade"),
        heating_source=d.get("heating_source"),
        climate_zone=str(d["climate_zone"]) if d.get("climate_zone") is not None else None,
        rotation_exception=bool(d.get("rotation_exception", False)),
        lighting_building_type=d.get("lighting_building_type"),
        wwr_building_type=d.get("wwr_building_type"),
        bpf=float(d["bpf"]) if d.get("bpf") is not None else None,
        rates={str(k).lower(): float(v) for k, v in (d.get("rates") or {}).items()},
        currency=str(d.get("currency", "")),
    )
    if getattr(args, "edition", None):
        pj.edition = args.edition
    if getattr(args, "name", None):
        pj.name = args.name
    for key in ("building_type", "floors_above_grade", "heating_source", "climate_zone",
                "lighting_building_type", "bpf"):
        v = getattr(args, key, None)
        if v is not None:
            setattr(pj, key, v)
    from .rulesets import editions
    if pj.edition not in editions():
        raise SystemExit(f"edition must be one of {', '.join(editions())}, not {pj.edition}")
    return pj


def review(proposed: str, baselines: List[str], project: ProjectInfo, out_html: Optional[str],
           out_json: Optional[str], labels: Optional[List[str]] = None, package_dir: Optional[str] = None,
           fix_dir: Optional[str] = None) -> int:
    from .api import review as _review, to_json
    try:
        ctx, findings = _review(proposed, baselines, project, labels)
    except ValueError as exc:
        print(f"enfilade: {exc}", file=sys.stderr)
        return 2
    if out_html:
        from .report.html import render
        os.makedirs(os.path.dirname(os.path.abspath(out_html)), exist_ok=True)
        with open(out_html, "w", encoding="utf-8") as fh:
            fh.write(render(ctx, findings))
    if out_json:
        os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
        with open(out_json, "w", encoding="utf-8") as fh:
            json.dump(to_json(ctx, findings), fh, indent=1, default=str)
    if package_dir:
        write_package(ctx, findings, package_dir)
    if fix_dir:
        write_fixes(ctx, findings, fix_dir)
    n_fail = sum(1 for f in findings if f.status == FAIL)
    n_rev = sum(1 for f in findings if f.status == REVIEW)
    for f in sorted(findings, key=lambda f: {"FAIL": 0, "REVIEW": 1}.get(f.status, 2)):
        if f.status in (FAIL, REVIEW):
            where = f" [{f.model}]" if f.model else ""
            print(f"{f.status:6} {f.rule_id:16} {f.title}{where}: {f.message}")
    print(f"\n{n_fail} FAIL, {n_rev} REVIEW, {len(findings) - n_fail - n_rev} other findings."
          + (f" Report: {out_html}" if out_html else ""))
    return 1 if n_fail else 0


def write_package(ctx, findings, out_dir: str) -> None:
    from . import package
    os.makedirs(out_dir, exist_ok=True)
    pkg = package.build(ctx, findings)
    package.to_xlsx(pkg, os.path.join(out_dir, "submittal.xlsx"))
    with open(os.path.join(out_dir, "submittal.html"), "w", encoding="utf-8") as fh:
        fh.write(package.to_html(pkg))
    with open(os.path.join(out_dir, "signoff-template.json"), "w", encoding="utf-8") as fh:
        json.dump({"project": pkg["project"], "items": pkg["signoff"]}, fh, indent=1)
    print(f"Submittal package: {out_dir} (submittal.xlsx, submittal.html, signoff-template.json); "
          f"{len(pkg['flags'])} item(s) need attention.")


def write_fixes(ctx, findings, out_dir: str) -> None:
    from . import fix
    changes, skipped, written = fix.apply(ctx, findings, out_dir)
    if not changes and not skipped:
        print("Corrected IDFs: nothing to correct (no fixable finding).")
        return
    with open(os.path.join(out_dir, "changes.json"), "w", encoding="utf-8") as fh:
        json.dump({"changes": [c.to_dict() for c in changes], "by_hand": skipped, "files": written}, fh, indent=1)
    print(f"Corrected IDFs: {len(written)} file(s) in {out_dir}, {len(changes)} change(s) listed in changes.json; "
          f"originals untouched. Re-run the corrected baselines before using their results.")
    for line in skipped[:10]:
        print(f"  by hand: {line}")


def cmd_precheck(a: argparse.Namespace) -> int:
    from .precheck import check_files
    findings = check_files(a.idf)
    for f in findings:
        if f.status in (FAIL, REVIEW) or a.verbose:
            print(f"{f.status:6} {f.rule_id:15} [{f.model}] {f.message}")
            for x in f.fixes:
                print(f"         → {x}")
    n_fail = sum(1 for f in findings if f.status == FAIL)
    print(f"\n{len(a.idf)} file(s): {n_fail} FAIL, {sum(1 for f in findings if f.status == REVIEW)} REVIEW.")
    return 1 if n_fail else 0


def _run_one(args):
    from .runner import run_model
    idf, epw, out, exe = args
    r = run_model(idf, epw, out, energyplus=exe)
    return out, r.returncode, r.elapsed_s


def cmd_run(a: argparse.Namespace) -> int:
    jobs = [(a.proposed, a.weather, os.path.join(a.out, "proposed"), a.energyplus)]
    for i, b in enumerate(a.baseline):
        jobs.append((b, a.weather, os.path.join(a.out, f"baseline-{i + 1}"), a.energyplus))
    print(f"Simulating {len(jobs)} model(s) with {a.jobs} parallel job(s)…", flush=True)
    with ProcessPoolExecutor(max(1, a.jobs)) as ex:
        for out, rc, t in ex.map(_run_one, jobs):
            print(f"  {out}: {'ok' if rc == 0 else 'EnergyPlus exit code ' + str(rc)} ({t:.0f} s)", flush=True)
    project = project_from(a.project, a)
    return review(jobs[0][2], [j[2] for j in jobs[1:]], project, a.html or os.path.join(a.out, "enfilade.html"),
                  a.json or os.path.join(a.out, "enfilade.json"), package_dir=a.package, fix_dir=a.fix)


def cmd_check(a: argparse.Namespace) -> int:
    project = project_from(a.project, a)
    return review(a.proposed, a.baseline or [], project, a.html, a.json, package_dir=a.package, fix_dir=a.fix)


def main(argv: Optional[List[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # Windows consoles/pipes may not encode "≤", "°", "—"
        try:
            stream.reconfigure(errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="enfilade", description="Find what an Appendix G / LEED reviewer would "
                                 "flag in EnergyPlus models, before you submit.")
    ap.add_argument("--version", action="version", version=f"enfilade {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--project", help="project.toml with building facts (edition, floors, heating source…)")
        p.add_argument("--edition", choices=["2010", "2016", "2019"],
                       help="ASHRAE 90.1 edition: 2010 (LEED v4, default), 2016 (LEED v4.1), 2019 (LEED v5)")
        p.add_argument("--name", help="project name for the report")
        p.add_argument("--building-type", dest="building_type",
                       choices=["nonresidential", "residential", "heated_only_storage", "retail", "public_assembly",
                                "hospital"])
        p.add_argument("--climate-zone", dest="climate_zone",
                       help="ASHRAE 169 climate zone, e.g. 2A (90.1-2016 baseline system type)")
        p.add_argument("--floors", dest="floors_above_grade", type=int, help="floors above grade")
        p.add_argument("--heating", dest="heating_source", choices=["fossil", "electric"])
        p.add_argument("--lighting-type", dest="lighting_building_type",
                       help="Building Area Method type for the baseline lighting check, e.g. office, retail")
        p.add_argument("--bpf", type=float, help="building performance factor for the PCI target (2016 and later)")
        p.add_argument("--package", metavar="DIR", help="write the submittal package (Excel, HTML, sign-off) here")
        p.add_argument("--fix", metavar="DIR", help="write corrected baseline IDFs here for findings with one "
                                                    "right answer (fan power, opaque constructions, lighting)")
        p.add_argument("--html", help="write the HTML report here")
        p.add_argument("--json", help="write findings as JSON here")

    r = sub.add_parser("run", help="simulate proposed and baseline IDFs (adds the outputs enfilade needs), "
                                   "then review them")
    r.add_argument("--proposed", required=True, help="proposed design IDF")
    r.add_argument("--baseline", nargs="+", default=[], help="baseline IDF(s), e.g. the four rotations")
    r.add_argument("--weather", required=True, help="EPW weather file")
    r.add_argument("--out", default="enfilade-out", help="output folder (default enfilade-out)")
    r.add_argument("--energyplus", help="path to the energyplus executable or install folder")
    r.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    common(r)
    r.set_defaults(func=cmd_run)

    c = sub.add_parser("check", help="review existing EnergyPlus run folders (or .sql files)")
    c.add_argument("--proposed", required=True, help="proposed run folder (eplusout.sql + eplusout.err)")
    c.add_argument("--baseline", nargs="*", default=[], help="baseline run folder(s)")
    common(c)
    c.set_defaults(func=cmd_check)

    ui = sub.add_parser("ui", help="open the graphical interface in your browser (this computer only)")
    ui.add_argument("--project", help="a project file (project.prj.json) to open")
    ui.add_argument("--proposed", help="results folder of the proposed model")
    ui.add_argument("--baseline", nargs="*", help="results folder(s) of the baseline run(s)")
    ui.add_argument("--port", type=int, default=0, help="port on 127.0.0.1 (default: any free port)")
    ui.add_argument("--no-browser", action="store_true", help="print the address without opening a browser")
    ui.set_defaults(func=lambda a: __import__("enfilade.ui.server", fromlist=["serve"]).serve(
        a.project, a.proposed, a.baseline, a.port, not a.no_browser))

    pc = sub.add_parser("precheck", help="check IDF files before simulating (run period, design days, outputs)")
    pc.add_argument("idf", nargs="+", help="IDF file(s)")
    pc.add_argument("-v", "--verbose", action="store_true", help="also list the checks that passed")
    pc.set_defaults(func=cmd_precheck)

    if argv is None and len(sys.argv) == 1:
        argv = ["ui"]            # started with no arguments (for example by double-click): open the interface
    a = ap.parse_args(argv)
    if a.cmd == "check" and not a.html and not a.json and not a.package and not a.fix:
        a.html = "enfilade.html"
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
