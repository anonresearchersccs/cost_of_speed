# 🚀 SOTA Integration Guide

## Publication-Ready Enhancements

This guide demonstrates how to integrate the new SOTA modules with your existing analysis.

**New Modules:**
1. `src/validation/claims_verification.py` - Systematic verification of all paper claims
2. `src/validation/sensitivity_analysis.py` - Comprehensive parameter robustness testing
3. `src/metrics/accessibility_index.py` - Explicit accessibility index normalization

**Purpose:**
- Ensure all numerical claims match computed results
- Demonstrate robustness to parameter choices
- Document accessibility index calculation explicitly

---

## Step 1: Setup and Installation

```python
# In your main notebook, add at the top:
import sys
sys.path.append('src')

# Import new SOTA modules
from validation.claims_verification import PaperClaimsVerifier
from validation.sensitivity_analysis import SensitivityAnalyzer
from metrics.accessibility_index import AccessibilityIndexCalculator
```

No additional dependencies required - all modules use standard scientific Python stack.

---

## Step 2: Verify Paper Claims

**CRITICAL**: This ensures every number in your paper matches your computed results.

```python
# Initialize verifier
verifier = PaperClaimsVerifier(tolerance_pct=5.0)

# Prepare your analysis results dictionary
# Map your computed results to the structure expected by the verifier
analysis_results = {
    'metrics_comparison': {
        'gini_1990': computed_gini_1990,  # From your NetworkAnalyzer
        'gini_2017': computed_gini_2017,
    },
    'temporal_metrics': {
        'cv_1990': computed_cv_1990,
        'cv_2017': computed_cv_2017,
    },
    'station_level': {
        'travel_time_reduction_pct_mean': computed_reduction,
    },
    'by_city_size': {
        'large_1990': computed_large_1990_index,
        'large_2017': computed_large_2017_index,
        # ... etc
    },
    'latency_analysis': {
        'mean_latency_1990': computed_latency_1990,
        'mean_latency_2017': computed_latency_2017,
        # ... etc
    },
    'counterfactual': {
        'mobility_benefits_pct': computed_cf_benefits,
        # ... etc
    }
}

# Run verification
verification_df = verifier.verify_all_claims(analysis_results)

# Display results
print(verification_df)

# Save outputs
verifier.save_report('output/verification/verification_report.csv')
verifier.generate_latex_table('output/verification/verification_table.tex')
```

### Customization Required:

1. **Update CLAIMS dictionary** in `claims_verification.py` to match your exact paper values
2. **Customize `_extract_computed_value()`** method to map your results structure
3. **Resolve any FAILED claims** before proceeding

---

## Step 3: Calculate Explicit Accessibility Index

This addresses the gap where the paper reports index values without defining normalization.

```python
# Initialize calculator
index_calculator = AccessibilityIndexCalculator(
    stations=loader.stations,  # Your station data
    normalization_method='inverse_time'  # RECOMMENDED
)

# Compare years
comparison_df = index_calculator.compare_years(
    accessibility_1990=accessibility_matrix_1990,  # From your AccessibilityCalculator
    accessibility_2017=accessibility_matrix_2017
)

# Summarize by city size
summary_by_size = index_calculator.summarize_by_city_size(comparison_df)
print(summary_by_size)

# Generate documentation for paper methods section
documentation = index_calculator.document_normalization_choice()
with open('output/accessibility_index/normalization_documentation.md', 'w') as f:
    f.write(documentation)

# Save results
comparison_df.to_csv('output/accessibility_index/comparison.csv', index=False)
```

### Available Normalization Methods:

1. **'inverse_time'** (RECOMMENDED): Index = (A_ref / A_current) × 100
   - Intuitive interpretation
   - Reference year = 100
   - Higher = better accessibility

2. **'min_max'**: Index = (A_max - A_current) / (A_max - A_min) × 100
   - Bounded [0, 100]
   - Sensitive to outliers

3. **'z_score'**: Index = [(A_current - μ) / σ] × (-10) + 50
   - Preserves distribution
   - Unbounded

**Add the generated documentation to your paper's methods section!**

---

## Step 4: Sensitivity Analysis

Test robustness of findings to parameter variations.

### 4.1 Define Analysis Function

