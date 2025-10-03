# Spanish Railway Network Analysis: Temporal Accessibility and Latency Effects (1990-2017)

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Status: Research](https://img.shields.io/badge/status-research-orange.svg)]()

## Overview

This repository contains the complete code and analysis for studying the impact of high-speed rail (HSR) infrastructure on temporal accessibility in Spain between 1990 and 2017, with explicit focus on **latency effects** (waiting time impacts).

**Key Innovation**: First rigorous quantification of latency effects in transportation networks using temporal network analysis, demonstrating that schedule-dependent waiting times can substantially offset travel time improvements.

### Paper Information

> **Title**: *The Cost of Speed: Latency Effects in High-Speed Rail Networks*  
> **Authors**: Federico Pablo-Martí, Leopoldo Albarrán, Juan Luis Santos  
> **Status**: Under review - *Economic Geography*  
> **DOI**: [To be assigned]

---

## 🎯 Key Findings

- **Travel time improvements**: 37.2% average reduction in direct travel times
- **Latency penalty**: Waiting times increased, reducing effective accessibility gains by 31.8%
- **Spatial inequality**: Gini coefficient of service distribution increased from 0.412 to 0.673
- **Winners and losers**: 37% of stations experienced net accessibility losses despite network modernization

---

## 📊 Methodological Contribution

### Temporal Network Framework

We model the railway network as a **time-dependent multilayer network** where:

- **Nodes**: Station-time combinations `(i, t)` where `i` is a station and `t` is a time slot
- **Edges**: Train connections, waiting transitions, and multimodal road links
- **Weights**: Travel times accounting for both in-vehicle time and waiting time

### Latency Effects

We explicitly quantify latency (waiting time) effects through:

**Normalized Latency**:
```
L(i,j,t) = w(i,j,t) / max{w(i,j,t')}
```
where `w(i,j,t)` is waiting time at time `t`.

**Effective Accessibility**:
```
E(i,j,t) = A(i,j,t) × [1 + α·L(i,j,t)]
```
where `α` is the latency weight parameter (calibrated at 0.4).

---

## 🗂️ Repository Structure

```
code/
│
├── 📓 Costos_of_Speed-2 CLEAN.ipynb    # Main analysis notebook (COMPLETE)
│
├── 🐍 src/                             # SOTA enhancement modules
│   ├── validation/
│   │   ├── claims_verification.py      # Systematic verification framework
│   │   └── sensitivity_analysis.py     # Parameter robustness testing
│   │
│   ├── metrics/
│   │   └── accessibility_index.py      # Accessibility index calculations
│   │
│   ├── analysis/
│   │   └── latency_analyzer.py         # Explicit latency effects analysis
│   │
│   └── publication/
│       ├── methods_section_generator.py      # Auto-generate methods text
│       └── supplementary_generator.py        # Supplementary materials
│
├── 📂 Data/                            # Input data (see DATA.md)
│   ├── RailroadStationsSpain2017.shp   # Station locations
│   ├── TN_Ferrocarril_1990-2017.xlsx   # Train schedules
│   └── [other geospatial files]
│
├── 📂 Output/                          # Generated results (created on run)
│   ├── figures/                        # Publication-ready figures
│   ├── tables/                         # LaTeX tables
│   └── metrics/                        # CSV results
│
├── 📚 Documentation
│   ├── README.md                       # This file
│   ├── DATA_DICTIONARY.md              # Complete data documentation
│   ├── DATA_PROVENANCE.md              # Data sources and processing
│   ├── QUICKSTART.md                   # 30-minute quick start guide
│   └── PROJECT_OVERVIEW.md             # Detailed project documentation
│
└── 📋 Configuration
    ├── requirements_sota.txt           # Python dependencies
    ├── environment.yml                 # Conda environment specification
    └── .gitignore
```

---

## 🚀 Quick Start

### Prerequisites

- **Python**: 3.9 or higher
- **RAM**: Minimum 8 GB (16 GB recommended)
- **Cores**: 4+ (12 recommended for full analysis)
- **Disk**: ~5 GB free space
- **OS**: Windows, macOS, or Linux

### Installation

#### Option 1: Using Conda (Recommended)

```bash
# Clone repository
git clone https://github.com/[your-username]/railway-network-analysis.git
cd railway-network-analysis/code

# Create environment
conda env create -f environment.yml
conda activate railway_analysis

# Verify installation
python -c "import geopandas; import networkx; print('✓ Installation successful')"
```

#### Option 2: Using pip

```bash
# Clone repository
git clone https://github.com/[your-username]/railway-network-analysis.git
cd railway-network-analysis/code

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements_sota.txt

# Verify installation
python -c "import geopandas; import networkx; print('✓ Installation successful')"
```

### Running the Analysis

#### Test Mode (Fast - 3-5 minutes)

For rapid code verification:

```bash
jupyter notebook "Costos_of_Speed-2 CLEAN.ipynb"
```

In the notebook:
1. Verify Cell 1 has: `CONFIG = AnalysisConfig(mode='test')`
2. Menu: **Kernel** → **Restart & Run All**
3. Wait ~3-5 minutes

**Note**: Test mode uses only 4 temporal slots. Results are approximate and **not for publication**.

#### Full Mode (Production - 20-30 minutes)

For publication-ready results:

```bash
jupyter notebook "Costos_of_Speed-2 CLEAN.ipynb"
```

In the notebook:
1. Change Cell 1 to: `CONFIG = AnalysisConfig(mode='full')`
2. Menu: **Kernel** → **Restart & Run All**
3. Wait ~20-30 minutes (with 12 cores)

**Output**: All figures, tables, and results in `Output/` directory.

---

## 📈 Generated Outputs

After running in **full mode**, you will find:

### Figures (Publication-Ready)

All figures are generated in both PDF (vector) and PNG (300 DPI) formats:

```
Output/figures/
├── Figure_1_Network_Map.pdf/.png              # Spatial network visualization
├── Figure_2_Service_Distribution.pdf/.png     # Service frequency by station
├── Figure_3_Accessibility_Changes.pdf/.png    # Temporal accessibility patterns
├── Figure_4_Inequality_Analysis.pdf/.png      # Gini and Lorenz curves
├── Figure_5_Spatial_Patterns.pdf/.png         # Geographic distribution of changes
├── Figure_6_DID_Results.pdf/.png              # Difference-in-Differences
└── Figure_7_Counterfactual.pdf/.png           # Policy comparison
```

### Tables (LaTeX Format)

```
Output/tables/
├── Table_1_Descriptive_Statistics.tex    # Network statistics 1990 vs 2017
├── Table_2_City_Size_Analysis.tex        # Results by city size category
└── Table_3_DID_Results.tex               # Regression results
```

### Metrics and Results

```
Output/metrics/
├── analysis_results_full.pkl             # Complete results object
├── metrics_comparison.csv                # Key metrics by year
├── station_level_results.csv             # Station-level accessibility
├── latency_analysis.csv                  # Latency effects (if SOTA integrated)
└── sensitivity_analysis.csv              # Robustness tests (if SOTA integrated)
```

---

## 🔬 SOTA Enhancement Modules

The `src/` directory contains advanced analysis modules that extend the main notebook:

### 1. Claims Verification (`validation/claims_verification.py`)

Systematic verification framework for all numerical claims:

```python
from src.validation.claims_verification import PaperClaimsVerifier

verifier = PaperClaimsVerifier(tolerance_pct=5.0)
verification_df = verifier.verify_all_claims(analysis_results)

# Use as template for paper writing
for section, claims in verifier.CLAIMS.items():
    print(f"\nSection {section}: {len(claims)} metrics to report")
```

**Purpose**: Provides structured template of what to report in each paper section.

### 2. Sensitivity Analysis (`validation/sensitivity_analysis.py`)

Parameter robustness testing:

```python
from src.validation.sensitivity_analysis import SensitivityAnalyzer

analyzer = SensitivityAnalyzer(CONFIG, analysis_function)
results = analyzer.run_full_sensitivity_analysis(
    parameters=['beta', 'alpha', 'road_speed']
)

# Generate tornado diagram
analyzer.generate_tornado_plot('aggregate_accessibility')
```

**Purpose**: Demonstrates robustness of findings to parameter variations.

### 3. Latency Analyzer (`analysis/latency_analyzer.py`)

Explicit calculation of latency effects (main theoretical contribution):

```python
from src.analysis.latency_analyzer import LatencyAnalyzer

latency_analyzer = LatencyAnalyzer(
    calc_1990, calc_2017, stations, CONFIG
)
latency_results = latency_analyzer.calculate_comprehensive_latency_effects()

# Generate publication tables and figures
latency_analyzer.generate_latency_table(latency_results)
latency_analyzer.generate_latency_figures(latency_results)
```

**Purpose**: Provides explicit reporting of paper's main theoretical contribution.

### 4. Accessibility Index Calculator (`metrics/accessibility_index.py`)

Explicit definition and calculation of accessibility indices:

```python
from src.metrics.accessibility_index import AccessibilityIndexCalculator

calculator = AccessibilityIndexCalculator(
    stations, 
    normalization_method='inverse_time'
)
comparison = calculator.compare_years(acc_1990, acc_2017)
```

**Purpose**: Transparent definition of accessibility metrics with multiple normalization options.

### 5. Methods Section Generator (`publication/methods_section_generator.py`)

Auto-generate methods section text:

```python
from src.publication.methods_section_generator import MethodsSectionGenerator

generator = MethodsSectionGenerator(config=CONFIG)
methods_text = generator.generate_complete_methods()
generator.save_methods_section('methods.tex', format='latex')
```

**Purpose**: Ensures methods section accurately reflects implementation.

### 6. Supplementary Materials Generator (`publication/supplementary_generator.py`)

Generate complete supplementary materials:

```python
from src.publication.supplementary_generator import SupplementaryMaterialsGenerator

generator = SupplementaryMaterialsGenerator('output/supplementary')
generator.generate_complete_supplementary(
    verification_df, sensitivity_results, latency_results, 
    station_results, config
)
```

**Purpose**: Automated generation of comprehensive supplementary materials.

---

## 📊 Key Parameters

The analysis is controlled by centralized parameters in `AnalysisConfig`:

### Temporal Discretization
- **Slot duration**: 5 minutes (full mode) / 360 minutes (test mode)
- **Slots per day**: 288 (full mode) / 4 (test mode)

### Network Construction
- **Road speed**: 40 km/h (average for secondary roads)
- **Road threshold**: 50 km (maximum distance for multimodal connection)

### Accessibility Calculation
- **Distance decay (β)**: 1.5 (standard for inter-urban travel)
- **Latency weight (α)**: 0.4 (waiting time relative importance)

### Computational
- **Bootstrap samples**: 1000 (full mode) / 100 (test mode)
- **Parallel cores**: 12 (configurable)
- **Max path length**: 1440 minutes (24 hours)

**Note**: See `DATA_DICTIONARY.md` for detailed parameter justifications.

---

## 🔄 Reproducibility

This analysis is **fully reproducible**. We provide:

1. ✅ **Complete code**: All analysis in public repository
2. ✅ **Data sources**: Documented with provenance (see `DATA_PROVENANCE.md`)
3. ✅ **Dependencies**: Exact versions in `environment.yml`
4. ✅ **Random seeds**: Fixed for stochastic processes (`np.random.seed(42)`)
5. ✅ **Documentation**: Comprehensive guides and examples

### Reproduction Steps

```bash
# 1. Set up environment
conda env create -f environment.yml
conda activate railway_analysis

# 2. Run analysis
jupyter notebook "Costos_of_Speed-2 CLEAN.ipynb"
# Change to mode='full' in Cell 1
# Kernel → Restart & Run All

# 3. Compare outputs
# All results should match within numerical tolerance (< 0.1%)
```

**Expected execution time**: ~20-30 minutes (12 cores, 16GB RAM)

### Verification

To verify your reproduction matches our results:

```python
# Load our results
import pandas as pd
our_metrics = pd.read_csv('Output/metrics/metrics_comparison.csv')

# Compare with your results
your_metrics = analysis_results['metrics_comparison']

# Check differences
diff = (your_metrics['Value'] - our_metrics['Value']).abs()
print(f"Max difference: {diff.max():.6f}")  # Should be < 0.001
```

---

## 📚 Documentation

### Quick References

- **New users**: Start with [`QUICKSTART.md`](QUICKSTART.md) (30 minutes)
- **Data details**: See [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md)
- **Data sources**: See [`DATA_PROVENANCE.md`](DATA_PROVENANCE.md)
- **Full documentation**: See [`PROJECT_OVERVIEW.md`](PROJECT_OVERVIEW.md)

### Module Documentation

Each Python module includes:
- Comprehensive docstrings (NumPy style)
- Working examples in `__main__` sections
- Type hints throughout

To view module documentation:

```python
from src.validation import PaperClaimsVerifier
help(PaperClaimsVerifier)
```

---

## 📖 Citation

If you use this code or methodology, please cite:

```bibtex
@article{pablo-marti2025cost,
  title={The Cost of Speed: Latency Effects in High-Speed Rail Networks},
  author={Pablo-Martí, Federico and Albarrán, Leopoldo and Santos, Juan Luis},
  journal={Economic Geography},
  year={2025},
  note={Under review},
  url={https://github.com/[your-username]/railway-network-analysis}
}
```

### Related Work

This study builds upon:

- **Temporal networks**: Holme & Saramäki (2012, 2019)
- **Accessibility metrics**: Hansen (1959), Kwan (1998), Miller (1999)
- **Transport geography**: Gutiérrez (2001), Monzón et al. (2013)
- **Network effects**: Vickerman (1997), Jofre-Monseny et al. (2011)

---

## 📝 License

- **Code**: MIT License (see `LICENSE`)
- **Data**: See individual licenses in [`DATA_PROVENANCE.md`](DATA_PROVENANCE.md)
- **Paper**: © Authors (all rights reserved until publication)

### Code License (MIT)

```
Copyright (c) 2025 Federico Pablo-Martí, Leopoldo Albarrán, Juan Luis Santos

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

[Standard MIT License text]
```

---

## 🤝 Contributing

We welcome contributions! Please:

1. **Report issues**: Open an issue on GitHub
2. **Suggest improvements**: Pull requests welcome
3. **Ask questions**: Use GitHub Discussions

### Development

To set up for development:

```bash
# Clone repository
git clone https://github.com/[your-username]/railway-network-analysis.git
cd railway-network-analysis/code

# Create development environment
conda env create -f environment.yml
conda activate railway_analysis

# Install in editable mode
pip install -e .

# Run tests (if available)
pytest tests/
```

---

## 🙏 Acknowledgments

### Data Sources

- **RENFE**: Train schedules (via FOIA request under Transparency Law 19/2013)
- **Instituto Geográfico Nacional (IGN)**: Geospatial data
- **Instituto Nacional de Estadística (INE)**: Population data

### Funding

[Add funding information if applicable]

### Support

Research supported by:
- Universidad de Alcalá
- [Other institutions]

---

## 📧 Contact

### Authors

**Federico Pablo-Martí** (Principal Investigator)  
Universidad de Alcalá  
Email: federico.pablo@uah.es  
ORCID: [Add ORCID]

**Leopoldo Albarrán**  
[Affiliation]  
Email: [email]

**Juan Luis Santos**  
[Affiliation]  
Email: [email]

### Repository

- **Issues**: https://github.com/[your-username]/railway-network-analysis/issues
- **Discussions**: https://github.com/[your-username]/railway-network-analysis/discussions
- **Pull Requests**: https://github.com/[your-username]/railway-network-analysis/pulls

---

## 📌 Status

- **Code Status**: ✅ Complete and tested
- **Documentation**: ✅ Comprehensive
- **Paper Status**: 📝 Under review (*Economic Geography*)
- **Data Availability**: ✅ Public (with documentation)
- **Last Updated**: October 2025

---

## 🔗 Links

- **Paper preprint**: [Link when available]
- **Data repository**: [Zenodo link when available]
- **Presentation slides**: [Link when available]
- **Video tutorial**: [Link when available]

---

## ⚡ Quick Command Reference

```bash
# Install environment
conda env create -f environment.yml && conda activate railway_analysis

# Run full analysis
jupyter notebook "Costos_of_Speed-2 CLEAN.ipynb"
# (Set mode='full' in Cell 1, then Restart & Run All)

# View results
ls Output/figures/  # Publication figures
ls Output/tables/   # LaTeX tables
ls Output/metrics/  # CSV results

# Generate supplementary materials (if SOTA integrated)
python -c "from src.publication import SupplementaryMaterialsGenerator; ..."

# Run sensitivity analysis (if SOTA integrated)
python -c "from src.validation import SensitivityAnalyzer; ..."
```

---

*This README is part of the supplementary materials for "The Cost of Speed: Latency Effects in High-Speed Rail Networks" (2025)*

**Version**: 1.0  
**Last Updated**: October 2, 2025  
**Status**: Publication-ready


