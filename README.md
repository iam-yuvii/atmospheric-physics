# Radiosonde Profile Processing

This workspace contains Python scripts for converting radiosonde text soundings into CSV files, then extracting boundary-layer and inversion metrics from the profiles. It also includes figure-generation scripts and a saved `map.html` output.

## What the scripts do

- `to_csv.py` converts raw radiosonde `.txt` files into `.csv` files.
- `inversion_metrices.py` scans profile CSVs and estimates inversion base, top, depth, and strength.
- `pbl.py` estimates planetary boundary layer and lifting condensation level heights from profile CSVs.
- `fig_*.py`, `new_fig_*.py`, `CODE_*.py`, `efe.py`, and `qc_interpolated.py` appear to support plotting, quality control, and related analysis steps.

## Requirements

- Python 3.9 or newer
- `pandas`
- `numpy`

Install dependencies with:

```bash
pip install pandas numpy
```

## Typical workflow

1. Run `to_csv.py` on the raw radiosonde text files.
2. Update the input and output folders in `inversion_metrices.py` and `pbl.py` so they point to your local data folders.
3. Run the analysis scripts to generate the metric CSV files.
4. Use the figure scripts if you want plots or summary visuals.

## Notes

- The scripts currently use hard-coded Windows paths, so they need to be edited before running on another machine.
- The analysis scripts expect profile columns such as height, temperature, pressure, dew point, and relative humidity when available.
- Output folders are created automatically if they do not already exist.

## Output files

Depending on the script and input data, outputs are written to folders such as:

- `csv_data/`
- `inversion_metrices/`
- `boundary_layer_metrices/`

## Repository contents

- `india-polygon.shp`: shapefile used for spatial work
- `Figures/`: saved plots and figure assets
- `map.html`: generated map output

If you want, I can also add a more detailed README with the exact run commands and your folder structure wired in.