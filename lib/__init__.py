from .filehndl import convert_csv
from .pca_kmeans import pca_initial_gui as pca_initial_
from .pca_kmeans import pca_final_gui as pca_final_
from .pca_kmeans import cluster_variance
from .pca_kmeans import cluster_variance_sil as cl_var_sil
from .pca_kmeans import kmeans_
from .pca_kmeans import gen_map
from .pca_kmeans import res_vbose
from .pca_kmeans import clavg_fig
from .wdfhndl import exportFullImageSVG
from .wdfhndl import exportCroppedImageSVG
from .wdfhndl import exportAllImageSVG as extractSVG


def main():
    """Start the GUI. The import is here, so that the other functions operate with no GUI library."""
    from .gui import main_process
    main_process()
