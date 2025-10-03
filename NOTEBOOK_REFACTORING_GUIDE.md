# 📘 Notebook Refactoring Guide

## How to Integrate src/ Modules into Your Notebook

This guide explains how to use the new modular code structure to make your notebook cleaner and more maintainable.

---

## 🎯 Goal

**Transform** a monolithic 2000-line notebook **into** a clean 500-line analysis notebook by moving reusable code to `src/` modules.

---

## 📦 What's Been Moved to src/

### ✅ Already Modularized:

1. **`src/utils/`** - Utility functions
   - `geospatial.py`: Distance calculations (haversine)
   - `statistics.py`: Gini, Lorenz, bootstrap CI
   - `time_utils.py`: Time-slot conversions
   - `parallel.py`: Parallel processing

2. **`src/data/`** - Data processing
   - `data_validator.py`: Data quality validation
   - `data_loader.py`: Integrated data loading

3. **`src/validation/`** - Already existed
   - `claims_verification.py`
   - `sensitivity_analysis.py`

4. **`src/metrics/`** - Already existed
   - `accessibility_index.py`

5. **`src/analysis/`** - Already existed
   - `latency_analyzer.py`

6. **`src/publication/`** - Already existed
   - `methods_section_generator.py`
   - `supplementary_generator.py`

---

## 🔄 Step-by-Step Refactoring

### Step 1: Setup Imports (Add at Top of Notebook)

```python
# Cell 1: Imports and Configuration
import sys
sys.path.append('src')  # Add src to path

# Standard imports
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx

# Import from src modules
from utils import (
    haversine_distance,
    haversine_matrix,
    gini_coefficient,
    lorenz_curve,
    bootstrap_confidence_interval,
    time_to_slot,
    slot_to_time,
    parallel_map,
    parallel_starmap
)

from data import (
    RailwayDataLoader,
    DataValidator
)

from validation import (
    PaperClaimsVerifier,
    SensitivityAnalyzer
)

from metrics import AccessibilityIndexCalculator
from analysis import LatencyAnalyzer
from publication import (
    MethodsSectionGenerator,
    SupplementaryMaterialsGenerator
)

# Configuration (as before)
from dataclasses import dataclass
from pathlib import Path

@dataclass
class AnalysisConfig:
    mode: str = 'test'
    # ... rest of config ...

CONFIG = AnalysisConfig(mode='full')  # Set your mode
```

---

### Step 2: Replace Data Loading Code

**❌ OLD (Delete from notebook):**
```python
# Cell: Load Station Data
stations_path = Path('../Data/RailroadStationsSpain2017.shp')
stations = gpd.read_file(stations_path)
stations['Longitude'] = stations.geometry.x
stations['Latitude'] = stations.geometry.y
# ... 50 more lines ...

# Cell: Load Schedule Data
schedule_1990 = pd.read_excel('../Data/TN_Ferrocarril_1990.xlsx')
# ... validation code ...
# ... preprocessing ...
# ... 100 more lines ...

# Cell: Calculate Distances
coords = np.column_stack([stations['Longitude'], stations['Latitude']])
# ... haversine calculation ...
# ... 30 more lines ...
```

**✅ NEW (Replace with 3 lines):**
```python
# Cell: Load All Data
loader = RailwayDataLoader(CONFIG)
success = loader.load_all_data()

if success:
    stations = loader.stations
    schedule_1990 = loader.schedules[CONFIG.year_baseline]
    schedule_2017 = loader.schedules[CONFIG.year_comparison]
    distance_matrix = loader.distance_matrix
else:
    raise ValueError("Data loading failed. Check validation report above.")
```

**✨ Benefits:**
- Integrated validation
- Automatic preprocessing
- Error handling
- Validation report
- **Reduces ~200 lines to 10 lines**

---

### Step 3: Replace Utility Functions

