# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""Numbers shared by rule packs. Values are data taken from the standards' tables; no table text is
reproduced. Units are inch-pound where the standard's formulas are written that way."""

from __future__ import annotations

# Baseline fan motor efficiency (%), totally enclosed fan-cooled, 4 poles (1800 rpm), by motor horsepower.
# 2010: the motor table of Section 10 referenced by G3.1.2.10.
MOTOR_EFF_2010 = {1: 85.5, 1.5: 86.5, 2: 86.5, 3: 89.5, 5: 89.5, 7.5: 91.7, 10: 91.7, 15: 92.4, 20: 93.0,
                  25: 93.6, 30: 93.6, 40: 94.1, 50: 94.5, 60: 95.0, 75: 95.4, 100: 95.4, 125: 95.4, 150: 95.8,
                  200: 96.2, 250: 96.2, 300: 96.2, 350: 96.2, 400: 96.2, 450: 96.2, 500: 96.2}
# 2016 and later: the fixed-baseline motor table (same values as the 90.1-2004 motor table).
MOTOR_EFF_FIXED = {1: 82.5, 1.5: 84.0, 2: 84.0, 3: 87.5, 5: 87.5, 7.5: 89.5, 10: 89.5, 15: 91.0, 20: 91.0,
                   25: 92.4, 30: 92.4, 40: 93.0, 50: 93.0, 60: 93.6, 75: 94.1, 100: 94.5, 125: 94.5, 150: 95.0,
                   200: 95.0}

# Baseline opaque assembly maximum U-factors, nonresidential, W/m2-K, by climate zone number 1-8.
# Roof: insulation entirely above deck. Wall: steel-framed, above grade.
ENVELOPE_2010 = {
    "roof": {1: 0.360, 2: 0.273, 3: 0.273, 4: 0.273, 5: 0.273, 6: 0.273, 7: 0.273, 8: 0.273},
    "wall": {1: 0.705, 2: 0.705, 3: 0.479, 4: 0.365, 5: 0.365, 6: 0.365, 7: 0.365, 8: 0.365},
}
ENVELOPE_FIXED = {
    "roof": {0: 0.360, 1: 0.360, 2: 0.360, 3: 0.360, 4: 0.360, 5: 0.360, 6: 0.360, 7: 0.360, 8: 0.273},
    "wall": {0: 0.705, 1: 0.705, 2: 0.705, 3: 0.705, 4: 0.705, 5: 0.479, 6: 0.479, 7: 0.365, 8: 0.365},
}

# Baseline interior lighting power density, Building Area Method, W/ft2.
LPD_BUILDING_2010 = {
    "automotive facility": 0.82, "convention center": 1.08, "courthouse": 1.05,
    "dining: bar lounge/leisure": 0.99, "dining: cafeteria/fast food": 0.90, "dining: family": 0.89,
    "dormitory": 0.61, "exercise center": 0.88, "fire station": 0.71, "gymnasium": 1.00,
    "health-care clinic": 0.87, "hospital": 1.21, "hotel": 1.00, "library": 1.18,
    "manufacturing facility": 1.11, "motel": 0.88, "motion picture theater": 0.83, "multifamily": 0.60,
    "museum": 1.06, "office": 0.90, "parking garage": 0.25, "penitentiary": 0.97,
    "performing arts theater": 1.39, "police station": 0.96, "post office": 0.87,
    "religious building": 1.05, "retail": 1.40, "school/university": 0.99, "sports arena": 0.78,
    "town hall": 0.92, "transportation": 0.77, "warehouse": 0.66, "workshop": 1.20,
}
LPD_BUILDING_FIXED = {
    "automotive facility": 0.9, "convention center": 1.2, "courthouse": 1.2,
    "dining: bar lounge/leisure": 1.3, "dining: cafeteria/fast food": 1.4, "dining: family": 1.6,
    "dormitory": 1.0, "exercise center": 1.0, "gymnasium": 1.1, "health-care clinic": 1.0, "hospital": 1.2,
    "hotel": 1.0, "library": 1.3, "manufacturing facility": 1.3, "motel": 1.0, "motion picture theater": 1.2,
    "multifamily": 0.7, "museum": 1.1, "office": 1.0, "parking garage": 0.3, "penitentiary": 1.0,
    "performing arts theater": 1.6, "police station": 1.0, "fire station": 1.0, "post office": 1.1,
    "religious building": 1.3, "retail": 1.5, "school/university": 1.2, "sports arena": 1.1, "town hall": 1.1,
    "transportation": 1.0, "warehouse": 0.8, "workshop": 1.4,
}

# Baseline pump power, W per gpm of design flow.
PUMP_W_PER_GPM = {"chilled": 22.0, "condenser": 19.0, "hot": 19.0}
