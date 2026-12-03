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
# 2016 and 2019: Table G3.9.1, the motor table of the fixed baseline (G3.1.2.9 takes the efficiency of the
# next motor size above the brake horsepower). All 19 rows compared with the I-P text of both editions.
MOTOR_EFF_FIXED = {1: 82.5, 1.5: 84.0, 2: 84.0, 3: 87.5, 5: 87.5, 7.5: 89.5, 10: 89.5, 15: 91.0, 20: 91.0,
                   25: 92.4, 30: 92.4, 40: 93.0, 50: 93.0, 60: 93.6, 75: 94.1, 100: 94.5, 125: 94.5, 150: 95.0,
                   200: 95.0}

# Baseline opaque assembly maximum U-factors, nonresidential, W/m2-K, by climate zone number 1-8.
# Roof: insulation entirely above deck. Wall: steel-framed, above grade.
ENVELOPE_2010 = {
    "roof": {1: 0.360, 2: 0.273, 3: 0.273, 4: 0.273, 5: 0.273, 6: 0.273, 7: 0.273, 8: 0.273},
    "wall": {1: 0.705, 2: 0.705, 3: 0.479, 4: 0.365, 5: 0.365, 6: 0.365, 7: 0.365, 8: 0.365},
}
# 2016 and 2019: Tables G3.4-1 to G3.4-8 (G3.4-1 covers climate zones 0 and 1). The standard's I-P
# U-factors, Btu/h-ft2-F, converted here; compared with the I-P text of both editions, which agree.
_SI = 5.678263
_ROOF_IP = {**{z: 0.063 for z in range(0, 8)}, 8: 0.048}                    # insulation entirely above deck
_WALL_IP = {0: 0.124, 1: 0.124, 2: 0.124, 3: 0.124, 4: 0.124, 5: 0.084, 6: 0.084, 7: 0.064, 8: 0.064}  # steel-framed
_WALL_RES_IP = {0: 0.124, 1: 0.124, 2: 0.124, 3: 0.084, 4: 0.064, 5: 0.064, 6: 0.064, 7: 0.064, 8: 0.055}
ENVELOPE_FIXED = {
    "roof": {z: round(u * _SI, 3) for z, u in _ROOF_IP.items()},
    "wall": {z: round(u * _SI, 3) for z, u in _WALL_IP.items()},
}
# The residential column of the same tables (the roof values are the same as nonresidential).
ENVELOPE_FIXED_RESIDENTIAL = {
    "roof": dict(ENVELOPE_FIXED["roof"]),
    "wall": {z: round(u * _SI, 3) for z, u in _WALL_RES_IP.items()},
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
# 2016 and 2019: Table G3.8 (Table G3.1 #6), all 32 rows compared with the I-P text of both editions.
# The table has one row for hotels and motels; "hotel" and "motel" are kept as names for it, and
# "religious building" for the row the table calls religious facility.
LPD_BUILDING_FIXED = {
    "automotive facility": 0.90, "convention center": 1.20, "courthouse": 1.20,
    "dining: bar lounge/leisure": 1.30, "dining: cafeteria/fast food": 1.40, "dining: family": 1.60,
    "dormitory": 1.00, "exercise center": 1.00, "fire station": 1.00, "gymnasium": 1.10,
    "health-care clinic": 1.00, "hospital": 1.20, "hotel/motel": 1.09, "hotel": 1.09, "motel": 1.09,
    "library": 1.30, "manufacturing facility": 1.17, "motion picture theater": 1.20, "multifamily": 0.70,
    "museum": 1.10, "office": 1.00, "parking garage": 0.30, "penitentiary": 1.00,
    "performing arts theater": 1.60, "police station": 1.00, "post office": 1.10,
    "religious facility": 1.30, "religious building": 1.30, "retail": 1.50, "school/university": 1.20,
    "sports arena": 1.10, "town hall": 1.10, "transportation": 1.00, "warehouse": 0.80, "workshop": 1.40,
}

# Baseline vertical fenestration as a percentage of gross above-grade wall area, by building area type.
# 2016 and 2019: Table G3.1.1-1 (Table G3.1 #5(c)); identical in both editions. Types not listed use the
# proposed percentage or 40%, whichever is smaller.
WWR_BY_TYPE_FIXED = {
    "grocery store": 7.0, "healthcare (outpatient)": 21.0, "hospital": 27.0, "hotel/motel (75 rooms or fewer)": 24.0,
    "hotel/motel (more than 75 rooms)": 34.0, "office (5,000 ft2 or less)": 19.0,
    "office (5,000 to 50,000 ft2)": 31.0, "office (more than 50,000 ft2)": 40.0,
    "restaurant (quick service)": 34.0, "restaurant (full service)": 24.0, "retail (stand alone)": 11.0,
    "retail (strip mall)": 20.0, "school (primary)": 22.0, "school (secondary and university)": 22.0,
    "warehouse (nonrefrigerated)": 6.0,
}
WWR_NOT_LISTED = "not listed in the table"

# Baseline pump power, W per gpm of design flow. The same in 2010, 2016 and 2019:
#   hot water 19 (G3.1.3.5), 14 where the heat is purchased (exception to G3.1.3.5);
#   chilled water 22 in total (G3.1.3.10; from 2016 written as 9 primary + 13 secondary), 16 where chilled
#   water is purchased (exception to G3.1.3.10); condenser water 19 (G3.1.3.11).
# From 2016 a computer-room System 11 with a fluid economizer adds 3 W/gpm; that case is not encoded.
PUMP_W_PER_GPM = {"chilled": 22.0, "condenser": 19.0, "hot": 19.0, "purchased_chilled": 16.0, "purchased_hot": 14.0}