**❌ OLD (Delete these cells):**
```python
# Cell: Distance Functions
def haversine_distance(coord1, coord2):
    lon1, lat1 = np.radians(coord1)
    lon2, lat2 = np.radians(coord2)
    # ... 20 lines ...
    return distance

def haversine_matrix(coords):
    # ... 30 lines ...
    return matrix

# Cell: Statistical Functions  
def gini_coefficient(values):
    # ... 25 lines ...
    return gini

def lorenz_curve(values):
    # ... 15 lines ...
    return x, y

# Cell: Time Conversions
def time_to_slot(hour, minute, slot_size=5):
    # ... 10 lines ...
    return slot

def slot_to_time(slot, slot_size=5):
    # ... 10 lines ...
    return hour, minute

# Cell: Parallel Processing
def parallel_map(func, iterable, n_cores):
    # ... 30 lines ...
    return results
```

**✅ NEW (Already imported at top):**
```python
# Just use them!
distance = haversine_distance(madrid_coords, barcelona_coords)
gini = gini_coefficient(service_frequencies)
slot = time_to_slot(12, 30)
results = parallel_map(compute_metric, station_pairs, n_cores=12)
```

**✨ Benefits:**
- **Reduces ~150 lines to 0 lines** (already imported)
- Functions are tested and documented
- Can reuse across projects

---

### Step 4: Simplified Notebook Structure

**New notebook outline:**

```python
# ============================================================================
# Cell 1: CONFIGURATION
# ============================================================================
# ... imports and CONFIG definition (see Step 1) ...

# ============================================================================
# Cell 2: LOAD DATA
# ============================================================================
loader = RailwayDataLoader(CONFIG)
loader.load_all_data()
stations = loader.stations
schedule_1990 = loader.schedules[1990]
schedule_2017 = loader.schedules[2017]

# ============================================================================
# Cell 3: BUILD TEMPORAL NETWORKS
# ============================================================================
# Your core analysis logic
# (This is still in notebook, but cleaner now)

class TemporalNetworkBuilder:
    """Build time-expanded network from schedule data"""
    # Your implementation
    pass

network_1990 = TemporalNetworkBuilder(CONFIG).build(schedule_1990, stations)
network_2017 = TemporalNetworkBuilder(CONFIG).build(schedule_2017, stations)

# ============================================================================
# Cell 4: ACCESSIBILITY CALCULATIONS
# ============================================================================
# Your accessibility calculation logic
# (Uses imported utilities: parallel_map, time_to_slot, etc.)

class AccessibilityCalculator:
    """Calculate temporal accessibility metrics"""
    # Your implementation
    pass

calc_1990 = AccessibilityCalculator(network_1990, CONFIG)
calc_2017 = AccessibilityCalculator(network_2017, CONFIG)

# Compute accessibility matrices
accessibility_1990 = calc_1990.compute_all_pairs()
accessibility_2017 = calc_2017.compute_all_pairs()

# ============================================================================
# Cell 5: LATENCY ANALYSIS
# ============================================================================
from analysis import LatencyAnalyzer

latency_analyzer = LatencyAnalyzer(calc_1990, calc_2017, stations, CONFIG)
latency_results = latency_analyzer.calculate_comprehensive_latency_effects()

# ============================================================================
# Cell 6: STATISTICAL ANALYSIS
# ============================================================================
# Gini coefficient
gini_1990 = gini_coefficient(service_freq_1990)
gini_2017 = gini_coefficient(service_freq_2017)

# Bootstrap CIs
mean_1990, ci_low_1990, ci_up_1990 = bootstrap_confidence_interval(
    accessibility_1990.flatten(),
    np.mean,
    n_bootstrap=1000
)

# ============================================================================
# Cell 7: VISUALIZATIONS
# ============================================================================
# Your plots (can also be modularized if desired)

# Lorenz curve
x, y = lorenz_curve(service_frequencies)
plt.plot(x, y)
plt.plot([0, 1], [0, 1], 'k--')
plt.xlabel('Cumulative population')
plt.ylabel('Cumulative services')
plt.title('Service Inequality (Lorenz Curve)')

# ... more plots ...

# ============================================================================
# Cell 8: VERIFICATION & VALIDATION
# ============================================================================
from validation import PaperClaimsVerifier, SensitivityAnalyzer

# Verify claims
verifier = PaperClaimsVerifier(tolerance_pct=5.0)
verification_df = verifier.verify_all_claims(results)

# Sensitivity analysis
sensitivity_analyzer = SensitivityAnalyzer(CONFIG, run_analysis_function, n_jobs=12)
sensitivity_results = sensitivity_analyzer.run_full_sensitivity_analysis()

# ============================================================================
# Cell 9: GENERATE PUBLICATION MATERIALS
# ============================================================================
from publication import MethodsSectionGenerator, SupplementaryMaterialsGenerator

# Methods section
methods_gen = MethodsSectionGenerator(CONFIG)
methods_gen.save_methods_section('output/methods.md')

# Supplementary materials
supp_gen = SupplementaryMaterialsGenerator('output/supplementary')
supp_gen.generate_complete_supplementary(
    verification_df,
    sensitivity_results,
    latency_results,
    station_results,
    accessibility_index_doc,
    CONFIG
)
```

