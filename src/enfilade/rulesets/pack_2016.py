# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""ASHRAE 90.1-2016 Appendix G (referenced by LEED v4.1 and the LEED v4 2024 energy update).

From this edition on the baseline is fixed: its envelope, lighting and motor values no longer follow the
edition's prescriptive tables, and compliance is shown with the Performance Cost Index.

Every number this pack uses was compared with the I-P text of the 2016 edition (December 2026):
Table G3.1.1-1 (window percentage), Table G3.1.1-3 (system type), Table G3.1 #5(e) (skylight limit),
G3.1.2.9 and Table G3.1.2.9 (fan power), Table G3.9.1 (motor efficiency), Tables G3.4-1 to G3.4-8 (roof and
steel-framed wall), Table G3.8 (lighting), G3.1.3.5, G3.1.3.10 and G3.1.3.11 (pump power). Two lighting
values were wrong before the comparison and are corrected (hotel/motel, manufacturing facility)."""

from . import RulePack
from .tables import (ENVELOPE_FIXED, ENVELOPE_FIXED_RESIDENTIAL, LPD_BUILDING_FIXED, MOTOR_EFF_FIXED,
                     PUMP_W_PER_GPM, WWR_BY_TYPE_FIXED)

PARAMS = {
    "skylight_cap_pct": 3.0,
    "fan_section": "G3.1.2.9 and Table G3.1.2.9",
    "motor_efficiency": MOTOR_EFF_FIXED,
    "envelope": ENVELOPE_FIXED,
    "envelope_residential": ENVELOPE_FIXED_RESIDENTIAL,
    "envelope_tables": "Table G3.1 #5(b) and Tables G3.4-1 to G3.4-8",
    "lpd_building": LPD_BUILDING_FIXED,
    "lpd_tables": "Table G3.1 #6 and Table G3.8",
    "pump_w_per_gpm": PUMP_W_PER_GPM,
    "pump_sections": {"chilled": "G3.1.3.10", "condenser": "G3.1.3.11", "hot": "G3.1.3.5"},
    "wwr_by_type": WWR_BY_TYPE_FIXED,
    "wwr_table": "Table G3.1 #5(c) and Table G3.1.1-1",
    "improvement_metric": "pci",       # Performance Cost Index against its target
}

PACK = RulePack(
    edition="2016",
    title="ASHRAE 90.1-2016 Appendix G",
    leed="LEED v4.1; LEED v4 projects registered from 1 March 2024",
    clause_family="2016",
    fixed_baseline=True,
    verified=True,
    params=PARAMS,
    notes=("Not encoded, so left to a hand check: the semiheated envelope column, Space-by-Space lighting "
           "(Table G3.7), the 3 W/gpm added for a computer-room fluid economizer, and recognising Systems 11 to "
           "13 in a model. Hospital system type is reported as REVIEW: the standard says System 5 or 7 without "
           "giving the dividing line.",),
)
