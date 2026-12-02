# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""ASHRAE 90.1-2019 Appendix G (LEED v5 projects registered before 2028).

The baseline rules that prereview checks are the fixed-baseline rules introduced in 2016. What changes
for a project is the Performance Cost Index target: LEED v5 publishes its own building performance
factors, so the target is a project fact (``bpf`` in project.toml), not a table in this pack."""

from . import RulePack
from .pack_2016 import PARAMS

PACK = RulePack(
    edition="2019",
    title="ASHRAE 90.1-2019 Appendix G",
    leed="LEED v5 (registered before 2028)",
    clause_family="2016",
    fixed_baseline=True,
    verified=False,
    params=dict(PARAMS),
    notes=("Uses the fixed-baseline rules of 90.1-2016; pending a line-by-line check against the 2019 text.",
           "LEED v5 replaces the standard's building performance factors with its own; enter the factor that "
           "applies to the project."),
)