---

## 📊 Before vs After Comparison

| Aspect | Before | After | Improvement |
|--------|--------|-------|-------------|
| **Notebook length** | ~2000 lines | ~500 lines | **75% reduction** |
| **Utility functions** | ~150 lines | 0 lines (imported) | **100% removed** |
| **Data loading** | ~200 lines | ~10 lines | **95% reduction** |
| **Validation code** | ~100 lines | 0 lines (automatic) | **100% removed** |
| **Maintainability** | ❌ Difficult | ✅ Easy | **Much better** |
| **Reusability** | ❌ None | ✅ High | **Can reuse modules** |
| **Testability** | ❌ Hard | ✅ Easy | **Each module testable** |
| **Readability** | ⚠️ Poor | ✅ Excellent | **Focuses on analysis** |

---

## 🔧 What Should Stay in Notebook

Keep these in the notebook (domain-specific logic):

1. ✅ **Network construction logic** (TemporalNetworkBuilder)
   - Specific to your railway analysis
   - Uses imported utilities

2. ✅ **Accessibility calculation** (AccessibilityCalculator)
   - Your core analysis methodology
   - Uses imported parallel processing

3. ✅ **Visualizations**
   - Can optionally move to `src/visualization/` later
   - But OK to keep in notebook for flexibility

4. ✅ **Exploratory analysis**
   - Interactive exploration
   - Experimentation

---

## 🚀 Quick Migration Checklist

- [ ] Add `sys.path.append('src')` at top
- [ ] Import utilities from `src/utils/`
- [ ] Replace data loading with `RailwayDataLoader`
- [ ] Delete duplicate utility function cells
- [ ] Update function calls to use imported versions
- [ ] Test that notebook runs end-to-end
- [ ] Verify outputs match previous results
- [ ] Remove old commented-out code
- [ ] Add markdown cell explaining new structure

---

## 💡 Tips

1. **Migrate incrementally**: Don't refactor everything at once
   - Start with data loading
   - Then utilities
   - Finally analysis modules

2. **Test frequently**: Run notebook after each change
   - Ensure outputs match
   - Check for import errors

3. **Keep backup**: Save original notebook as `..._BACKUP.ipynb`
   - Can revert if needed

4. **Document changes**: Add markdown cells explaining new structure

5. **Use IPython magic for profiling**:
   ```python
   %time loader.load_all_data()  # Check performance
   ```

---

## 🆘 Troubleshooting

### ImportError: No module named 'src'

**Solution:**
```python
import sys
from pathlib import Path
sys.path.append(str(Path.cwd().parent / 'src'))  # Adjust path as needed
```

### Module not updating after changes

**Solution:**
```python
# Reload module
import importlib
importlib.reload(module_name)
```

Or restart kernel.

### "AttributeError: module has no attribute..."

**Solution:** Check your import statement matches function names in module.

---

## 📚 Next Steps

After refactoring:

1. **Further modularization** (optional):
   - Move TemporalNetworkBuilder to `src/network/`
   - Move AccessibilityCalculator to `src/analysis/`

2. **Add tests**:
   - Create `tests/` directory
   - Write unit tests for modules

3. **CI/CD**:
   - Set up GitHub Actions
   - Automated testing on push

---

## ✅ Success Criteria

Your refactoring is successful when:

- ✅ Notebook runs without errors
- ✅ Results match previous version (within numerical tolerance)
- ✅ Notebook is <500 lines
- ✅ Code is more readable and maintainable
- ✅ Functions are reusable
- ✅ Validation is automatic

---

**Happy refactoring! 🎉**

*If you have questions, check individual module documentation:*
```python
help(RailwayDataLoader)
help(haversine_distance)
# etc.
```

