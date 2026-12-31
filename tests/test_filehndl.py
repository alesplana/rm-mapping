import numpy as np

from lib.filehndl import convert_csv
from tests.conftest import NX, NY, WAVES


def test_txt_export_is_converted_to_one_row_per_spectrum(raman_txt):
    frame, stat = convert_csv(str(raman_txt))

    assert stat == 0
    assert list(frame.columns[:3]) == ["x", "y", "str"]
    assert frame.shape == (NX * NY, 3 + WAVES.size)
    assert frame["str"].iloc[0] == "{}x{}".format(frame["x"].iloc[0], frame["y"].iloc[0])


def test_converted_csv_can_be_opened_again(converted, tmp_path):
    path = tmp_path / "converted.csv"
    converted.to_csv(path, index=False)

    frame, stat = convert_csv(str(path))

    assert stat == 0
    assert frame.shape == converted.shape
    np.testing.assert_allclose(frame.iloc[:, 3:].values, converted.iloc[:, 3:].values)
    assert list(frame['str']) == list(converted['str'])


def test_unsupported_extension_gives_error_status(tmp_path):
    path = tmp_path / "map.xlsx"
    path.write_text("not used")

    frame, stat = convert_csv(str(path))

    assert stat == 1
    assert frame == []
