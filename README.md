# ECON 4200 Homework 1 (S2026)

This repo contains a submission-ready notebook for Homework 1.

## How to run
1. Activate the conda environment:
   - `conda activate macrofin`
2. Launch Jupyter:
   - `jupyter lab`
3. Open `notebooks/hw1.ipynb` and run all cells.

## Data
- Place Penn World Tables 11.0 file in `data/`:
  - `data/pwt110-2.xlsx` (preferred) or `data/pwt110.dta`.
- The notebook will stop the empirical section gracefully if the file is missing.

## Outputs
- Figures saved to `figures/`
- Tables saved to `outputs/`
- Run log at `logs/runlog.txt`

## Notes
- Uses standard scientific Python libraries in the `macrofin` environment.
- Added packages: `PyPDF2` (PDF parsing during setup) and `openpyxl` (reading Excel PWT file).
