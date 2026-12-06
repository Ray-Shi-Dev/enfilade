# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""enfilade: checks the finished EnergyPlus runs of a LEED / ASHRAE 90.1 Appendix G energy model.

The aim is one path from the drawings to the reply to review comments, where the program drafts
each step, shows where every number came from, and a person approves. What works today starts at
finished EnergyPlus runs: it reports what a reviewer is likely to flag, with evidence, causes and
fixes, and produces the figures to submit. docs/PLAN.md lists what is built and what is planned.
"""

__version__ = "0.5.1"
