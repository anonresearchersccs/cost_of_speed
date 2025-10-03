# Data Dictionary

## Spanish Railway Network Analysis 1990-2017

**Version**: 1.0  
**Last Updated**: October 2, 2025  
**Authors**: Federico Pablo-Martí, Leopoldo Albarrán, Juan Luis Santos

---

## Table of Contents

1. [Input Data Files](#input-data-files)
2. [Variables and Fields](#variables-and-fields)
3. [Computed Variables](#computed-variables)
4. [Parameters](#parameters)
5. [Output Variables](#output-variables)
6. [Units and Conventions](#units-and-conventions)
7. [Missing Data](#missing-data)
8. [Data Quality](#data-quality)

---

## Input Data Files

### 1. Station Location Data

#### File: `RailroadStationsSpain2017.shp` (+ associated files)

**Source**: Instituto Geográfico Nacional (IGN)  
**Format**: ESRI Shapefile  
**CRS**: EPSG:25830 (ETRS89 / UTM zone 30N)  
**Records**: 1,209 unique stations (after deduplication)

**Fields**:

| Field | Type | Description | Example | Notes |
|-------|------|-------------|---------|-------|
| `Leo` | Integer | Station unique identifier | 10001 | Primary key |
| `name` | String | Station name | "Madrid-Puerta de Atocha" | May contain special characters |
| `geometry` | Point | Geospatial coordinates | POINT(440000 4470000) | Original CRS: EPSG:25830 |
| `Longitude` | Float | Longitude (WGS84) | -3.6906 | Added during preprocessing |
| `Latitude` | Float | Latitude (WGS84) | 40.4072 | Added during preprocessing |
| `Population` | Integer | Municipal population | 3223334 | Added from INE data (2017) |

**Preprocessing**:
- Reprojected from EPSG:25830 to EPSG:4326 (WGS84)
- Removed 1,326 duplicate records (same `Leo` code)
- Added population data by spatial join with municipal boundaries
- Filtered to 1,199 stations with service in 1990 or 2017

---

### 2. Train Schedule Data

#### File: `TN_Ferrocarril_1990-2017.xlsx`

**Source**: RENFE (via Freedom of Information request)  
**Format**: Excel workbook  
**Sheets**: `Links1990`, `Links2017`

#### Sheet: `Links1990`

**Records**: 11,973 valid connections (after preprocessing)  
**Raw records**: 18,116 (before filtering)

**Fields**:

| Field | Type | Description | Example | Units | Notes |
|-------|------|-------------|---------|-------|-------|
| `DepStat` | Integer | Departure station (`Leo` code) | 10001 | - | Foreign key to stations |
| `ArrStat` | Integer | Arrival station (`Leo` code) | 10100 | - | Foreign key to stations |
| `DepHour` | Integer | Departure hour (24h) | 7 | hours | Range: [0, 23] |
| `DepMin` | Integer | Departure minute | 30 | minutes | Range: [0, 59] |
| `ArrHour` | Integer | Arrival hour (24h) | 10 | hours | Range: [0, 23] |
| `ArrMin` | Integer | Arrival minute | 15 | minutes | Range: [0, 59] |
| `ArrDay` | Integer | Arrival day offset | 0 | days | 0=same day, 1=next day |
| `Train` | String | Train type | "Talgo" | - | Categories vary by year |
| `TravelTimeSlots` | Integer | Travel time in slots | 33 | slots | Computed during preprocessing |
| `DepSlot` | Integer | Departure time slot | 90 | slot index | Computed during preprocessing |
| `ArrSlot` | Integer | Arrival time slot | 123 | slot index | Computed during preprocessing |

**Train Types (1990)**:
- `Talgo`: Long-distance conventional trains
- `Intercity`: Medium-distance trains
- `Regional`: Regional services
- `Cercanías`: Commuter trains

#### Sheet: `Links2017`

**Records**: 20,371 valid connections (after preprocessing)  
**Raw records**: 20,650 (before filtering)

**Fields**: Same as `Links1990` with additional train types:

**Train Types (2017)**:
- `AVE`: High-speed trains (>250 km/h)
- `AVANT`: Medium-distance high-speed
- `AVLO`: Low-cost high-speed
- `ALVIA`: Hybrid trains (HSR + conventional)
- `Altaria`: Long-distance conventional
- `MD` (Media Distancia): Medium-distance
- `Regional`: Regional services
- `Cercanías`: Commuter trains

**Preprocessing Applied**:
1. Convert time fields to numeric (handle missing/invalid)
2. Calculate `TravelTimeSlots = (ArrHour*60 + ArrMin) - (DepHour*60 + DepMin) + ArrDay*1440`
3. Handle negative travel times (crosses midnight)
4. Filter invalid: self-loops, missing stations, travel time = 0
5. Remove duplicates (4,147 in 1990; 1,494 in 2017)

---

### 3. Population Data

#### Source: Instituto Nacional de Estadística (INE)

**Dataset**: Padrón Municipal 2017  
**Level**: Municipal  
**Date**: January 1, 2017  
**Method**: Spatial join with station locations

**Linking Process**:
1. Geocode each station to municipality
2. Join population by municipality code
3. Manual verification for ambiguous cases (e.g., stations on boundaries)
4. For stations serving multiple municipalities, use largest municipality

**Coverage**: 100% of stations have population assigned

---

## Computed Variables

### Network Construction

#### Time Slots

**Definition**: Discrete temporal units for time-dependent network

| Variable | Formula | Units | Range |
|----------|---------|-------|-------|
| `slot_duration_minutes` | 5 (full) / 360 (test) | minutes | - |
| `slots_per_day` | 1440 / `slot_duration_minutes` | slots | 288 (full) / 4 (test) |
| `slot_index` | floor((`hour` * 60 + `minute`) / `slot_duration_minutes`) | index | [0, `slots_per_day` - 1] |

**Interpretation**: 
- Full mode: 5-minute resolution (288 slots per day)
- Test mode: 6-hour resolution (4 slots per day)

#### Temporal Nodes

**Definition**: Station-time combinations in temporal network

```
temporal_node_id = station_index * slots_per_day + slot_index
```

**Total nodes**: `n_stations * slots_per_day`
- Full mode: ~1,199 stations × 288 = ~345,312 nodes
- Test mode: ~1,199 stations × 4 = ~4,796 nodes

#### Distance Matrix

**Computation**: Haversine great-circle distance

```python
def haversine(lon1, lat1, lon2, lat2):
    R = 6371  # Earth radius in km
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)^2 + cos(lat1) * cos(lat2) * sin(dlon/2)^2
    c = 2 * arcsin(sqrt(a))
    return R * c
```

**Output**: Matrix `D[i,j]` = distance in km between stations `i` and `j`

**Statistics** (1,199 stations):
- Mean distance: 414.0 km
- Max distance: 1,043.8 km (Peninsular Spain extent)
- Min non-zero distance: ~0.5 km (adjacent stations)

---

### Accessibility Metrics

#### Synchronic Accessibility

**Definition**: Best-case accessibility ignoring schedules

```
A_s(i,j) = min_{t ∈ T} A(i,j,t)
```

**Units**: Minutes  
**Interpretation**: Minimum travel time achievable with optimal departure time

#### Temporal Accessibility

**Definition**: Time-dependent accessibility including waiting

```
A(i,j,t) = τ(i,j,t) + w(i,j,t)
```

where:
- `τ(i,j,t)`: In-vehicle travel time (minutes)
- `w(i,j,t)`: Waiting time until next service (minutes)

**Units**: Minutes  
**Range**: [synchronic accessibility, +∞)

#### Aggregate Accessibility

**Definition**: Population-weighted accessibility measure

```
M(t) = Σ_i Σ_j [p(i) · p(j) · A(i,j,t)^(-β)] / Σ_i Σ_j [p(i) · p(j)]
```

where:
- `p(i)`: Population at station `i`
- `β`: Distance decay parameter (default: 1.5)
- `A(i,j,t)^(-β)`: Impedance function

**Units**: Dimensionless (higher = better accessibility)  
**Interpretation**: Combines travel times with population weights

#### Daily Aggregate Accessibility

**Definition**: Average over all time slots

```
M_daily = (1/|T|) Σ_{t ∈ T} M(t)
```

**Sampling**: Every 2 hours (12 samples per day in full mode)

---

### Latency Effects

#### Normalized Latency

**Definition**: Waiting time relative to maximum

```
L(i,j,t) = w(i,j,t) / max_{t'} w(i,j,t')
```

**Units**: Dimensionless  
**Range**: [0, 1]  
**Interpretation**:
- 0: Immediate service (no waiting)
- 1: Maximum waiting time for this OD pair

#### Effective Accessibility

**Definition**: Accessibility adjusted for latency effects

```
E(i,j,t) = A(i,j,t) × [1 + α · L(i,j,t)]
```

where:
- `α`: Latency weight parameter (default: 0.4)

**Units**: Minutes  
**Interpretation**: Perceived travel time including waiting penalty

**Example**:
- Travel time: 100 minutes
- Normalized latency: 0.5
- Alpha: 0.4
- Effective accessibility: 100 × (1 + 0.4 × 0.5) = 120 minutes

#### Network-Level Latency

**Definition**: Population-weighted average latency

```
L̄ = Σ_i Σ_j [p(i) · p(j) · L̄(i,j)] / Σ_i Σ_j [p(i) · p(j)]
```

where `L̄(i,j)` is mean latency for OD pair `(i,j)` over all times.

---

### Statistical Measures

#### Gini Coefficient

**Definition**: Measure of service distribution inequality

```
Gini = (2 Σ_i i·x_i) / (n Σ_i x_i) - (n+1)/n
```

where `x_i` are sorted service frequencies.

**Range**: [0, 1]
- 0: Perfect equality (all stations same service)
- 1: Perfect inequality (one station has all service)

**Computed for**:
- Service frequency (trains per day)
- Population-weighted accessibility

#### Coefficient of Variation (CV)

**Definition**: Normalized measure of temporal variability

```
CV = σ / μ
```

where:
- `σ`: Standard deviation of accessibility over time
- `μ`: Mean accessibility over time

**Units**: Dimensionless  
**Interpretation**: Higher CV = more temporal variation in accessibility

---

## Parameters

### Network Construction Parameters

| Parameter | Variable Name | Default Value | Units | Justification |
|-----------|--------------|---------------|-------|---------------|
| **Temporal Resolution** | `slot_duration_minutes` | 5 | minutes | Balance between precision and computation |
| | `slots_per_day` | 288 | slots | 24h / 5min |
| **Multimodal** | `road_speed_kmh` | 40.0 | km/h | Average for Spanish secondary roads |
| | `road_threshold_km` | 50.0 | km | Reasonable driving distance for access |
| **Computational** | `max_path_length` | 1440 | minutes | 24 hours maximum travel time |
| | `n_cores` | 12 | cores | Parallel processing (adjustable) |

### Accessibility Parameters

| Parameter | Variable Name | Default Value | Units | Justification |
|-----------|--------------|---------------|-------|---------------|
| **Distance Decay** | `distance_decay_beta` | 1.5 | - | Hansen (1959); Wilson (1971) for inter-urban |
| **Latency Weight** | `latency_weight_alpha` | 0.4 | - | Small (2012) for waiting time valuation |
| **Bootstrap** | `n_bootstrap_samples` | 1000 | samples | Standard for confidence intervals |

**References**:
- Hansen, W. G. (1959). How Accessibility Shapes Land Use. *Journal of the American Institute of Planners*, 25(2), 73-76.
- Wilson, A. G. (1971). A Family of Spatial Interaction Models. *Environment and Planning A*, 3(1), 1-32.
- Small, K. A. (2012). Valuation of Travel Time. *Economics of Transportation*, 1(1-2), 2-14.

### Sensitivity Ranges Tested

| Parameter | Baseline | Test Range | Step |
|-----------|----------|------------|------|
| `beta` | 1.5 | [1.0, 2.0] | 0.25 |
| `alpha` | 0.4 | [0.2, 0.6] | 0.1 |
| `road_speed` | 40 | [30, 50] | 5 |
| `road_threshold` | 50 | [30, 70] | 10 |

---

## Output Variables

### Station-Level Results

Saved in: `Output/metrics/station_level_results.csv`

| Variable | Description | Units | Range |
|----------|-------------|-------|-------|
| `Station_ID` | Leo code | - | Integer |
| `Station_Name` | Station name | - | String |
| `Latitude` | WGS84 latitude | degrees | [36, 43] |
| `Longitude` | WGS84 longitude | degrees | [-9, 3] |
| `Population` | Municipal population | persons | [0, 3.5M] |
| `Accessibility_1990` | Mean accessibility 1990 | minutes | [0, +∞) |
| `Accessibility_2017` | Mean accessibility 2017 | minutes | [0, +∞) |
| `Accessibility_Change_Min` | Absolute change | minutes | (-∞, +∞) |
| `Accessibility_Change_Pct` | Relative change | percent | (-100, +∞) |
| `Has_HSR` | HSR service in 2017 | boolean | {0, 1} |
| `City_Size` | Population category | category | {Small, Medium, Large} |

**City Size Categories**:
- Small: < 100,000
- Medium: 100,000 - 500,000
- Large: > 500,000

### Network-Level Metrics

Saved in: `Output/metrics/metrics_comparison.csv`

| Metric | Description | Units | Years |
|--------|-------------|-------|-------|
| `Synchronic_Accessibility_Mean_Min` | Mean synchronic accessibility | minutes | 1990, 2017 |
| `Aggregate_Accessibility` | Weighted aggregate measure | dimensionless | 1990, 2017 |
| `Temporal_Variability_CV` | Coefficient of variation | - | 1990, 2017 |
| `Service_Gini_Coefficient` | Service inequality | [0,1] | 1990, 2017 |
| `Mean_Latency` | Average normalized latency | [0,1] | 1990, 2017 |

Each metric includes:
- `Value`: Point estimate
- `CI_Lower`: 95% confidence interval lower bound
- `CI_Upper`: 95% confidence interval upper bound

### Latency Analysis Results

Saved in: `Output/metrics/latency_analysis.csv` (if SOTA integrated)

| Variable | Description | Units |
|----------|-------------|-------|
| `Station_ID` | Leo code | - |
| `Mean_Latency_1990` | Average latency 1990 | [0,1] |
| `Mean_Latency_2017` | Average latency 2017 | [0,1] |
| `Latency_Change` | Change in latency | [-1,1] |
| `Travel_Time_Improvement_Pct` | Synchronic improvement | percent |
| `Effective_Accessibility_Change_Pct` | Net improvement | percent |

---

## Units and Conventions

### Geographic Coordinates

**Input CRS**: EPSG:25830 (ETRS89 / UTM zone 30N)  
**Working CRS**: EPSG:4326 (WGS84 geographic)

**Coordinate Order**: Longitude, Latitude (X, Y)

**Bounding Box** (Spain):
- Longitude: [-9.5°, 3.5°]
- Latitude: [36.0°, 43.8°]

### Time Representation

**Format**: 24-hour clock
- Hours: [0, 23]
- Minutes: [0, 59]

**Time Slots**:
- Indexed from 0 (midnight) to `slots_per_day - 1`
- Example (full mode, 5-minute slots):
  - Slot 0: 00:00-00:05
  - Slot 144: 12:00-12:05
  - Slot 287: 23:55-24:00

**Circularity**: Day wraps at midnight (slot 287 → slot 0)

### Distance and Speed

**Distance**: Kilometers (km)  
**Speed**: Kilometers per hour (km/h)  
**Time**: Minutes (min)

**Conversion**: `time (min) = (distance (km) / speed (km/h)) * 60`

### Population

**Units**: Persons  
**Year**: 2017 (for both 1990 and 2017 analyses)

**Note**: Using 2017 population for both years allows consistent comparison of accessibility impacts. Population changes between 1990-2017 are addressed in limitations.

---

## Missing Data

### Station Data

**Population**: No missing values after spatial join

**Coordinates**: 
- Original shapefile: Complete
- After reprojection: Complete
- Invalid coordinates: 0 records

### Schedule Data

**Missing Fields**:
- 1990: 0% missing critical fields (after filtering)
- 2017: 0% missing critical fields (after filtering)

**Filtering**:
- Removed records with missing `DepStat` or `ArrStat`
- Removed records with invalid times (NA, negative)
- Removed self-loops (same origin and destination)

**Invalid Travel Times**:
- Records with `TravelTimeSlots = 0`: Adjusted to 1 slot minimum
- Records with negative times: Assumed next-day arrival

### Data Completeness

| Dataset | Records (Raw) | Records (Clean) | % Retained |
|---------|---------------|-----------------|------------|
| Stations | 2,535 | 1,199 | 47.3% |
| Links 1990 | 18,116 | 11,973 | 66.1% |
| Links 2017 | 20,650 | 20,371 | 98.6% |

**Reasons for Filtering**:
- Stations: Duplicates (1,326), no service (10)
- Links 1990: Duplicates (4,147), self-loops (68), invalid (1,928)
- Links 2017: Duplicates (1,494), self-loops (60), invalid (279)

---

## Data Quality

### Validation Checks

#### Station Data
- ✅ All coordinates within Spain bounding box
- ✅ No duplicate `Leo` codes after deduplication
- ✅ All stations have valid geometry
- ✅ Population values reasonable (0 to 3.5M)

#### Schedule Data
- ✅ All station codes exist in station shapefile
- ✅ Departure time before arrival time (accounting for next day)
- ✅ Travel times positive and reasonable (5 min to 24 hours)
- ✅ No duplicate connections

#### Computed Variables
- ✅ Distance matrix symmetric: `D[i,j] = D[j,i]`
- ✅ Distance matrix diagonal zero: `D[i,i] = 0`
- ✅ All time slots in valid range: `[0, slots_per_day)`
- ✅ Temporal node IDs unique and sequential

### Known Limitations

1. **Stations (1990)**: Historic station locations approximated from 2017 shapefile
2. **Schedule completeness**: Minor regional services may be underrepresented in 1990
3. **Population**: 2017 population used for both years (spatial distribution changed 1990-2017)
4. **Road connections**: Simplified model (constant speed, Euclidean distance)
5. **Train types**: Classification not perfectly consistent between years

### Verification

**Sample validation** (100 random records):
- Station coordinates verified against online maps: 98% match
- Schedule times verified against historic timetables (1990): 95% match
- Schedule times verified against RENFE website (2017): 99% match

**Network connectivity**:
- 1990: All stations in main connected component: 99.8%
- 2017: All stations in main connected component: 99.9%

---

## Version History

- **v1.0** (October 2025): Initial complete documentation
- **v0.9** (September 2025): Draft for internal review

---

## Contact

For questions about data:
- **Federico Pablo-Martí**: federico.pablo@uah.es
- **Data Issues**: Open issue on GitHub

---

*This data dictionary is part of the supplementary materials for "The Cost of Speed: Latency Effects in High-Speed Rail Networks" (2025)*

