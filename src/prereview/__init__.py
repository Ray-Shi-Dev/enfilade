# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""eplus-prereview: find the review comments before the reviewer does.

Reads EnergyPlus outputs for a proposed model and its Appendix G baseline runs and
reports what a LEED / ASHRAE 90.1 reviewer is likely to flag, with evidence and fixes.
"""

__version__ = "0.3.20"
