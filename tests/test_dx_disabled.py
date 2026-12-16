# SPDX-License-Identifier: AGPL-3.0-or-later
"""Regression test for the F08 always-unavailable cooling coil."""

import pytest

from enfilade.model import ModelRun
from enfilade.rules import unmet
from synth import SynthSql


@pytest.mark.parametrize("schedule,second_coil,expected", [
    ("Schedule:Constant, Coil Avail, , 0;", False, unmet.NO_DELIVERY),
    ("Schedule:Constant, Coil Avail, , 1;", False, unmet.SYSTEM_OFF),
    ("Schedule:Constant, Different Name, , 0;", False, unmet.SYSTEM_OFF),
    ("Schedule:Constant, Coil Avail, , 0;", True, unmet.SYSTEM_OFF),
])
def test_zone_cooling_does_not_prove_single_dx_coil_ran(tmp_path, schedule, second_coil, expected):
    s = SynthSql(str(tmp_path / "eplusout.sql"), hours=3)
    for col, v in {"Zone Name": "Z1", "Airloop Name": "Loop", "Terminal Unit Name": "Terminal",
                   "Terminal Unit Type": "AirTerminal:SingleDuct:ConstantVolume:NoReheat"}.items():
        s.tab("HVACTopology", "Air Loop Demand Side Component Arrangement", "1", col, v)
    for row, name in enumerate(["DX", "Another DX"] if second_coil else ["DX"], 1):
        for col, v in {"Airloop Name": "Loop", "Component Name": name,
                       "Component Type": "Coil:Cooling:DX:SingleSpeed"}.items():
            s.tab("HVACTopology", "Air Loop Supply Side Component Arrangement", str(row), col, v)
    s.variable(unmet.VAR_C, "Z1", [1, 1, 0])
    s.variable(unmet.VAR_QC, "Z1", [0, 0, 473])
    s.close()
    (tmp_path / "in.idf").write_text("Coil:Cooling:DX:SingleSpeed, DX, Coil Avail;\n" + schedule)
    model = ModelRun.load(str(tmp_path), "proposed")
    diagnosis, = unmet._diagnose(model, unmet.UnmetStats(None, None, None, 2, 0, 2, [], True), 1)
    assert diagnosis.cause == expected
    if expected == unmet.NO_DELIVERY:
        assert "0" in diagnosis.evidence[1]
        assert "coil" in diagnosis.evidence[1].lower()
