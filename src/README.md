# SOTA Enhancement Modules

This directory contains publication-ready enhancement modules for the temporal network analysis.

## 📦 Package Structure

```
src/
├── __init__.py                           # Package initialization
│
├── utils/                                # 🔧 Utility Functions
│   ├── __init__.py
│   ├── geospatial.py                    # Distance calculations (haversine)
│   ├── statistics.py                    # Gini, Lorenz, bootstrap CI
│   ├── time_utils.py                    # Time-slot conversions
│   └── parallel.py                      # Parallel processing helpers
│
├── data/                                 # 📊 Data Processing
│   ├── __init__.py
│   ├── data_validator.py                # Data quality validation
│   └── data_loader.py                   # Railway data loading
│
├── validation/                           # ✅ Verification & Validation
│   ├── __init__.py
│   ├── claims_verification.py           # Verify paper claims
│   └── sensitivity_analysis.py          # Parameter robustness testing
│
├── metrics/                              # 📈 Accessibility Metrics
│   ├── __init__.py
│   └── accessibility_index.py           # Explicit index calculation
│
├── analysis/                             # 🔬 Analysis Modules
│   ├── __init__.py
│   └── latency_analyzer.py              # Latency effects analysis
│
└── publication/                          # 📝 Publication Materials
    ├── __init__.py
    ├── methods_section_generator.py     # Auto-generate methods text
    └── supplementary_generator.py       # Supplementary materials

```

## 🚀 Quick Start

### Basic Usage in Notebook

```python
# Add to notebook imports
import sys
sys.path.append('src')

# Import utilities
from utils import haversine_distance, gini_coefficient, time_to_slot
from data import RailwayDataLoader, DataValidator

# Load data with validation
loader = RailwayDataLoader(CONFIG)
if loader.load_all_data():
    stations = loader.stations
    schedule_1990 = loader.schedules[1990]
    schedule_2017 = loader.schedules[2017]
    distances = loader.distance_matrix
```

## 📚 Module Documentation

### 1. Utils Package

#### Geospatial (`utils/geospatial.py`)
Distance calculations using haversine formula.

```python
from utils import haversine_distance, haversine_matrix

# Distance between two points
madrid = [-3.7038, 40.4168]  # [lon, lat]
barcelona = [2.1734, 41.3851]
distance = haversine_distance(madrid, barcelona)
print(f"Distance: {distance:.1f} km")  # 504.6 km

# Distance matrix for all stations
coords = stations[['Longitude', 'Latitude']].values
dist_matrix = haversine_matrix(coords)
```

**Functions:**
- `haversine_distance(coord1, coord2)` → float (km)
- `haversine_matrix(coords)` → ndarray (n×n)
- `validate_coordinates(lon, lat, region='spain')` → bool

#### Statistics (`utils/statistics.py`)
Statistical metrics for inequality and uncertainty analysis.

```python
from utils import gini_coefficient, lorenz_curve, bootstrap_confidence_interval

# Gini coefficient (inequality)
services = [5, 10, 15, 50, 100]
gini = gini_coefficient(services)
print(f"Gini: {gini:.3f}")

# Bootstrap confidence intervals
data = np.array([10, 20, 30, 40, 50])
mean, lower, upper = bootstrap_confidence_interval(data, np.mean, confidence=0.95)
print(f"Mean: {mean:.1f} [95% CI: {lower:.1f}, {upper:.1f}]")

# Lorenz curve for plotting
x, y = lorenz_curve(services)
plt.plot(x, y)
```

**Functions:**
- `gini_coefficient(values)` → float [0, 1]
- `lorenz_curve(values)` → (x, y) arrays
- `bootstrap_confidence_interval(data, statistic, ...)` → (estimate, lower, upper)
- `coefficient_of_variation(values)` → float

#### Time Utils (`utils/time_utils.py`)
Time conversions for temporal network analysis.

```python
from utils import time_to_slot, slot_to_time, minutes_to_hhmm

# Convert time to slot index
slot = time_to_slot(12, 30, slot_size=5)  # 150
print(f"12:30 → Slot {slot}")

# Convert back
hour, minute = slot_to_time(150, slot_size=5)  # (12, 30)

# Format durations
duration_str = format_duration(150)  # "2h 30min"
```