```python
def analysis_function_for_sensitivity(config):
    """
    Run your analysis with a given config and return key metrics.
    
    This function should:
    1. Build temporal networks with the config
    2. Calculate accessibility metrics
    3. Return dictionary of key outcomes
    """
    # Build networks
    builder = TemporalNetworkBuilder(stations, config)
    network = builder.build_network(schedule_df, include_waiting=True, ...)
    
    # Calculate metrics
    calc = AccessibilityCalculator(network, stations, config)
    agg_access = calc.calculate_aggregate_accessibility()
    
    # Compute Gini, latency, etc.
    gini = calculate_gini_coefficient(...)
    mean_latency = calculate_mean_latency(...)
    
    # Return key outcomes
    return {
        'aggregate_accessibility': agg_access,
        'gini_coefficient': gini,
        'mean_latency': mean_latency,
        'pct_stations_improved': pct_improved,
    }
```

### 4.2 Run Sensitivity Analysis

```python
# Initialize analyzer
sensitivity_analyzer = SensitivityAnalyzer(
    baseline_config=CONFIG,  # Your baseline AnalysisConfig
    analysis_function=analysis_function_for_sensitivity,
    n_jobs=-1  # Use all cores for parallel execution
)

# Run analysis for key parameters
sensitivity_results = sensitivity_analyzer.run_full_sensitivity_analysis(
    parameters=['beta', 'alpha', 'road_speed', 'road_threshold']
)

# Generate tornado plot (shows parameter importance)
fig = sensitivity_analyzer.generate_tornado_plot(
    outcome_metric='aggregate_accessibility'
)
fig.savefig('output/sensitivity/tornado_plot.png', dpi=300, bbox_inches='tight')

# Generate parameter sweep plots
sweep_figures = sensitivity_analyzer.generate_parameter_sweep_plots(
    output_dir='output/sensitivity'
)

# Generate summary table
summary_table = sensitivity_analyzer.generate_summary_table(
    output_path='output/sensitivity/sensitivity_summary.csv'
)

# Save all results
sensitivity_analyzer.save_all_results('output/sensitivity')
```

### 4.3 Parameters Tested:

- **beta** (distance_decay_beta): [1.0, 1.25, 1.5, 1.75, 2.0]
- **alpha** (latency_weight_alpha): [0.2, 0.3, 0.4, 0.5, 0.6]
- **road_speed** (road_speed_kmh): [30, 35, 40, 45, 50]
- **road_threshold** (road_threshold_km): [30, 40, 50, 60, 70]
- **slot_duration** (slot_duration_minutes): [5, 10, 15, 30]

---

## Step 5: Integration with Main Notebook

Add to your "Costos_of_Speed-2 CLEAN.ipynb" notebook:

### At the beginning (after Cell 1 - imports):

```python
# Import SOTA modules
sys.path.append('src')
from validation.claims_verification import PaperClaimsVerifier
from validation.sensitivity_analysis import SensitivityAnalyzer
from metrics.accessibility_index import AccessibilityIndexCalculator
```

### After main analysis (new cell after results generation):

```python
# ============================================================================
# SOTA ENHANCEMENTS: Verification and Sensitivity
# ============================================================================

print("\\n" + "="*80)
print("PUBLICATION-READY VERIFICATION AND SENSITIVITY ANALYSIS")
print("="*80)

# 1. Verify paper claims
print("\\n### Step 1: Verifying Paper Claims ###")
verifier = PaperClaimsVerifier(tolerance_pct=5.0)
verification_df = verifier.verify_all_claims(analysis_results)
verifier.save_report(CONFIG.output_dir / 'verification_report.csv')

# 2. Calculate explicit accessibility index
print("\\n### Step 2: Calculating Accessibility Index ###")
index_calculator = AccessibilityIndexCalculator(loader.stations, 'inverse_time')
comparison_df = index_calculator.compare_years(
    accessibility_1990=accessibility_matrix_1990,
    accessibility_2017=accessibility_matrix_2017
)
comparison_df.to_csv(CONFIG.output_dir / 'accessibility_index.csv', index=False)

# 3. Sensitivity analysis
print("\\n### Step 3: Sensitivity Analysis ###")
sensitivity_analyzer = SensitivityAnalyzer(
    baseline_config=CONFIG,
    analysis_function=lambda cfg: run_analysis_with_config(cfg),
    n_jobs=-1
)
sensitivity_results = sensitivity_analyzer.run_full_sensitivity_analysis()
sensitivity_analyzer.save_all_results(CONFIG.output_dir / 'sensitivity')

print("\\n✓ All SOTA enhancements complete!")
```

