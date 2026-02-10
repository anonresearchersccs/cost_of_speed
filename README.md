# The Hidden Costs of Speed: Measuring Temporal Accessibility in High-Speed Rail Networks

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Status: Research](https://img.shields.io/badge/status-research-orange.svg)]()

## Overview

This repository contains the complete code and analysis for the paper **"The Hidden Costs of Speed: Measuring Temporal Accessibility in High-Speed Rail Networks"** (submitted to *Economic Geography*).

The study evaluates the impact of high-speed rail (HSR) infrastructure on temporal accessibility in Spain between 1990 and 2017. It introduces a **temporal network framework** that explicitly accounts for **latency effects** (schedule-dependent waiting times), demonstrating that while HSR reduces in-vehicle travel times, service concentration can lead to increased waiting times and uneven spatial distribution of benefits.

### Key Findings

- **Aggregate Gains**: Modest network-wide accessibility improvements (3.0–6.3%).
- **Spatial Inequality**: Benefits are highly concentrated in major metropolitan corridors; peripheral regions often see relative stagnation.
- **Latency Effects**: Temporal variability in accessibility increases, with service concentrated in peak hours, penalizing off-peak travel.

---

## 🗂️ Repository Structure

The repository is organized as follows:

```
.
├── 📓 Cost_of_Speed-6.ipynb           # MAIN ANALYSIS NOTEBOOK (Primary interactive tool)
├── 🐍 run_full_analysis.py            # Reproducible command-line script for full pipeline
├── 📄 the_hidden_costs_of_speed_REVISED.tex # Latex source of the paper
├── 📄 compile_and_verify_paper.py     # Script to verify paper artifacts before compilation
│
├── 📂 src/                            # Source code modules
│   ├── analysis/                      # Core temporal network analysis & latency logic
│   ├── data/                          # Data loading and processing utilities
│   ├── metrics/                       # Accessibility and inequality metrics
│   ├── validation/                    # Claims verification and robustness checks
│   └── utils/                         # Helper functions (geospatial, statistical)
│
├── 📂 Data/                           # Input datasets (Stations, Schedules, etc.)
│
├── 📂 Output/                         # Generated results (Figures, Tables, Metrics)
│   ├── figures/
│   ├── tables/
│   └── metrics/
│
├── 📂 sections/                       # LaTeX sections for the paper
│
└── 📋 Configuration
    ├── environment.yml                # Conda environment definition
    └── requirements_sota.txt          # Pip requirements
```

---

## 🚀 Getting Started

### Prerequisites

- **Python**: 3.9 or higher
- **RAM**: Minimum 8 GB (16 GB recommended for full temporal graph construction)
- **Cores**: Multi-core processor recommended (script uses parallel processing)

### Installation

1. **Clone the repository**:

    ```bash
    git clone https://github.com/[your-username]/cost_of_speed.git
    cd cost_of_speed
    ```

2. **Create the environment** (Recommended via Conda):

    ```bash
    conda env create -f environment.yml
    conda activate railway_analysis
    ```

    *Alternatively, using pip:*

    ```bash
    pip install -r requirements_sota.txt
    ```

---

## 📊 Running the Analysis

You can reproduce the analysis using either the Jupyter Notebook or the command-line script.

### Option 1: Jupyter Notebook (Interactive)

The notebook `Cost_of_Speed-6.ipynb` contains the complete narrative, code, and visualization pipeline.

1. Start Jupyter:

    ```bash
    jupyter notebook Cost_of_Speed-6.ipynb
    ```

2. **Configure Mode** (in the first code cell):
    - `CONFIG = AnalysisConfig(mode='test')`: Fast run (3-5 mins) with coarse temporal resolution (4 slots/day). Good for verification.
    - `CONFIG = AnalysisConfig(mode='full')`: Production run (~20-30 mins) with high resolution (288 slots/day, 5-min intervals). **Required for paper results.**
3. Run all cells.

### Option 2: Command Line (Reproducible Pipeline)

The `run_full_analysis.py` script executes the entire pipeline headless and saves all outputs to `Output/`.

```bash
# Run full analysis (recommended for reproduction)
python run_full_analysis.py --mode full

# Run quick test
python run_full_analysis.py --mode test
```

### Option 3: Verify & Compile Paper

To ensure all figures and tables required by the LaTeX manuscript are present:

```bash
python compile_and_verify_paper.py
```

---

## 📈 Outputs

Key results generated in the `Output/` directory include:

- **`metrics/metrics_summary.csv`**: Aggregate accessibility measures for 1990 and 2017.
- **`figures/`**: Publication-ready plots (distributions, maps, Lorenz curves).
- **`tables/`**: LaTeX-formatted tables used in the manuscript.
- **`analysis_results.json`**: Structured file containing key numerical claims for automated verification.

---

## 📖 Citation

If you use this code or data, please cite the paper:

```bibtex
@article{pablo-marti2025hidden,
  title={The Hidden Costs of Speed: Measuring Temporal Accessibility in High-Speed Rail Networks},
  author={Pablo-Martí, Federico and Albarrán, Leopoldo and Santos, Juan Luis},
  journal={Economic Geography},
  year={2025},
  note={Under review}
}
```

## 📝 License

This project is licensed under the **MIT License** - see the `LICENSE` file for details.

---

**Authors**: Federico Pablo-Martí, Leopoldo Albarrán, Juan Luis Santos  
**Contact**: [federico.pablo@uah.es]
