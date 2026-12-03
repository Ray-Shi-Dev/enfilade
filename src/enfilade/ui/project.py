# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""The project file: every project fact with where it came from and whether anyone confirmed it.

A fact is never just a value. It has a state:

- ``confirmed``   a person confirmed it, or it was read from the models and a rule verified it
- ``assumed``     a labelled placeholder (for example a system not yet selected); results that rest
                  on it say so
- ``to_confirm``  proposed by the tool or entered without a source; shown as open, never as a fact

and a source: free text that should locate the value (drawing number, sheet, revision, position; a
clause; a calculation). A fact without a source cannot be ``confirmed``.
"""

from __future__ import annotations

import datetime as _dt
import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ..rules.base import ProjectInfo

SCHEMA = 1
STATES = ("confirmed", "assumed", "to_confirm")

# key -> (kind, choices). The interface builds its form from this.
def climate_zones(edition: str = "2010") -> List[str]:
    """The climate zones an edition of 90.1 knows, as its envelope tables name them.

    90.1-2010 Section 5.5.1 refers to Tables 5.5-1 through 5.5-8: zones 1 to 8, no zone 0.
    90.1-2016 and 2019 add Table 5.5-0, "Climate Zone 0 (A,B)". In every edition zones 1 and 2 come as
    A and B, zones 3 to 5 as A, B and C, zone 6 as A and B, and zones 7 and 8 have no letter.
    """
    letters = {0: "AB", 1: "AB", 2: "AB", 3: "ABC", 4: "ABC", 5: "ABC", 6: "AB", 7: "", 8: ""}
    first = 1 if str(edition) == "2010" else 0
    return [f"{n}{l}" for n in range(first, 9) for l in (letters[n] or [""])]


FACTS: Dict[str, Dict[str, Any]] = {
    "name": {"kind": "text"},
    "edition": {"kind": "choice", "choices": ["2010", "2016", "2019"]},
    "building_type": {"kind": "choice", "choices": ["nonresidential", "residential", "retail", "public_assembly",
                                                    "hospital", "heated_only_storage"]},
    "floors_above_grade": {"kind": "int"},
    "heating_source": {"kind": "choice", "choices": ["fossil", "electric"]},
    "climate_zone": {"kind": "choice", "choices": []},              # filled per edition, see climate_zones()
    "lighting_building_type": {"kind": "choice", "choices": []},   # filled from the rule pack
    "wwr_building_type": {"kind": "choice", "choices": []},        # filled from the rule pack (2016 and later)
    "bpf": {"kind": "float"},
    "currency": {"kind": "text"},
    "rate_electricity": {"kind": "float"},
    "rate_natural_gas": {"kind": "float"},
}


@dataclass
class Fact:
    value: Any = None
    state: str = "to_confirm"
    source: str = ""
    by: str = ""
    updated: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return dict(self.__dict__)


@dataclass
class ProjectFile:
    path: Optional[str] = None
    facts: Dict[str, Fact] = field(default_factory=dict)
    proposed: str = ""
    baselines: List[str] = field(default_factory=list)
    signoff: Dict[str, Dict[str, str]] = field(default_factory=dict)   # item id -> {decision, reason, by, date}
    language: str = ""

    # ------------------------------------------------------------------ facts
    def set_fact(self, key: str, value: Any, state: str = "to_confirm", source: str = "", by: str = "") -> Fact:
        if key not in FACTS:
            raise ValueError(f"Unknown project fact: {key}")
        if state not in STATES:
            raise ValueError(f"Unknown state: {state}")
        kind = FACTS[key]["kind"]
        if value in ("", None):
            value = None
        elif kind == "int":
            value = int(value)
        elif kind == "float":
            value = float(value)
        else:
            value = str(value)
        if key == "climate_zone" and value is not None:
            value = value.strip().upper()
            if value[:1] in ("7", "8"):
                value = value[:1]                       # zones 7 and 8 are not divided; "7A" in an older file is zone 7
        if key in ("climate_zone", "edition") and value is not None:
            edition = value if key == "edition" else self.value("edition", "2010")
            zone = value if key == "climate_zone" else self.value("climate_zone")
            if zone and zone not in climate_zones(edition):
                why = ("it has zones 1 to 8 only (Tables 5.5-1 to 5.5-8); zone 0 starts with the 2016 edition"
                       if str(zone).startswith("0") and str(edition) == "2010" else
                       "its zones are " + ", ".join(climate_zones(edition)))
                raise ValueError(f"Climate zone {zone} does not exist in ASHRAE 90.1-{edition}: {why}. "
                                 + ("Change the climate zone first." if key == "edition" else ""))
        source = (source or "").strip()
        if state == "confirmed" and not source:
            raise ValueError("A value can only be confirmed with a source (drawing, sheet, clause or calculation).")
        if value is None:
            self.facts.pop(key, None)
            return Fact()
        f = Fact(value, state, source, by, _dt.date.today().isoformat())
        self.facts[key] = f
        return f

    def value(self, key: str, default: Any = None) -> Any:
        f = self.facts.get(key)
        return default if f is None or f.value is None else f.value

    def open_facts(self) -> List[str]:
        """Keys whose value is assumed or still to confirm."""
        return [k for k, f in self.facts.items() if f.state != "confirmed"]

    def to_project_info(self) -> ProjectInfo:
        rates = {}
        if self.value("rate_electricity") is not None:
            rates["electricity"] = float(self.value("rate_electricity"))
        if self.value("rate_natural_gas") is not None:
            rates["natural gas"] = float(self.value("rate_natural_gas"))
        return ProjectInfo(
            name=self.value("name", "Project"), edition=self.value("edition", "2010"),
            building_type=self.value("building_type"), floors_above_grade=self.value("floors_above_grade"),
            heating_source=self.value("heating_source"), climate_zone=self.value("climate_zone"),
            lighting_building_type=self.value("lighting_building_type"),
            wwr_building_type=self.value("wwr_building_type"), bpf=self.value("bpf"),
            rates=rates, currency=self.value("currency", ""))

    # ------------------------------------------------------------------ file
    def to_dict(self) -> Dict[str, Any]:
        return {"schema": SCHEMA, "facts": {k: f.to_dict() for k, f in self.facts.items()},
                "runs": {"proposed": self.proposed, "baselines": list(self.baselines)},
                "signoff": self.signoff, "language": self.language}

    def save(self, path: Optional[str] = None) -> str:
        path = path or self.path
        if not path:
            raise ValueError("No path for the project file.")
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=1, ensure_ascii=False)
        os.replace(tmp, path)
        self.path = path
        return path

    @classmethod
    def load(cls, path: str) -> "ProjectFile":
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        if d.get("schema", 0) > SCHEMA:
            raise ValueError("This project file was written by a newer version of enfilade.")
        p = cls(path=path, proposed=d.get("runs", {}).get("proposed", ""),
                baselines=list(d.get("runs", {}).get("baselines", [])), signoff=d.get("signoff", {}),
                language=d.get("language", ""))
        for k, f in d.get("facts", {}).items():
            if k in FACTS:
                p.facts[k] = Fact(f.get("value"), f.get("state", "to_confirm"), f.get("source", ""),
                                  f.get("by", ""), f.get("updated", ""))
        return p
