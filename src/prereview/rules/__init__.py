# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Rule modules. Each exposes check(ctx) -> list[Finding]."""

from __future__ import annotations

from typing import List

from .base import Context, Finding


def run_all(ctx: Context) -> List[Finding]:
    """Run the rule modules that the project's rule pack lists, then attach per-tool fix guidance."""
    from importlib import import_module

    findings: List[Finding] = []
    for name in ctx.pack.modules:
        findings.extend(import_module(f"{__name__}.{name}").check(ctx))
    from ..guidance import attach
    attach(findings)
    return findings
