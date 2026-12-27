"""Shared test set-up.

The tests do not need a display. Thus, this file replaces the GUI library
and the WiRE reader with empty stand-in modules if Python cannot import them
(for example, if the package or tkinter is not installed).
"""
import importlib
import sys
from unittest import mock

import matplotlib
import numpy as np
import pandas as pd
import pytest

matplotlib.use("Agg")

for _name in ("PySimpleGUI", "FreeSimpleGUI", "renishawWiRE"):
    try:
        importlib.import_module(_name)
    except ImportError:
        sys.modules[_name] = mock.MagicMock(name=_name)


WAVES = np.linspace(100.0, 1800.0, 40)
NX, NY = 8, 6  # map size: 48 spectra


def _spectrum(x, rng):
    """Return one spectrum. The peak position is different for the left and right half of the map."""
    centre = 600.0 if x < NX // 2 else 1200.0
    return np.exp(-((WAVES - centre) / 50.0) ** 2) + rng.normal(0.0, 0.01, WAVES.size)


@pytest.fixture
def raman_txt(tmp_path):
    """Write a map file in the Raman software export format (.txt). Return its path."""
    rng = np.random.default_rng(0)
    rows = []
    for x in range(NX):
        for y in range(NY):
            for wave, intensity in zip(WAVES, _spectrum(x, rng)):
                rows.append((float(x), float(y), wave, intensity))
    data = np.array(rows)
    frame = pd.DataFrame({
        "#X": data[:, 0], "Unnamed: 1": data[:, 1], "#Y": data[:, 2], "Unnamed: 3": data[:, 3],
        "#Wave": np.nan, "Unnamed: 5": np.nan, "#Intensity": np.nan,
    })
    path = tmp_path / "map.txt"
    frame.to_csv(path, sep="\t", index=False)
    return path


@pytest.fixture
def converted(raman_txt):
    """Return the converted map as a DataFrame (one row for each spectrum)."""
    from lib.filehndl import convert_csv

    frame, stat = convert_csv(str(raman_txt))
    assert stat == 0
    return frame
