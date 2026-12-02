"""The robot link's sensor curves: a raw AD reading to centimetres, for each distance sensor model.

The letters the PC sends and the report lines the robot answers with are the letters dialect,
written down once in Software/Links/dialects/letters.md (version 1; proposals 0041 and 0080). Each
robot's own letters are in its profile (rnmap/profile.py).
"""


def ez1_cm(raw):
    """MaxBotix LV-MaxSonar-EZ1 on a 5 V, 8-bit AD port: about 2 inches (5.08 cm) per count."""
    return raw * 5.08


def gp2d12_cm(raw):
    """Sharp GP2D12 (10-80 cm): the usual fit d = 2914 / (adc10 + 5) - 1, with adc10 = 4 x raw.
    Typical part: calibrate yours against a tape measure (the calibration routine does)."""
    return 2914.0 / (4 * raw + 5) - 1


def gp2y0a02_cm(raw):
    """Sharp GP2Y0A02YK0F (20-150 cm): the usual fit d = 9462 / (adc10 - 16.92). Typical part."""
    a = 4 * raw - 16.92
    return 9462.0 / a if a > 0 else 999.0


def gp2y0a41_cm(raw):
    """Sharp GP2Y0A41SK0F (4-30 cm): the usual fit d = 2076 / (adc10 - 11). Typical part:
    calibrate yours against a tape measure."""
    a = 4 * raw - 11
    return 2076.0 / a if a > 0 else 999.0


# model: (beam type, half-angle deg, min m, max m, raw -> cm)
SENSORS = {
    "EZ1": ("cone", 15, 0.15, 6.45, ez1_cm),
    "GP2D12": ("ray", 0, 0.10, 0.80, gp2d12_cm),
    "GP2Y0A02": ("ray", 0, 0.20, 1.50, gp2y0a02_cm),
    "GP2Y0A41": ("ray", 0, 0.04, 0.30, gp2y0a41_cm),
}


def raw_from_cm(model, cm):
    """The inverse, for the simulator speaking robot language."""
    if model == "EZ1":
        return max(0, min(255, round(cm / 5.08)))
    if model == "GP2D12":
        return max(0, min(255, round((2914.0 / (cm + 1) - 5) / 4)))
    if model == "GP2Y0A02":
        return max(0, min(255, round((9462.0 / cm + 16.92) / 4)))
    if model == "GP2Y0A41":
        return max(0, min(255, round((2076.0 / cm + 11) / 4)))
    raise KeyError(model)
