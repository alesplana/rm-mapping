"""Command-line interface for rm-mapping. It does not need a display.

Examples:

    python cli.py explore map.txt
    python cli.py explore map.txt --components 5
    python cli.py run map.txt --components 5 --clusters 4
    python cli.py run map.txt -n 5 -k 4 --colors "#e41a1c,#377eb8,#4daf4a,#984ea3"

Exit status: 0 = completed, 1 = the input file is not correct, 2 = incorrect arguments.
"""
import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write figures to files; do not open windows

import matplotlib.pyplot as plt  # noqa: E402

from lib import pca_kmeans  # noqa: E402
from lib.filehndl import convert_csv  # noqa: E402

DEFAULT_COLORS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
                  "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"]


def _output_base(input_path, output_dir):
    """Return the path that output file names start with (the same names as the GUI)."""
    base = Path(input_path).expanduser().resolve()
    if output_dir is not None:
        out = Path(output_dir).expanduser().resolve()
        out.mkdir(parents=True, exist_ok=True)
        base = out / base.name
    return base


def _save(fig, path, **kwargs):
    fig.savefig(path, **kwargs)
    plt.close(fig)
    print("Wrote " + str(path))


def _load(input_path):
    try:
        result = convert_csv(str(input_path))
    except (OSError, ValueError) as err:
        print("Error: " + str(err), file=sys.stderr)
        result = None
    if result is None or result[1] != 0:
        print("Error: cannot read {}. Use a Raman map .txt export or a converted .csv file."
              .format(input_path), file=sys.stderr)
        return None
    data = result[0]
    print("Read {} spectra with {} wavenumbers.".format(data.shape[0], data.shape[1] - 3))
    return data


def cmd_explore(args):
    data = _load(args.input)
    if data is None:
        return 1
    base = _output_base(args.input, args.output_dir)

    _save(pca_kmeans.pca_initial_gui(data), base.with_suffix(".scree.svg"))
    if args.save_converted:
        path = base.with_suffix(".converted.csv")
        data.to_csv(path, index=False)
        print("Wrote " + str(path))
    if args.components is not None:
        scores = pca_kmeans.pca_final_gui(data, args.components)
        _save(pca_kmeans.cluster_variance(scores), base.with_suffix(".pc{}.k-graph.svg".format(args.components)))
    return 0


def cmd_run(args):
    if args.colors:
        colors = [c.strip() for c in args.colors.split(",")]
        if len(colors) != args.clusters:
            print("Error: --colors has {} colours. Give one colour for each of the {} clusters."
                  .format(len(colors), args.clusters), file=sys.stderr)
            return 2
    elif args.clusters <= len(DEFAULT_COLORS):
        colors = DEFAULT_COLORS[:args.clusters]
    else:
        print("Error: give --colors for more than {} clusters.".format(len(DEFAULT_COLORS)), file=sys.stderr)
        return 2

    data = _load(args.input)
    if data is None:
        return 1
    base = _output_base(args.input, args.output_dir)
    stem = ".map-k{}".format(args.clusters)

    scores = pca_kmeans.pca_final_gui(data, args.components)
    labels, _, distance = pca_kmeans.kmeans_(args.clusters, scores)

    # The same table as "Save Result" in the GUI: map data, cluster number, distances.
    table = pca_kmeans.res_vbose(data, labels.join(distance))
    path = base.with_suffix(stem + ".csv")
    table.to_csv(path, index=False)
    print("Wrote " + str(path))
    for cluster, count in labels["cluster"].value_counts().sort_index().items():
        print("Cluster {}: {} spectra".format(cluster, count))

    if args.no_figures:
        return 0

    fig = pca_kmeans.gen_map(data, labels, colors, args.dpi)
    fig.savefig(base.with_suffix(stem + ".svg"), transparent=True, bbox_inches="tight")
    print("Wrote " + str(base.with_suffix(stem + ".svg")))
    _save(fig, base.with_suffix(stem + "-transparent.png"), transparent=True, bbox_inches="tight")

    averages = pca_kmeans.res_vbose(data, labels)
    _save(pca_kmeans.clavg_fig(averages, args.clusters, colors, args.dpi), base.with_suffix(stem + "-avg.svg"))
    return 0


def _positive_int(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def build_parser():
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description="Raman map clustering (PCA and K-means) with no GUI.")
    sub = parser.add_subparsers(dest="command", required=True)

    explore = sub.add_parser(
        "explore", help="write the scree plot (and the K-value graph) to find the number of components and clusters")
    explore.add_argument("input", help="map file (.txt export or converted .csv)")
    explore.add_argument("-n", "--components", type=_positive_int,
                         help="also write the K-value graph for this number of principal components")
    explore.add_argument("--save-converted", action="store_true", help="also write the converted .csv file")
    explore.add_argument("-o", "--output-dir", help="folder for the output files (default: folder of the input file)")
    explore.set_defaults(func=cmd_explore)

    run = sub.add_parser("run", help="do PCA and K-means and write the result files")
    run.add_argument("input", help="map file (.txt export or converted .csv)")
    run.add_argument("-n", "--components", type=_positive_int, required=True, help="number of principal components")
    run.add_argument("-k", "--clusters", type=_positive_int, required=True, help="number of clusters")
    run.add_argument("--colors", help="comma-separated colours, one for each cluster (default: matplotlib tab10)")
    run.add_argument("--dpi", type=_positive_int, default=100, help="resolution of the figures (default: 100)")
    run.add_argument("--no-figures", action="store_true", help="write only the result .csv file")
    run.add_argument("-o", "--output-dir", help="folder for the output files (default: folder of the input file)")
    run.set_defaults(func=cmd_run)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
