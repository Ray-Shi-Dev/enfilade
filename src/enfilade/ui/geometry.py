# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Building geometry for the 3-D view, read from the IDF's detailed surfaces.

Only what a picture needs: one polygon per surface with its zone and kind. Surfaces given in zone-relative
coordinates are moved by the zone origin (rotation of individual zones is rare and is ignored; the
view is an illustration, never an input to a check).
"""

from __future__ import annotations

from typing import Dict, List, Optional

from ..idf import Idf


def _trailing_vertices(fields: List[str]) -> List[List[float]]:
    nums: List[float] = []
    for v in reversed(fields):
        try:
            nums.append(float(v))
        except (TypeError, ValueError):
            break
    nums.reverse()
    nums = nums[len(nums) % 3:]          # drop a leading vertex count and/or view factor
    return [nums[i:i + 3] for i in range(0, len(nums), 3)]


def building(idf: Optional[Idf]) -> Dict[str, list]:
    """{"surfaces": [{"zone", "kind", "name", "pts"}], "windows": [{"zone", "pts"}]}; empty without an IDF."""
    out: Dict[str, list] = {"surfaces": [], "windows": []}
    if idf is None:
        return out
    relative = False
    rules = idf.first("GlobalGeometryRules")
    if rules is not None:
        relative = rules.get(2, "").strip().upper().startswith("REL")
    origin: Dict[str, List[float]] = {}
    for z in idf.by_class("Zone"):
        try:
            origin[z.name.upper()] = [float(z.get(i) or 0) for i in (2, 3, 4)]
        except ValueError:
            origin[z.name.upper()] = [0.0, 0.0, 0.0]
    parent: Dict[str, str] = {}
    for s in idf.by_class("BuildingSurface:Detailed"):
        pts = _trailing_vertices(s.fields)
        if len(pts) < 3:
            continue
        zone = s.get(3, "").strip()
        o = origin.get(zone.upper(), [0.0, 0.0, 0.0]) if relative else [0.0, 0.0, 0.0]
        kind = s.get(1, "").strip().lower()
        outside = " ".join(s.fields[4:8]).upper()
        if "OUTDOORS" not in outside and "GROUND" not in outside and kind != "floor":
            continue                     # interior partitions only clutter the picture
        parent[s.name.upper()] = zone
        out["surfaces"].append({"zone": zone, "kind": kind, "name": s.name,
                                "pts": [[round(p[i] + o[i], 3) for i in range(3)] for p in pts]})
    for w in idf.by_class("FenestrationSurface:Detailed"):
        pts = _trailing_vertices(w.fields)
        zone = parent.get(w.get(3, "").strip().upper())
        if len(pts) < 3 or zone is None:
            continue
        o = origin.get(zone.upper(), [0.0, 0.0, 0.0]) if relative else [0.0, 0.0, 0.0]
        out["windows"].append({"zone": zone, "pts": [[round(p[i] + o[i], 3) for i in range(3)] for p in pts]})
    return out
