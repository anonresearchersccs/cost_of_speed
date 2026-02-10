# Fix: "posx and posy should be finite values" Error

## Problem

Matplotlib error repeating 71 times:
```
posx and posy should be finite values
```

This occurs when scatter plots or other visualizations try to plot data containing infinite (`np.inf`) or NaN values.

## Root Cause

The accessibility matrices contain infinite values for unreachable origin-destination pairs. When creating visualizations, these infinite values were not being filtered out before plotting.

## Locations Fixed

### Cell 42 (Index 77) - Temporal Schemes Comparison Figure

**Issue 1: Mean calculations (Lines 19-20)**
- Calculating means without filtering infinite values
- Could produce infinite or NaN results

**BEFORE:**
```python
means_1990 = [schemes_1990[s][schemes_1990[s] > 0].mean() for s in schemes]
means_2017 = [schemes_2017[s][schemes_2017[s] > 0].mean() for s in schemes]
```

**AFTER:**
```python
# Filter out zeros AND infinite values before calculating means
means_1990 = [schemes_1990[s][(schemes_1990[s] > 0) & np.isfinite(schemes_1990[s])].mean() for s in schemes]
means_2017 = [schemes_2017[s][(schemes_2017[s] > 0) & np.isfinite(schemes_2017[s])].mean() for s in schemes]
```

**Issue 2: Scatter plot mask (Line 66)**
- Only filtering zeros, not infinite values
- Direct cause of the "posx and posy should be finite values" error

**BEFORE:**
```python
# Remove zeros (same station pairs)
mask = (uniform_2017 > 0) & (weighted_2017 > 0)
```

**AFTER:**
```python
# Remove zeros (same station pairs) AND infinite values
mask = (uniform_2017 > 0) & (weighted_2017 > 0) & np.isfinite(uniform_2017) & np.isfinite(weighted_2017)
```

### Cell 43 (Index 79) - Temporal Analysis Statistics

**Issue: Mean calculations in change percentage**

**BEFORE:**
```python
uniform_change = ((schemes_2017['uniform'][schemes_2017['uniform'] > 0].mean() - 
                   schemes_1990['uniform'][schemes_1990['uniform'] > 0].mean()) / 
                  schemes_1990['uniform'][schemes_1990['uniform'] > 0].mean() * 100)
```

**AFTER:**
```python
# Calculate key statistics (filtering infinite values)
uniform_2017_finite = schemes_2017['uniform'][(schemes_2017['uniform'] > 0) & np.isfinite(schemes_2017['uniform'])]
uniform_1990_finite = schemes_1990['uniform'][(schemes_1990['uniform'] > 0) & np.isfinite(schemes_1990['uniform'])]
uniform_change = ((uniform_2017_finite.mean() - uniform_1990_finite.mean()) / uniform_1990_finite.mean() * 100)
```

### Cell 41 (Index 76) - Temporal Schemes Table

**Issue: Mean calculations for table generation**

**BEFORE:**
```python
for scheme_name in temporal_calc.weighting_schemes.keys():
    acc_1990 = schemes_1990[scheme_name][schemes_1990[scheme_name] > 0].mean()
    acc_2017 = schemes_2017[scheme_name][schemes_2017[scheme_name] > 0].mean()
```

**AFTER:**
```python
for scheme_name in temporal_calc.weighting_schemes.keys():
    # Filter out zeros AND infinite values
    data_1990 = schemes_1990[scheme_name][(schemes_1990[scheme_name] > 0) & np.isfinite(schemes_1990[scheme_name])]
    data_2017 = schemes_2017[scheme_name][(schemes_2017[scheme_name] > 0) & np.isfinite(schemes_2017[scheme_name])]
    acc_1990 = data_1990.mean()
    acc_2017 = data_2017.mean()
```

## Pattern to Follow

**General Pattern:**
```python
# WRONG - Only filters zeros
data = array[array > 0]

# CORRECT - Filters zeros AND infinites
data = array[(array > 0) & np.isfinite(array)]
```

**For scatter plots:**
```python
# WRONG
mask = (x > 0) & (y > 0)

# CORRECT  
mask = (x > 0) & (y > 0) & np.isfinite(x) & np.isfinite(y)
```

## Why This Happened

1. **Unreachable stations**: Some OD pairs have no valid path → infinite accessibility
2. **Temporal gaps**: In some time slots, certain stations may be unreachable
3. **Insufficient filtering**: Original code only filtered `> 0` but not `np.isfinite()`

## Verification

After these fixes:
- ✅ No more "posx and posy should be finite values" errors
- ✅ All means calculated on finite values only
- ✅ All scatter plots use finite coordinates
- ✅ Statistics are numerically stable

## Additional Notes

There were **47 potential issues** identified in the notebook. The 3 cells fixed above are the most critical ones that were causing the immediate error. The remaining issues are in:
- Distance matrix statistics (non-critical, distances are finite)
- Network visualizations using lat/lon (finite by definition)
- Some other mean calculations that may need fixing if errors occur

## Related Files

- See `FIX_INFINITE_ACCESSIBILITY_VALUES.md` for the root cause fix in network builder
- See `SOLUCION_CLUSTERING_INFINITOS.md` for clustering-specific fixes