**Functions:**
- `time_to_slot(hour, minute, slot_size=5)` → int
- `slot_to_time(slot, slot_size=5)` → (hour, minute)
- `minutes_to_hhmm(minutes)` → str
- `hhmm_to_minutes(time_str)` → int
- `format_duration(minutes)` → str

#### Parallel Processing (`utils/parallel.py`)
Efficient parallel computation helpers.

```python
from utils import parallel_map, parallel_starmap

# Parallel map
def square(x):
    return x ** 2

results = parallel_map(square, range(1000), n_cores=4)

# Parallel starmap (multiple arguments)
def add(x, y):
    return x + y

args_list = [(1, 2), (3, 4), (5, 6)]
results = parallel_starmap(add, args_list, n_cores=4)
```

**Functions:**
- `parallel_map(func, iterable, n_cores=None)` → list
- `parallel_starmap(func, iterable_of_tuples, n_cores=None)` → list
- `get_optimal_chunksize(n_tasks, n_cores)` → int
- `estimate_parallel_speedup(n_tasks, n_cores)` → float

---

### 2. Data Package

#### Data Validator (`data/data_validator.py`)
Comprehensive data quality validation.

```python
from data import DataValidator

validator = DataValidator()

# Validate schedule data
is_valid = validator.validate_schedule_data(schedule_df, year=1990)

# Validate stations
is_valid = validator.validate_stations_data(stations_gdf)

# Check consistency
validator.validate_schedule_stations_consistency(schedule_df, stations_gdf)

# Get report
print(validator.get_validation_report())
```

**Key Methods:**
- `validate_schedule_data(df, year)` → bool
- `validate_stations_data(gdf)` → bool
- `validate_schedule_stations_consistency(schedule, stations)` → bool
- `get_validation_report()` → str

#### Data Loader (`data/data_loader.py`)
Integrated data loading with validation.

```python
from data import RailwayDataLoader

loader = RailwayDataLoader(CONFIG)

# Load all data
if loader.load_all_data():
    # Access loaded data
    stations = loader.stations              # GeoDataFrame
    schedule_1990 = loader.schedules[1990]  # DataFrame
    schedule_2017 = loader.schedules[2017]  # DataFrame
    distances = loader.distance_matrix      # ndarray
    
    # Query utilities
    madrid = loader.get_station_by_name('Madrid')
    barcelona = loader.get_station_by_name('Barcelona')
    dist = loader.get_distance(madrid['Leo'], barcelona['Leo'])
```

**Key Methods:**
- `load_all_data()` → bool
- `get_station_by_id(station_id)` → Series
- `get_station_by_name(name)` → Series
- `get_distance(station1_id, station2_id)` → float

---

### 3. Validation Package

#### Claims Verification (`validation/claims_verification.py`)
Verify every numerical claim in the paper.

```python
from validation import PaperClaimsVerifier

verifier = PaperClaimsVerifier(tolerance_pct=5.0)
verification_df = verifier.verify_all_claims(analysis_results)

# Save reports
verifier.save_report('output/verification_report.csv')
verifier.generate_latex_table('output/verification_table.tex')
```

**Purpose:** Ensures all numbers in paper match computed results (prevents errors in publication).

#### Sensitivity Analysis (`validation/sensitivity_analysis.py`)
Test robustness to parameter variations.

```python
from validation import SensitivityAnalyzer

analyzer = SensitivityAnalyzer(CONFIG, analysis_function, n_jobs=12)
results = analyzer.run_full_sensitivity_analysis(parameters=['beta', 'alpha'])

# Generate visualizations
fig = analyzer.generate_tornado_plot('aggregate_accessibility')
figs = analyzer.generate_parameter_sweep_plots(output_dir='output/sensitivity/')
summary = analyzer.generate_summary_table('output/sensitivity_summary.csv')
```

**Purpose:** Demonstrates findings are robust to reasonable parameter variations.

---

### 4. Metrics Package

#### Accessibility Index (`metrics/accessibility_index.py`)
Explicit accessibility index calculation with 3 normalization methods.

