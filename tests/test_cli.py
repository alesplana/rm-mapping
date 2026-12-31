"""End-to-end tests for cli.py. Each test starts cli.py in a new Python process."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]


def _write_map(path, nx=8, ny=6):
    """Write a synthetic map in the .txt export format. The two halves have different peaks."""
    rng = np.random.default_rng(1)
    waves = np.linspace(100.0, 1800.0, 40)
    rows = []
    for x in range(nx):
        peak = np.exp(-((waves - (600.0 if x < nx // 2 else 1200.0)) / 50.0) ** 2)
        for y in range(ny):
            for wave, value in zip(waves, peak + rng.normal(0.0, 0.01, waves.size)):
                rows.append((x, y, wave, value))
    data = np.array(rows, dtype=float)
    pd.DataFrame({
        "#X": data[:, 0], "Unnamed: 1": data[:, 1], "#Y": data[:, 2], "Unnamed: 3": data[:, 3],
        "#Wave": np.nan, "Unnamed: 5": np.nan, "#Intensity": np.nan,
    }).to_csv(path, sep="\t", index=False)


def _cli(*args):
    return subprocess.run([sys.executable, str(REPO / "cli.py"), *map(str, args)],
                          cwd=REPO, capture_output=True, text=True)


def test_explore_writes_scree_plot_and_k_graph(tmp_path):
    _write_map(tmp_path / "map.txt")

    proc = _cli("explore", tmp_path / "map.txt", "--components", 3, "--save-converted")

    assert proc.returncode == 0, proc.stderr
    assert (tmp_path / "map.scree.svg").is_file()
    assert (tmp_path / "map.pc3.k-graph.svg").is_file()
    assert pd.read_csv(tmp_path / "map.converted.csv").shape == (48, 43)


def test_run_writes_cluster_table(tmp_path):
    _write_map(tmp_path / "map.txt")
    out = tmp_path / "results"

    proc = _cli("run", tmp_path / "map.txt", "-n", 3, "-k", 2, "--no-figures", "-o", out)

    assert proc.returncode == 0, proc.stderr
    table = pd.read_csv(out / "map.map-k2.csv")
    assert len(table) == 48
    assert set(table["cluster"]) == {0, 1}
    left = table.loc[table["x"] < 4, "cluster"]
    right = table.loc[table["x"] >= 4, "cluster"]
    assert left.nunique() == 1 and right.nunique() == 1 and left.iloc[0] != right.iloc[0]


def test_incorrect_file_gives_exit_status_1(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("a,b,c\n1,2,3\n")

    proc = _cli("run", bad, "-n", 3, "-k", 2)

    assert proc.returncode == 1
    assert "cannot read" in proc.stderr


def test_wrong_number_of_colours_gives_exit_status_2(tmp_path):
    _write_map(tmp_path / "map.txt")

    proc = _cli("run", tmp_path / "map.txt", "-n", 3, "-k", 3, "--colors", "#ff0000,#00ff00")

    assert proc.returncode == 2
    assert "one colour for each" in proc.stderr
