# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""ASHRAE 90.1-2010 Appendix G (referenced by LEED v4). Tables encoded from the 2010 text."""

from . import RulePack
from .tables import ENVELOPE_2010, LPD_BUILDING_2010, MOTOR_EFF_2010, PUMP_W_PER_GPM

PACK = RulePack(
    edition="2010",
    title="ASHRAE 90.1-2010 Appendix G",
    leed="LEED v4",
    clause_family="2010",
    fixed_baseline=False,
    verified=True,
    params={
        "skylight_cap_pct": 5.0,
        "fan_section": "G3.1.2.10 and Table G3.1.2.9",
        "motor_efficiency": MOTOR_EFF_2010,
        "envelope": ENVELOPE_2010,
        "envelope_tables": "Table G3.1 #5(b) and Tables 5.5-1 to 5.5-8",
        "envelope_zone0_as": 1,
        "lpd_building": LPD_BUILDING_2010,
        "lpd_tables": "Table G3.1 #6 and Table 9.5.1",
        "pump_w_per_gpm": PUMP_W_PER_GPM,
        "pump_sections": {"chilled": "G3.1.3.10", "condenser": "G3.1.3.11", "hot": "G3.1.3.5"},
        "improvement_metric": "percent",   # % cost saving against the baseline
    },
)