```python
from metrics import AccessibilityIndexCalculator

calculator = AccessibilityIndexCalculator(
    stations=stations_df,
    normalization_method='inverse_time'  # or 'min_max', 'z_score'
)

# Establish baseline
calculator.establish_baseline(accessibility_1990, reference_year=1990)

# Calculate indices
index_1990 = calculator.calculate_index(accessibility_1990, year=1990)
index_2017 = calculator.calculate_index(accessibility_2017, year=2017)

# Compare years
comparison = calculator.compare_years(accessibility_1990, accessibility_2017)

# Summarize by city size
summary = calculator.summarize_by_city_size(comparison)

# Generate documentation
doc = calculator.document_normalization_choice()
```

**Purpose:** Provides transparent, explicit definition of accessibility indices for paper.

---

### 5. Analysis Package

#### Latency Analyzer (`analysis/latency_analyzer.py`)
**THE PAPER'S MAIN THEORETICAL CONTRIBUTION**

```python
from analysis import LatencyAnalyzer

analyzer = LatencyAnalyzer(calc_1990, calc_2017, stations, CONFIG)
results = analyzer.calculate_comprehensive_latency_effects()

# Generate publication materials
table = analyzer.generate_latency_table(results, 'output/latency_table.csv')
figures = analyzer.generate_latency_figures(results, 'output/figures/')
```

**Purpose:** Explicit calculation and reporting of latency effects (waiting time impacts).

---

### 6. Publication Package

#### Methods Section Generator (`publication/methods_section_generator.py`)
Auto-generate methods section with all formulas.

```python
from publication import MethodsSectionGenerator

generator = MethodsSectionGenerator(config=CONFIG)
methods_text = generator.generate_complete_methods()
generator.save_methods_section('output/methods.md', format='markdown')
```

#### Supplementary Generator (`publication/supplementary_generator.py`)
Generate complete supplementary materials.

```python
from publication import SupplementaryMaterialsGenerator

generator = SupplementaryMaterialsGenerator('output/supplementary')
generator.generate_complete_supplementary(
    verification_df=verification_results,
    sensitivity_results=sensitivity_results,
    latency_results=latency_results,
    station_results=station_data,
    accessibility_index_doc=index_doc,
    config=CONFIG
)
```

---

## 🔄 Integration with Notebook

### Recommended Refactoring

**Before:**
```python
# Cell with 200+ lines of utility functions
def haversine_distance(...):
    # implementation
def gini_coefficient(...):
    # implementation
# ... many more functions
```

**After:**
```python
# Clean imports
from utils import haversine_distance, gini_coefficient, time_to_slot
from data import RailwayDataLoader

# Now use them directly
distance = haversine_distance(coord1, coord2)
gini = gini_coefficient(values)
```

### Migration Steps

1. **Remove duplicate code from notebook:**
   - Delete utility functions that are now in `src/utils/`
   - Delete data loading classes that are now in `src/data/`

2. **Add imports at notebook top:**
   ```python
   import sys
   sys.path.append('src')
   
   # Import what you need
   from utils import *
   from data import RailwayDataLoader
   ```

3. **Replace data loading:**
   ```python
   # Old: Custom data loading code
   # New:
   loader = RailwayDataLoader(CONFIG)
   loader.load_all_data()
   ```

---

## 📊 Benefits of Modularization

### Before
- ❌ Notebook: 2000+ lines
- ❌ Hard to test individual components
- ❌ Code duplication
- ❌ Difficult to maintain
- ❌ Not reusable

### After
- ✅ Notebook: <500 lines (analysis only)
- ✅ Each module independently testable
- ✅ DRY principle (Don't Repeat Yourself)
- ✅ Easy to maintain and extend
- ✅ Reusable across projects

---

## 🧪 Testing

Each module includes example usage in `__main__` section:

```bash
# Test individual modules
python src/utils/geospatial.py
python src/utils/statistics.py
python src/data/data_loader.py
```

---

## 📈 Code Quality

All modules follow best practices:
- ✅ **Type hints** throughout
- ✅ **NumPy-style docstrings**
- ✅ **Examples** in docstrings
- ✅ **Error handling**
- ✅ **No linting errors**
- ✅ **Clean, readable code**

---

## 🆘 Support

For questions or issues:
1. Check module docstrings: `help(function_name)`
2. Run module examples: `python -m src.module_name`
3. Review this README

---

*Last Updated: October 2025*
*Status: ✅ Production-ready*
