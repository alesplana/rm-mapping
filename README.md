# rm-mapping

rm-mapping is a desktop tool for Raman map data.
The tool finds groups of similar spectra in a Raman map.
It uses Principal Component Analysis (PCA) and K-means clustering.
The tool shows the result as a coloured map and as average spectra for each cluster.

## Contents

- [Requirements](#requirements)
- [Installation](#installation)
- [Input data](#input-data)
- [Procedure](#procedure)
- [Output files](#output-files)
- [Project structure](#project-structure)
- [Licence and credits](#licence-and-credits)

## Requirements

- Python 3.
- The Python packages in `requirements.txt`.
- A display. The tool has a graphical user interface (GUI).

## Installation

1. Get a copy of the repository:

   ```bash
   git clone https://github.com/alesplana/rm-mapping.git
   ```

2. Go into the repository folder:

   ```bash
   cd rm-mapping
   ```

3. Make a virtual environment and activate it:

   ```bash
   python3 -m venv .venv
   ```

   ```bash
   source .venv/bin/activate
   ```

4. Install the packages:

   ```bash
   pip install -r requirements.txt
   ```

## Input data

The tool reads two file types.

### Raman map export (`.txt`)

This is a tab-separated file from the Raman software.
Each row is one intensity value at one point and one wavenumber.
The first row must have these seven column headings:

```
#X  (empty)  #Y  (empty)  #Wave  (empty)  #Intensity
```

The tool reads the first four columns as X, Y, wavenumber and intensity.
The last three columns must be empty.

### Converted map (`.csv`)

This is a file that the tool made before (STEP 1, **Save File As**).
Each row is one point of the map.
The first three columns must be `x`, `y` and `str`.
The other columns are the intensities.
Each of these column headings is a wavenumber.

**NOTE:** The tool does not read other file types.
If the file is not correct, the tool shows "Invalid File!".

## Procedure

Start the tool:

```bash
python main.py
```

### STEP 1: Open the file

1. Click **Browse** and select a `.txt` or `.csv` file.
2. Click **Open**.
3. Wait until the loading animation stops.
4. Optional: Click **Save File As** to keep the converted `.csv` file.
   The next time, you can open this `.csv` file. This is faster.

### STEP 2: Run PCA

1. Click **Open Scree Plot**.
2. Look at the cumulative variance line.
   Find the number of principal components that you need.
3. Select this number in **Number of Principal Components**.
4. Click **Run PCA**.

### STEP 3: Cluster with K-means

1. Click **Show Graph**.
   The graph shows the inertia for each value of k.
2. Find the "elbow" in the graph. This is a good value for k.
3. Select this value in **K-Value**.
4. Click **Pick Colors**. Select one colour for each cluster. Click **Ok**.
5. Click **Run K-Means**.
6. Click **Open Clustered Figure** to see the cluster map.
7. Click **Show Cluster Averages** to see the average spectrum of each cluster.
8. Click **Save Result** to save the cluster number of each point.

**NOTE:** If you do not pick colours, **Show Cluster Averages** uses random colours.
**Open Clustered Figure** does not operate without colours.

## Output files

The tool writes the output files into the folder of the input file.
In the file names below, `<name>` is the input file name without its extension.
`<k>` is the number of clusters.

| File | Made by | Contents |
| --- | --- | --- |
| `<name>.map-k<k>.svg` | Open Clustered Figure | Cluster map (vector image) |
| `<name>.map-k<k>-transparent.png` | Open Clustered Figure | Cluster map with a transparent background |
| `<name>.map-k<k>-avg.svg` | Show Cluster Averages | Average spectrum of each cluster |
| `<name>.map-k<k>.csv` | Save Result | Map data, cluster number and distance to each cluster centre |

**CAUTION:** The tool replaces an output file that has the same name.
Copy the old files to a different folder before you run the tool again.

## Project structure

| Path | Function |
| --- | --- |
| `main.py` | Starts the GUI. |
| `lib/gui.py` | The GUI window and its events. |
| `lib/filehndl.py` | Reads and converts the input files. |
| `lib/pca_kmeans.py` | PCA, K-means and the figures. |
| `lib/wdfhndl.py` | Reads images from Renishaw `.wdf` files. The GUI does not use it at this time. |

## Licence and credits

This project uses the MIT licence. Refer to `LICENSE`.

The PCA functions use code from a post by Daniel Pelliccia on nirpyresearch.com (CC BY 4.0).
The K-value graph uses code from a post by Cagri Aydogdu on medium.com.
Refer to the comments at the top of `lib/pca_kmeans.py`.
