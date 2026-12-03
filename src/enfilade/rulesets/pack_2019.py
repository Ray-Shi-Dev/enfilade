# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Ray Shi
"""ASHRAE 90.1-2019 Appendix G (LEED v5 projects registered before 2028).

The baseline rules that enfilade checks are the fixed-baseline rules introduced in 2016. Every number the
pack uses was compared with the I-P text of the 2019 edition as well (December 2026) and is the same as in
2016: Tables G3.1.1-1, G3.1.1-3, G3.1.2.9, G3.9.1, G3.4-1 to G3.4-8 and G3.8, the skylight limit, and the
pump power paragraphs. (2019 adds Systems 12 and 13 to the constant-volume fan formula; those systems are
not checked.) What changes for a project is the Performance Cost Index target: LEED v5 publishes its own
building performance factors, so the target is a project fact (``bpf`` in project.toml), not a table here."""

from . import RulePack
from .pack_2016 import PARAMS

PACK = RulePack(
    edition="2019",
    title="ASHRAE 90.1-2019 Appendix G",
    leed="LEED v5 (registered before 2028)",
    clause_family="2016",
    fixed_baseline=True,
    verified=True,
    params=dict(PARAMS),
    notes=("Not encoded, so left to a hand check: the semiheated envelope column, Space-by-Space lighting "
           "(Table G3.7), the 3 W/gpm added for a computer-room fluid economizer, and recognising Systems 11 to "
           "13 in a model. Hospital system type is reported as REVIEW: the standard says System 5 or 7 without "
           "giving the dividing line.",
           "LEED v5 replaces the standard's building performance factors with its own; enter the factor that "
           "applies to the project."),
)
