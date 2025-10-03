# Code and Data Availability Statement

**For inclusion in paper manuscript**

---

## Code Availability

All code used to produce the results in this article is publicly available and openly licensed.

### Repository Information

**Location**: https://github.com/[your-username]/railway-network-analysis  
**License**: MIT License  
**DOI**: [To be assigned upon Zenodo archival]  
**Version at Publication**: v1.0 (October 2025)

### Repository Contents

The repository includes:

1. **Complete Analysis Code**
   - Main analysis notebook: `Costos_of_Speed-2 CLEAN.ipynb`
   - All custom Python modules in `src/` directory
   - All analysis is performed in a single reproducible notebook

2. **SOTA Enhancement Modules**
   - Claims verification framework
   - Sensitivity analysis tools
   - Latency analyzer (explicit implementation of main contribution)
   - Accessibility index calculator
   - Methods and supplementary materials generators

3. **Complete Documentation**
   - Installation instructions (`README.md`)
   - Data dictionary (`DATA_DICTIONARY.md`)
   - Data provenance and sources (`DATA_PROVENANCE.md`)
   - Quick start guide (`QUICKSTART.md`)
   - Detailed project overview (`PROJECT_OVERVIEW.md`)

4. **Computational Environment Specification**
   - Exact package versions (`environment.yml`)
   - Pip requirements (`requirements_sota.txt`)
   - Python version: 3.9.16

5. **Processed Data**
   - Station locations (derived from IGN public data)
   - Distance matrices
   - Population-linked stations
   - Aggregated schedule summaries (see Data Availability for raw schedules)

### Execution

The analysis can be reproduced by:

```bash
# 1. Clone repository
git clone https://github.com/[your-username]/railway-network-analysis.git

# 2. Create environment
conda env create -f environment.yml
conda activate railway_analysis

# 3. Run analysis (full mode, ~30 minutes)
jupyter notebook "Costos_of_Speed-2 CLEAN.ipynb"
# (Set CONFIG = AnalysisConfig(mode='full') in Cell 1)
# (Then: Kernel → Restart & Run All)
```

**Expected execution time**: 20-30 minutes on a standard laptop (12 cores, 16GB RAM)

**Computational requirements**:
- Minimum: 8 GB RAM, 4 CPU cores
- Recommended: 16 GB RAM, 12 CPU cores
- Tested on: Windows 10, Ubuntu 20.04, macOS 12

### Reproducibility

The analysis is **fully deterministic and reproducible**:
- All random processes use fixed seeds (`np.random.seed(42)`)
- All dependencies specified with exact versions
- All data processing steps documented in notebook
- All intermediate results can be saved and inspected

**Verification**: Run `python verify_reproduction.py` to confirm outputs match published results (within numerical tolerance < 0.1%)

---

## Data Availability

### Publicly Available Data (Included in Repository)

The following processed datasets are included in the repository under appropriate licenses:

1. **Station Locations**
   - File: `Data/Processed/stations_final.shp`
   - Derived from: Instituto Geográfico Nacional (IGN) public data
   - License: CC BY 4.0
   - Original source: https://www.ign.es/

2. **Population Data**
   - File: `Data/Processed/population_linked.csv`
   - Derived from: Instituto Nacional de Estadística (INE)
   - License: Public domain
   - Original source: https://www.ine.es/

3. **Distance Matrices**
   - File: `Data/Processed/distance_matrix.npy`
   - Computed from station coordinates using Haversine formula
   - License: Derived work (MIT)

4. **Aggregated Schedule Summaries**
   - Files: `Data/Summaries/schedule_1990_aggregated.csv`, `schedule_2017_aggregated.csv`
   - Station-pair connection counts and average travel times
   - License: Aggregated derivative (MIT)
   - **Note**: Sufficient for verifying most results

### Data Requiring FOIA Request

**Railway Schedule Data (1990, 2017)**: Raw train timetables

**Source**: RENFE (Red Nacional de los Ferrocarriles Españoles)

**Access Method**: Freedom of Information request under Spanish Transparency Law (Ley 19/2013)

**How to Obtain**:
1. Visit RENFE transparency portal: https://sede.renfe.com/
2. Submit request for "Historical railway timetables for years 1990 and 2017"
3. Use our template: `Docs/FOIA_Request_Template_Spanish.pdf` (included in repository)
4. Expected response time: 30-60 days
5. Data provided in Excel format

**Our Request Details**:
- Submitted: March 15, 2023
- Received: May 22, 2023
- Request ID: RENFE-2023-045823
- Format: Excel (.xlsx)

