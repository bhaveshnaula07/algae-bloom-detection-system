import json

from sensor_node.pi_node import CAL_PATH, convert


def test_default_calibration_gives_plausible_clear_water():
    cal = json.loads(CAL_PATH.read_text())
    ph, turb, do = convert([2.5, 4.2, 1.3], cal)   # volts: pH probe ~neutral, clear water, ~air-saturated DO
    assert 6.5 < ph < 7.5 and turb < 50 and 5 < do < 12
