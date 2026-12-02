# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Rule packs: one per ASHRAE 90.1 Appendix G edition.

The engine (loading runs, the rule library in ``prereview.rules``, the reports) knows nothing about a
particular edition. A pack says which rules run for an edition and supplies the numbers, tables and
clause labels those rules need. Supporting a new edition means adding one pack module here.

A pack whose tables were encoded from the edition's own text is ``verified``. A pack that reuses numbers
from another source (for example the 90.1-2004 values that the fixed baseline of 2016 and later is built
on) is not: rules that depend on those numbers then report REVIEW where they would report FAIL, and say
why.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Tuple

RULE_MODULES = ("health", "unmet", "consistency", "baseline", "systems", "envelope", "lighting")


@dataclass(frozen=True)
class RulePack:
    edition: str                       # "2010", "2016", "2019"
    title: str                         # shown in reports
    leed: str                          # LEED versions that reference this edition
    clause_family: str                 # which clause wording the rule library uses: "2010" | "2016"
    fixed_baseline: bool               # 2016+: baseline fixed, compliance by Performance Cost Index
    verified: bool                     # tables checked against this edition's text
    modules: Tuple[str, ...] = RULE_MODULES
    params: Dict[str, Any] = field(default_factory=dict)
    notes: Tuple[str, ...] = ()

    def clause(self, table: Dict[str, str]) -> str:
        """Clause label for this edition from a {family: text} table of the rule library."""
        text = table.get(self.edition) or table.get(self.clause_family) or table.get("2010", "")
        if self.edition not in table and self.clause_family != self.edition:
            text = text.replace(f"90.1-{self.clause_family}", f"90.1-{self.edition}")
        return text

    def param(self, key: str, default: Any = None) -> Any:
        return self.params.get(key, default)


def _load() -> Dict[str, RulePack]:
    from . import pack_2010, pack_2016, pack_2019
    return {p.PACK.edition: p.PACK for p in (pack_2010, pack_2016, pack_2019)}


_PACKS: Dict[str, RulePack] = {}


def packs() -> Dict[str, RulePack]:
    if not _PACKS:
        _PACKS.update(_load())
    return _PACKS


def editions() -> Tuple[str, ...]:
    return tuple(packs())


def get_pack(edition: str) -> RulePack:
    try:
        return packs()[str(edition)]
    except KeyError:
        raise ValueError(f"No rule pack for ASHRAE 90.1-{edition}. Available: {', '.join(editions())}.") from None
