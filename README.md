# Context-Aware Visual Analytics of Formula 1 Driver Performance (2026 Season)

**Authors:** Jayant Kumar Singh (263000106), Sonu Kumar Singh (263000119)

A reproducible visual analytics study of the **2026 Formula 1 season (23 Grands Prix)** examining context-aware race pace, fuel-and-wear-detrended stint consistency, qualifying-to-race translation, selective high-frequency telemetry, and the proposed **Context-Aware Driver Performance Index (CADPI)**.

## Data Sources

- **TracingInsights/2026 (`dataset/2026/`, Apache-2.0 — excluded from Git due to size):** Lap timing (`session_laptimes.json`), weather (`weather.json`), track metadata (`session_info.json`, `corners.json`), overtake totals (`overtakes.json`), and high-frequency car telemetry (`*_tel.json`, cached locally under `data/processed/telemetry/`).
- **Jolpica-F1 (`data/raw/jolpica_2026/`):** Official 23-round schedule, starting grids, classified race finishes, Q1/Q2/Q3 times, and championship standings.

## Project Structure

```text
F1_DVA_Research/
├── data/
│   ├── raw/jolpica_2026/    # Cached official 2026 Jolpica-F1 classifications
│   └── processed/           # Cleaned CSV tables (Parquet telemetry/ ignored by Git)
├── notebooks/               # Sequential analysis notebooks (run 01 to 07; all code cells <= 30 lines)
│   ├── 01_data_loading_and_cleaning.ipynb  (50 cells: 22 code)
│   ├── 02_race_pace.ipynb                  (24 cells: 10 code)
│   ├── 03_consistency.ipynb                (17 cells: 7 code)
│   ├── 04_qualifying_vs_race.ipynb         (17 cells: 7 code)
│   ├── 05_driver_ranking_cadpi.ipynb       (37 cells: 16 code)
│   ├── 06_telemetry.ipynb                  (19 cells: 7 code)
│   └── 07_figures.ipynb                    (28 cells: 11 code)
├── src/helpers.py           # Shared dashboard telemetry and color helpers
├── dashboard/app.py         # 7-page interactive Streamlit dashboard
├── docs/                    # Architecture diagram referenced by notebooks
├── figures/                 # 8 core 300-DPI PNG figures + 2 interactive HTML plots
├── literature/              # Literature review matrix & research gap analysis
├── reports/                 # Dashboard & notebook coverage CSV tables
├── paper/                   # LaTeX source (main.tex, references.bib, main.pdf, research_paper.docx, README.txt)
├── research_paper.md        # Markdown version of the research paper
├── .gitignore
└── requirements.txt
```

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Optional (only required to re-execute Notebook 01 from raw lap JSONs):

```powershell
git clone https://github.com/TracingInsights/2026.git dataset/2026
```

## Launching the Interactive Dashboard

All precomputed analytical CSVs (`data/processed/*.csv` and `reports/*.csv`) are included in the repository, so the Streamlit dashboard launches immediately after cloning:

```powershell
streamlit run dashboard/app.py
```

Page 7 (`Driver Telemetry Analysis`) reads locally cached Parquet partitions when present and falls back to fetching requested laps from `TracingInsights/2026` on demand via `src/helpers.py`.

## Running the Notebooks in Order

With `dataset/2026/` cloned locally, execute all seven notebooks top to bottom:

```powershell
foreach ($nb in (Get-ChildItem notebooks\*.ipynb | Sort-Object Name)) {
    python -m nbconvert --to notebook --execute --inplace $nb.FullName
}
```

## Compiling the Research Paper

See [`paper/README.txt`](paper/README.txt) for `pdflatex` and `bibtex` commands to build `paper/main.pdf`.