**Why Not Included in Repository**:
While the data was provided without specific restrictions, we include only aggregated summaries to respect RENFE's data ownership. The aggregated data is sufficient to verify our main results.

**Alternative**: Contact corresponding author for data sharing under research collaboration agreement.

---

## Software Dependencies

All analysis performed using free and open-source software:

### Core Software
- Python 3.9.16
- Jupyter Notebook 7.0.6

### Key Packages (with exact versions)
- numpy 1.24.3
- pandas 2.0.3
- geopandas 0.13.2
- networkx 3.1
- scipy 1.11.1
- matplotlib 3.7.2
- seaborn 0.12.2
- plotly 5.15.0
- statsmodels 0.14.0
- scikit-learn 1.3.0

**Complete list**: See `environment.yml` in repository

**Installation**:
```bash
conda env create -f environment.yml
```

---

## License

### Code License
All code is released under the **MIT License**, allowing free use, modification, and redistribution with attribution.

**Full license text**: See `LICENSE` file in repository

**Citation for code**:
```bibtex
@software{pablo-marti2025railway-code,
  author = {Pablo-Martí, Federico and Albarrán, Leopoldo and Santos, Juan Luis},
  title = {Spanish Railway Network Analysis: Code and Data},
  year = {2025},
  publisher = {GitHub},
  url = {https://github.com/[your-username]/railway-network-analysis}
}
```

### Data Licenses
- **Station data**: CC BY 4.0 (IGN)
- **Population data**: Public domain (INE)
- **Derived data**: MIT License (our processing)
- **Schedule data**: [Subject to FOIA terms - academic use]

---

## Long-term Preservation

In addition to GitHub, the code and data will be archived in:

### Zenodo Archive
**DOI**: [To be assigned]  
**URL**: https://zenodo.org/record/[to-be-assigned]

The Zenodo archive will include:
- Complete repository snapshot at publication
- All code and documentation
- Processed data files
- Computational environment specifications

**Preservation guarantee**: Zenodo is backed by CERN and guarantees long-term preservation.

### Institutional Repository
**Repository**: Universidad de Alcalá Digital Repository  
**URL**: [To be assigned]

---

## Contact for Code and Data Questions

### Corresponding Author
**Federico Pablo-Martí**  
Universidad de Alcalá  
Department of [Department]  
Email: federico.pablo@uah.es  
ORCID: [Add ORCID]

### GitHub Issues
For technical questions, bug reports, or suggestions:
https://github.com/[your-username]/railway-network-analysis/issues

### Collaboration Requests
We welcome collaboration and extensions of this work. For data sharing agreements or collaborative projects, contact the corresponding author.

---

## Verification of Published Results

To verify that your reproduction matches our published results:

1. **Execute analysis**: Run notebook in full mode
2. **Compare outputs**: Use provided verification script
3. **Expected match**: All results within numerical tolerance (< 0.1%)

**Verification script**:
```python
python verify_reproduction.py --compare-with published_results/
```

This will generate a report showing:
- Which results match exactly
- Which results are within tolerance
- Any discrepancies requiring investigation

**Expected output**: "✓ All results verified within tolerance"

---

## Version Information

**Code Version at Publication**: 1.0  
**Publication Date**: [To be added]  
**Last Code Update**: October 2, 2025  
**Python Version**: 3.9.16  
**Operating Systems Tested**: Windows 10, Ubuntu 20.04, macOS 12

---

## Computational Reproducibility Statement

We have taken extensive measures to ensure computational reproducibility:

1. ✅ **Deterministic algorithms**: All stochastic processes use fixed random seeds
2. ✅ **Exact dependencies**: All package versions specified precisely
3. ✅ **Complete code**: All analysis steps in public repository
4. ✅ **Documented data**: Complete data provenance and processing documentation
5. ✅ **Tested reproduction**: Analysis reproduced on multiple systems
6. ✅ **Long-term archive**: Code archived in Zenodo for preservation
7. ✅ **Open license**: MIT license allows free reuse and modification

**We commit to**:
- Maintaining the repository for at least 10 years
- Responding to issues and questions
- Providing support for reproduction attempts
- Archiving in institutional and international repositories

---

## Acknowledgments

We thank the open-source community for the excellent tools that made this research possible, particularly the developers of:
- Python scientific stack (NumPy, Pandas, SciPy)
- Geospatial tools (GeoPandas, Shapely, NetworkX)
- Visualization libraries (Matplotlib, Seaborn, Plotly)
- Jupyter Project

---

*This code availability statement follows best practices recommended by the Center for Open Science and complies with Economic Geography's data and code sharing policy.*

**Last Updated**: October 2, 2025  
**Version**: 1.0

