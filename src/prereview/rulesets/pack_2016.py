# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""ASHRAE 90.1-2016 Appendix G (referenced by LEED v4.1 and the LEED v4 2024 energy update).

From this edition on the baseline is fixed: its envelope, lighting and motor values stay at the level of
90.1-2004, and compliance is shown with the Performance Cost Index. The table values here come from
the 90.1-2004 tables that the fixed baseline reproduces; they have not been compared line by line with
the 2016 text yet, so the pack is not marked verified."""

from . import RulePack
from .tables import ENVELOPE_FIXED, LPD_BUILDING_FIXED, MOTOR_EFF_FIXED, PUMP_W_PER_GPM

PARAMS = {
    "skylight_cap_pct": 3.0,
    "fan_section": "G3.1.2.9 and Table G3.1.2.9",
    "motor_efficiency": MOTOR_EFF_FIXED,
    "envelope": ENVELOPE_FIXED,
    "envelope_tables": "Table G3.1 #5(b) and Tables G3.4-1 to G3.4-8",
    "lpd_building": LPD_BUILDING_FIXED,
    "lpd_tables": "Table G3.1 #6 and Table G3.8",
    "pump_w_per_gpm": PUMP_W_PER_GPM,
    "pump_sections": {"chilled": "G3.1.3.10", "condenser": "G3.1.3.11", "hot": "G3.1.3.5"},
    "improvement_metric": "pci",       # Performance Cost Index against its target
}

PACK = RulePack(
    edition="2016",
    title="ASHRAE 90.1-2016 Appendix G",
    leed="LEED v4.1; LEED v4 projects registered from 1 March 2024",
    clause_family="2016",
    fixed_baseline=True,
    verified=False,
    params=PARAMS,
    notes=("Envelope, lighting and motor tables are taken from the 90.1-2004 values that the fixed baseline "
           "reproduces and are pending a line-by-line check against the 2016 text.",),
)
