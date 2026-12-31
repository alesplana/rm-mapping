import matplotlib.figure
import numpy as np

from lib import pca_kmeans
from tests.conftest import NX, NY


def test_scree_plot_shows_30_components(converted):
    fig = pca_kmeans.pca_initial_gui(converted)

    assert isinstance(fig, matplotlib.figure.Figure)
    assert len(fig.axes[0].patches) == 30


def test_pca_scores_have_one_row_per_spectrum(converted):
    scores = pca_kmeans.pca_final_gui(converted, 3)

    assert scores.shape == (NX * NY, 3)


def test_kmeans_finds_the_two_halves_of_the_map(converted):
    scores = pca_kmeans.pca_final_gui(converted, 3)

    result, centres, distance = pca_kmeans.kmeans_(2, scores)

    assert list(result.columns) == ["cluster"]
    assert centres.shape == (2, 3)
    assert distance.shape == (NX * NY, 2)
    left = result["cluster"][converted["x"] < NX // 2]
    right = result["cluster"][converted["x"] >= NX // 2]
    assert left.nunique() == 1
    assert right.nunique() == 1
    assert left.iloc[0] != right.iloc[0]


def test_each_spectrum_gets_its_nearest_cluster(converted):
    scores = pca_kmeans.pca_final_gui(converted, 3)

    result, _, distance = pca_kmeans.kmeans_(3, scores)

    np.testing.assert_array_equal(distance.values.argmin(axis=1), result["cluster"].values)


def test_result_table_adds_cluster_column_to_map_data(converted):
    scores = pca_kmeans.pca_final_gui(converted, 3)
    result, _, _ = pca_kmeans.kmeans_(2, scores)

    table = pca_kmeans.res_vbose(converted, result)

    assert table.shape == (converted.shape[0], converted.shape[1] + 1)
    assert table.columns[-1] == "cluster"


def test_k_value_graph_shows_k_from_1_to_10(converted):
    scores = pca_kmeans.pca_final_gui(converted, 3)

    fig = pca_kmeans.cluster_variance(scores)

    x_values = fig.axes[0].lines[0].get_xdata()
    assert list(x_values) == list(range(1, 11))