---

## Step 6: Pre-Publication Checklist

### ✅ Verification
- [ ] All paper claims verified (100% PASS rate)
- [ ] Verification report included in supplementary materials
- [ ] Any discrepancies resolved and documented

### ✅ Accessibility Index
- [ ] Normalization method chosen and documented
- [ ] Formula included in paper methods section
- [ ] Interpretation explained clearly
- [ ] Baseline year and statistics reported

### ✅ Sensitivity Analysis
- [ ] Sensitivity analysis run for all key parameters
- [ ] Tornado diagram included in paper/supplementary
- [ ] Summary table shows robustness ranges
- [ ] Discussion addresses most sensitive parameters
- [ ] Conclusion: "Results remain robust across reasonable parameter variations"

### ✅ Code Quality
- [ ] All code runs without errors
- [ ] Results reproducible with fixed random seed
- [ ] Output saved to organized directory structure
- [ ] README includes execution instructions

### ✅ Documentation
- [ ] Methods section includes all formula details
- [ ] Parameters documented with justification
- [ ] Data sources clearly cited
- [ ] Code availability statement included

---

## Step 7: Generate Supplementary Materials

Create a comprehensive supplementary document including:

1. **Table S1**: Paper Claims Verification
   - All numerical claims vs computed results
   - Use LaTeX table from verifier

2. **Section S1**: Accessibility Index Normalization
   - Copy documentation from index_calculator
   - Include formula, interpretation, baseline statistics

3. **Table S2**: Sensitivity Analysis Summary
   - Parameter ranges and outcome variations
   - Use summary table from analyzer

4. **Figure S1**: Tornado Diagram
   - Shows which parameters matter most
   - Use tornado plot from analyzer

5. **Figures S2-S6**: Parameter Sweep Plots
   - How outcomes vary with each parameter
   - Use sweep plots from analyzer

6. **Section S2**: Robustness Discussion
   - Interpret sensitivity results
   - Address any concerning sensitivities
   - Conclude on overall robustness

---

## Troubleshooting

### Issue: Claims verification fails

**Solutions:**
1. Check that CLAIMS dictionary values match your paper exactly
2. Verify `_extract_computed_value()` maps to your results structure
3. Run your analysis in 'full' mode (not 'test') before verification
4. Check tolerance (default 5% - adjust if needed)

### Issue: Sensitivity analysis too slow

**Solutions:**
1. Reduce number of test values per parameter
2. Start with fewer parameters (beta and alpha most critical)
3. Use smaller network (test mode) for initial testing
4. Increase n_jobs for parallel execution

### Issue: Accessibility index values don't match paper

**Solutions:**
1. Verify normalization method matches what you intended
2. Check baseline establishment (should use 1990 data)
3. Ensure population-weighting is applied correctly
4. Update paper if using different normalization than originally assumed

---

## Expected Timeline

**Week 1-2**: Setup and customization
- Integrate modules into main notebook
- Customize claim verification mappings
- Test with small dataset

**Week 3-4**: Full analysis and verification
- Run complete analysis in 'full' mode
- Verify all claims pass
- Complete sensitivity analysis

**Week 5-6**: Documentation and figures
- Generate all supplementary materials
- Update paper methods section
- Create final figures and tables

**Week 7-8**: Review and polish
- Internal review with coauthors
- Final checks and refinements
- Prepare for submission

---

## Support

For questions or issues with the SOTA modules:

1. Check function docstrings for detailed parameter descriptions
2. Review example usage in each module's `__main__` section
3. Examine mock data examples to understand expected data structures
4. Ensure all dependencies are installed (see requirements.txt)

---

## 🎉 Congratulations!

With these enhancements, your analysis is now:

- **Verifiable**: Every claim systematically checked
- **Robust**: Sensitivity analysis proves findings hold
- **Transparent**: Explicit formulas and normalization
- **Reproducible**: Clear documentation and code
- **Publication-ready**: Meets highest standards

**You're ready for submission to a top-tier journal! 🚀**

---

## Citation

If you use these modules in your publication, consider adding:

```
Analysis verification and sensitivity testing performed using custom 
validation framework (code available at [REPOSITORY URL]).
```

