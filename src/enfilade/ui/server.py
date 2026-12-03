# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""The local interface server.

It listens on 127.0.0.1 only, on a random free port, and every request must carry the token generated
at start-up and a Host header naming this machine. It makes no outbound connection. The page it serves
is a single self-contained file: no fonts, scripts or images are fetched from anywhere.
"""

from __future__ import annotations

import json
import os
import pkgutil
import secrets
import string
import tempfile
import threading
import time
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

from .. import __version__, api, package
from ..rules.base import FAIL, REVIEW, Context, Finding
from ..rulesets.tables import WWR_NOT_LISTED
from . import geometry, strings
from .project import FACTS, STATES, ProjectFile, climate_zones

PROJECT_FILE = "project.prj.json"


class Session:
    """What the interface is working on. One per server."""

    def __init__(self, project: Optional[ProjectFile] = None):
        self.project = project or ProjectFile()
        self.lock = threading.Lock()
        self.ctx: Optional[Context] = None
        self.findings: List[Finding] = []
        self.pkg: Optional[Dict[str, Any]] = None

    # ------------------------------------------------------------------ project
    def state(self) -> Dict[str, Any]:
        from ..rulesets import get_pack
        p = self.project
        defs = {k: dict(v) for k, v in FACTS.items()}
        defs["climate_zone"]["choices"] = climate_zones(p.value("edition", "2010"))
        try:
            pack = get_pack(p.value("edition", "2010"))
            defs["lighting_building_type"]["choices"] = sorted(pack.param("lpd_building", {}))
            wwr = pack.param("wwr_by_type", {})
            defs["wwr_building_type"]["choices"] = (list(wwr) + [WWR_NOT_LISTED]) if wwr else []
        except ValueError:
            pass
        return {"version": __version__, "project_path": p.path or "", "facts": {k: f.to_dict() for k, f in p.facts.items()},
                "fact_defs": defs, "states": list(STATES), "open_facts": p.open_facts(),
                "runs": {"proposed": p.proposed, "baselines": p.baselines}, "language": p.language,
                "home": os.path.expanduser("~"), "reviewed": self.pkg is not None, "signoff": p.signoff}

    def _autosave(self) -> None:
        if self.project.path:
            self.project.save()

    def set_fact(self, d: Dict[str, Any]) -> Dict[str, Any]:
        self.project.set_fact(d["key"], d.get("value"), d.get("state", "to_confirm"), d.get("source", ""),
                              d.get("by", ""))
        self._autosave()
        return self.state()

    def set_runs(self, d: Dict[str, Any]) -> Dict[str, Any]:
        proposed = (d.get("proposed") or "").strip()
        baselines = [b.strip() for b in d.get("baselines", []) if b and b.strip()]
        for path in [proposed] + baselines:
            if path and not is_run(path):
                raise ValueError(f"No EnergyPlus results (eplusout.sql or eplusout.err) in {path}")
        p = self.project
        if proposed and not p.path:
            candidate = os.path.join(os.path.dirname(os.path.abspath(proposed)), PROJECT_FILE)
            if os.path.isfile(candidate):
                self.project = p = ProjectFile.load(candidate)   # carry on where this project left off
            else:
                p.path = candidate
        p.proposed, p.baselines = proposed, baselines
        if "edition" not in p.facts and proposed:
            p.set_fact("edition", "2010")       # shown as "to confirm": a default is never applied silently
        if "name" not in p.facts and proposed:
            p.set_fact("name", os.path.basename(os.path.dirname(os.path.abspath(proposed))) or "Project")
        self._autosave()
        self.pkg = None
        return self.state()

    def set_language(self, d: Dict[str, Any]) -> Dict[str, Any]:
        self.project.language = str(d.get("language", ""))[:8]
        self._autosave()
        return {"ok": True}

    # ------------------------------------------------------------------ review
    def review(self) -> Dict[str, Any]:
        p = self.project
        if not p.proposed:
            raise ValueError("Choose the folder of the proposed model's results first.")
        if self.ctx is not None:
            for m in self.ctx.models:
                if m.sql is not None:
                    m.sql.close()
        self.ctx, self.findings = api.review(p.proposed, p.baselines, p.to_project_info())
        self.pkg = package.build(self.ctx, self.findings)
        return self.payload()

    def payload(self) -> Dict[str, Any]:
        if self.ctx is None or self.pkg is None:
            raise ValueError("Nothing has been reviewed yet.")
        ctx, p = self.ctx, self.project
        findings = []
        zone_hours: Dict[str, Dict[str, float]] = {}
        for i, f in enumerate(self.findings):
            s = strings.for_rule(f.rule_id)
            d = f.to_dict()
            d.update(id=f"F{i + 1:03d}", title_zh=s.get("zh", ""), why_en=s.get("why_en", ""), why_zh=s.get("why_zh", ""),
                     where=f.data.get("where", {}), fixable=bool(f.data.get("fixable")))
            d.pop("data", None)
            findings.append(d)
            if f.rule_id == "UMLH-300" and f.data.get("zone_hours"):
                zone_hours[f.model or "Proposed"] = {z.upper(): round(h + c, 1) for z, h, c in f.data["zone_hours"]}
        problem_zones: Dict[str, List[str]] = {}
        zone_names = {z.name.upper() for z in ctx.proposed.sql.zones()} if ctx.proposed.sql else set()
        for d in findings:
            if d["status"] in (FAIL, REVIEW):
                text = (d["message"] + " " + " ".join(d["objects"])).upper()
                for z in zone_names:
                    if z in text:
                        problem_zones.setdefault(z, []).append(d["id"])
        models = []
        from ..rules.baseline import classify_systems
        for m in ctx.models:
            systems = []
            if m.sql is not None and m.completed:
                try:
                    for key, (zones, desc, _) in classify_systems(m).items():
                        systems.append({"system": str(key), "description": desc, "zones": len(zones)})
                except Exception:      # a model without HVAC topology still gets its card
                    systems = []
            models.append({"label": m.label, "role": m.role, "completed": bool(m.completed),
                           "area": m.total_area() if m.sql else None, "zones": len(m.sql.zones()) if m.sql else 0,
                           "weather": m.weather() if m.sql else "", "systems": systems,
                           "north": _north(m),
                           "has_idf": m.idf is not None})
        assumed = [{"key": k, **p.facts[k].to_dict()} for k in p.open_facts()]
        pkg = self.pkg
        for it in pkg["signoff"]:
            saved = p.signoff.get(it["id"] + "|" + it["what"][:60])
            if saved:
                it.update(saved)
        return {"summary": {s: sum(1 for f in self.findings if f.status == s) for s in ("FAIL", "REVIEW", "PASS", "INFO", "SKIPPED")},
                "findings": findings, "zone_hours": zone_hours, "problem_zones": problem_zones,
                "geometry": geometry.building(ctx.proposed.idf), "models": models, "assumed": assumed,
                "edition": ctx.pack.title, "leed": ctx.pack.leed, "pack_verified": ctx.pack.verified,
                "package": {k: pkg[k] for k in ("flags", "performance", "energy", "unmet", "signoff", "summary", "ready")},
                "calculator_map": [list(x) for x in package.CALCULATOR_MAP]}

    def signoff(self, d: Dict[str, Any]) -> Dict[str, Any]:
        if self.pkg is None:
            raise ValueError("Nothing has been reviewed yet.")
        item = next((it for it in self.pkg["signoff"] if it["id"] == d.get("id")), None)
        if item is None:
            raise ValueError("Unknown sign-off item.")
        decision = d.get("decision", "")
        if decision not in ("", "accept", "not adopted"):
            raise ValueError("Decision must be accept or not adopted.")
        if decision == "not adopted" and not (d.get("reason") or "").strip():
            raise ValueError("A reason is required when an item is not adopted.")
        import datetime
        rec = {"decision": decision, "reason": (d.get("reason") or "").strip(), "by": (d.get("by") or "").strip(),
               "date": datetime.date.today().isoformat() if decision else ""}
        item.update(rec)
        self.project.signoff[item["id"] + "|" + item["what"][:60]] = rec
        self._autosave()
        return {"ok": True, "item": item}

    def export(self) -> Dict[str, Any]:
        if self.ctx is None or self.pkg is None:
            raise ValueError("Nothing has been reviewed yet.")
        base = os.path.dirname(self.project.path) if self.project.path else os.path.abspath(self.project.proposed)
        out = os.path.join(base, "enfilade-package")
        os.makedirs(out, exist_ok=True)
        package.to_xlsx(self.pkg, os.path.join(out, "submittal.xlsx"))
        with open(os.path.join(out, "submittal.html"), "w", encoding="utf-8") as fh:
            fh.write(package.to_html(self.pkg))
        from ..report.html import render
        with open(os.path.join(out, "review.html"), "w", encoding="utf-8") as fh:
            fh.write(render(self.ctx, self.findings))
        with open(os.path.join(out, "signoff.json"), "w", encoding="utf-8") as fh:
            json.dump({"project": self.pkg["project"], "items": self.pkg["signoff"]}, fh, indent=1, ensure_ascii=False)
        return {"folder": out, "files": ["submittal.xlsx", "submittal.html", "review.html", "signoff.json"]}



def log_path() -> str:
    """Where unexpected errors are written: a file on this computer, never sent anywhere."""
    for folder in (os.path.join(os.path.expanduser("~"), ".enfilade"), tempfile.gettempdir()):
        try:
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, "enfilade.log")
            with open(path, "a", encoding="utf-8"):
                pass
            return path
        except OSError:
            continue
    return ""


def log_error(where: str, exc: BaseException) -> str:
    """Append the full error to the local log and return the log's path ("" when nothing could be written)."""
    path = log_path()
    if path:
        try:
            if os.path.getsize(path) > 2_000_000:          # keep the file small: start again
                open(path, "w", encoding="utf-8").close()
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(f"\n--- {time.strftime('%Y-%m-%d %H:%M:%S')} enfilade {__version__} {where}\n")
                fh.write("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
        except OSError:
            return ""
    return path


def unexpected(where: str, exc: BaseException) -> Dict[str, Any]:
    """The reply for an error the program did not foresee: what happened, in plain words, and where the details are."""
    path = log_error(where, exc)
    text = f"Something went wrong inside enfilade while handling {where}: {type(exc).__name__}: {exc}."
    text += f" The details are in {path} on this computer; nothing was sent anywhere." if path else ""
    return {"error": text, "unexpected": True, "log": path}


def _north(model) -> float:
    """Degrees the model is turned clockwise from true north (the Building object's North Axis)."""
    try:
        return float(model.general().get("North Axis Angle") or 0.0) if model.sql else 0.0
    except (TypeError, ValueError):
        return 0.0


def is_run(path: str) -> bool:
    """True when the folder holds EnergyPlus results (an .sql or .err output file)."""
    try:
        names = os.listdir(path)
    except OSError:
        return False
    return any(n.lower().endswith(("out.sql", "out.err")) or n.lower() in ("eplusout.sql", "eplusout.err")
               for n in names)


def browse(path: str) -> Dict[str, Any]:
    """Folders under ``path`` for the folder picker. Names only; no file contents are read."""
    if not path:
        if os.name == "nt":
            drives = [f"{c}:\\" for c in string.ascii_uppercase if os.path.isdir(f"{c}:\\")]
            return {"path": "", "parent": "", "dirs": [{"name": d, "path": d, "is_run": False} for d in drives],
                    "is_run": False}
        path = os.path.expanduser("~")
    path = os.path.abspath(path)
    dirs = []
    try:
        names = sorted(os.listdir(path), key=str.lower)
    except OSError as exc:
        raise ValueError(f"Cannot open {path}: {exc.strerror}")
    for name in names:
        full = os.path.join(path, name)
        if name.startswith(".") or not os.path.isdir(full):
            continue
        dirs.append({"name": name, "path": full, "is_run": is_run(full)})
    parent = os.path.dirname(path)
    return {"path": path, "parent": "" if parent == path and os.name == "nt" else (parent if parent != path else ""),
            "dirs": dirs[:500], "is_run": is_run(path)}


def make_handler(session: Session, token: str):
    page = pkgutil.get_data("enfilade.ui", "app.html").decode("utf-8").replace("__TOKEN__", token) \
        .replace("__VERSION__", __version__)

    class Handler(BaseHTTPRequestHandler):
        server_version = "enfilade"

        def log_message(self, *args):  # quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str = "application/json; charset=utf-8", extra=None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
                             "img-src data:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj: Any, code: int = 200):
            self._send(code, json.dumps(obj, default=str, ensure_ascii=False).encode("utf-8"))

        def _local(self) -> bool:
            host = (self.headers.get("Host") or "").split(":")[0]
            return host in ("127.0.0.1", "localhost")

        def _authorised(self, query) -> bool:
            given = self.headers.get("X-Token") or (query.get("t") or [""])[0]
            return self._local() and secrets.compare_digest(given, token)

        def do_GET(self):
            url = urlparse(self.path)
            q = parse_qs(url.query)
            if not self._local():
                return self._send(403, b"forbidden", "text/plain")
            if url.path == "/font.woff2":        # the interface typeface, shipped with the program
                return self._send(200, pkgutil.get_data("enfilade.ui", "InstrumentSans.woff2"), "font/woff2",
                                  {"Cache-Control": "max-age=86400"})
            if url.path == "/":
                if not secrets.compare_digest((q.get("t") or [""])[0], token):
                    return self._send(403, b"Open the address printed by enfilade (it carries a one-time key).",
                                      "text/plain")
                return self._send(200, page.encode("utf-8"), "text/html; charset=utf-8")
            if not self._authorised(q):
                return self._json({"error": "forbidden"}, 403)
            try:
                with session.lock:
                    if url.path == "/api/state":
                        return self._json(session.state())
                    if url.path == "/api/browse":
                        return self._json(browse((q.get("path") or [""])[0]))
                    if url.path == "/api/payload":
                        return self._json(session.payload())
                    if url.path == "/api/download":
                        name = os.path.basename((q.get("file") or [""])[0])
                        info = session.export()
                        if name not in info["files"]:
                            return self._json({"error": "unknown file"}, 404)
                        with open(os.path.join(info["folder"], name), "rb") as fh:
                            return self._send(200, fh.read(), "application/octet-stream",
                                              {"Content-Disposition": f'attachment; filename="{name}"'})
            except ValueError as exc:
                return self._json({"error": str(exc)}, 400)
            except (BrokenPipeError, ConnectionError):       # the browser went away; nothing to answer
                return None
            except Exception as exc:                          # never drop the connection without a reply
                return self._json(unexpected(url.path, exc), 500)
            self._json({"error": "not found"}, 404)

        def do_POST(self):
            url = urlparse(self.path)
            # Read the body before answering anything. Replying and closing with the request still
            # unread makes the system reset the connection, and the caller never sees the reply.
            try:
                n = max(0, int(self.headers.get("Content-Length") or 0))
            except ValueError:
                n = 0
            raw = self.rfile.read(min(n, 1_000_000)) if n else b""
            if not self._authorised(parse_qs(url.query)):
                return self._json({"error": "forbidden"}, 403)
            if n > 1_000_000:
                return self._json({"error": "request too large"}, 413)
            try:
                d = json.loads(raw or b"{}")
                routes = {"/api/fact": session.set_fact, "/api/runs": session.set_runs,
                          "/api/language": session.set_language, "/api/signoff": session.signoff,
                          "/api/review": lambda _: session.review(), "/api/export": lambda _: session.export()}
                if url.path not in routes:
                    return self._json({"error": "not found"}, 404)
                with session.lock:
                    return self._json(routes[url.path](d))
            except (ValueError, json.JSONDecodeError) as exc:
                return self._json({"error": str(exc)}, 400)
            except KeyError as exc:
                return self._json({"error": f"The request is missing {exc}."}, 400)
            except (BrokenPipeError, ConnectionError):
                return None
            except Exception as exc:
                return self._json(unexpected(url.path, exc), 500)

    return Handler


def start(session: Optional[Session] = None, port: int = 0):
    """Start the server on 127.0.0.1. Returns (server, url). The caller runs ``server.serve_forever()``."""
    session = session or Session()
    token = secrets.token_urlsafe(24)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(session, token))
    server.daemon_threads = True
    return server, f"http://127.0.0.1:{server.server_address[1]}/?t={token}"


def serve(project: Optional[str] = None, proposed: Optional[str] = None, baselines: Optional[List[str]] = None,
          port: int = 0, open_browser: bool = True) -> int:
    session = Session(ProjectFile.load(project) if project else None)
    if proposed:
        session.set_runs({"proposed": proposed, "baselines": baselines or []})
    server, url = start(session, port)
    print(f"enfilade {__version__} is running on this computer only.\n\n    {url}\n\n"
          f"Keep this window open while you work; close it (or press Ctrl+C) to stop.")
    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0
