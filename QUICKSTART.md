# 🚀 Quick Start: SOTA Enhancement Integration

## ⚡ 30-Minute Integration Test

Follow these steps to verify the new modules work with your analysis.

---

## Step 1: Test Imports (2 minutes)

Open your main notebook and add a new cell:

```python
# Test SOTA module imports
import sys
sys.path.append('src')

from validation.claims_verification import PaperClaimsVerifier
from validation.sensitivity_analysis import SensitivityAnalyzer
from metrics.accessibility_index import AccessibilityIndexCalculator

print("✓ All SOTA modules loaded successfully!")
```

**Expected**: No errors, success message printed

**If errors**: Check that `src/` directory exists with all files

---

## Step 2: Test Claims Verification (5 minutes)

Add another cell:

```python
# Test claims verifier with mock data
verifier = PaperClaimsVerifier(tolerance_pct=5.0)

# Mock results (replace with your actual results later)
mock_results = {
    'metrics_comparison': {
        'gini_1990': 0.412,
        'gini_2017': 0.673,
    }
}

print("Running verification test...")
verification_df = verifier.verify_all_claims(mock_results)
print("\nVerification test complete!")
print(f"Total claims: {len(verification_df)}")
print(f"Passed: {(verification_df['Status'] == 'PASS').sum()}")
```

**Expected**: Verification runs, shows summary statistics

**Note**: Most claims will fail with mock data - that's OK! You'll customize this later.

---

## Step 3: Test Accessibility Index Calculator (5 minutes)

```python
# Test index calculator with mock data
import numpy as np
import pandas as pd

# Create mock station data
n_stations = 20
mock_stations = pd.DataFrame({
    'Estacion': [f'Station_{i}' for i in range(n_stations)],
    'Leo': [f'LEO{i}' for i in range(n_stations)],
    'Population': np.random.randint(50000, 1000000, n_stations)
})

# Mock accessibility matrices
acc_1990 = np.random.uniform(60, 300, (n_stations, n_stations))
acc_2017 = acc_1990 * np.random.uniform(0.7, 1.2, (n_stations, n_stations))
np.fill_diagonal(acc_1990, 0)
np.fill_diagonal(acc_2017, 0)

# Test calculator
calculator = AccessibilityIndexCalculator(
    stations=mock_stations,
    normalization_method='inverse_time'
)

comparison = calculator.compare_years(acc_1990, acc_2017)
print("\n✓ Accessibility index calculation successful!")
print(f"Computed indices for {len(comparison)} stations")
print("\nSample results:")
print(comparison[['Station', 'Accessibility_Index_1990', 'Accessibility_Index_2017']].head())
```

**Expected**: Index comparison table displayed

---

## Step 4: Test Sensitivity Analyzer (10 minutes)

```python
# Test sensitivity analyzer with mock analysis function
from dataclasses import dataclass

@dataclass
class MockConfig:
    distance_decay_beta: float = 1.5
    latency_weight_alpha: float = 0.4
    road_speed_kmh: float = 40.0
    road_threshold_km: float = 50.0
    slot_duration_minutes: int = 5
    slots_per_day: int = 288

def mock_analysis_function(config):
    """Mock analysis that returns fake metrics dependent on parameters"""
    return {
        'aggregate_accessibility': 100 * config.distance_decay_beta,
        'gini_coefficient': 0.5 + 0.1 * config.latency_weight_alpha,
        'mean_latency': 0.3 * config.latency_weight_alpha,
    }

# Test analyzer
baseline_config = MockConfig()
analyzer = SensitivityAnalyzer(
    baseline_config=baseline_config,
    analysis_function=mock_analysis_function,
    n_jobs=1  # Sequential for testing
)

print("Running sensitivity test (this will take a minute)...")
results = analyzer.run_full_sensitivity_analysis(
    parameters=['beta', 'alpha']  # Just test two parameters
)

print("\n✓ Sensitivity analysis successful!")
print(f"Tested {len(results)} parameters")
for param_key, df in results.items():
    print(f"  - {param_key}: {len(df)} configurations tested")
```

**Expected**: Sensitivity analysis completes, shows parameter test counts

---

## Step 5: Generate Test Outputs (5 minutes)

```python
# Create output directory
from pathlib import Path
output_dir = Path('output/sota_test')
output_dir.mkdir(parents=True, exist_ok=True)

# Save verification report
verifier.save_report(str(output_dir / 'verification_test.csv'))
print(f"✓ Saved: {output_dir / 'verification_test.csv'}")

# Save accessibility comparison
comparison.to_csv(output_dir / 'accessibility_test.csv', index=False)
print(f"✓ Saved: {output_dir / 'accessibility_test.csv'}")

# Generate and save tornado plot
import matplotlib.pyplot as plt
fig = analyzer.generate_tornado_plot('aggregate_accessibility')
fig.savefig(output_dir / 'tornado_test.png', dpi=150, bbox_inches='tight')
print(f"✓ Saved: {output_dir / 'tornado_test.png'}")
plt.close()

# Save sensitivity summary
summary = analyzer.generate_summary_table(
    output_path=str(output_dir / 'sensitivity_test.csv')
)
print(f"✓ Saved: {output_dir / 'sensitivity_test.csv'}")

print("\n" + "="*60)
print("✅ ALL TESTS PASSED!")
print("="*60)
print(f"\nTest outputs saved to: {output_dir}/")
print("\nNext steps:")
print("1. Review test outputs to familiarize yourself with formats")
print("2. Read SOTA_Integration_Guide.md for detailed integration instructions")
print("3. Customize modules for your specific analysis")
```

**Expected**: All files saved successfully, success message displayed

---

## ✅ Success Checklist

After running all cells, you should have:

- [ ] All imports work without errors
- [ ] Verification test runs and shows summary
- [ ] Accessibility index calculator produces comparison table
- [ ] Sensitivity analysis completes (may take 1-2 minutes)
- [ ] Output directory created with 5 files:
  - `verification_test.csv`
  - `accessibility_test.csv`
  - `tornado_test.png`
  - `sensitivity_test.csv`
  - (possibly) `sensitivity_beta.csv`, `sensitivity_alpha.csv`

---

## 🎯 Next Actions

### If All Tests Pass ✅

**You're ready for full integration!**

1. Read `SOTA_Integration_Guide.md` completely
2. Customize `PaperClaimsVerifier.CLAIMS` with your paper values
3. Implement real `analysis_function_for_sensitivity()`
4. Run with your actual analysis results
5. Follow the Week 1-2 integration roadmap

### If Tests Fail ❌

**Troubleshooting**:

**Import errors**:
- Verify `src/` directory exists
- Check all `__init__.py` files are present
- Try absolute path: `sys.path.append(str(Path.cwd() / 'src'))`

**Memory errors**:
- Reduce n_stations in mock data
- Use n_jobs=1 for sequential execution
- Close other applications

**Other errors**:
- Check Python version (requires 3.7+)
- Verify numpy, pandas, matplotlib installed
- See `requirements_sota.txt` for dependencies

---

## 📚 What To Read Next

**Priority 1 (Must Read)**:
- `SOTA_Integration_Guide.md` - Complete integration instructions

**Priority 2 (Important)**:
- `IMPLEMENTATION_SUMMARY.md` - What was built and why
- `src/README.md` - Module documentation

**Priority 3 (Reference)**:
- Module docstrings - Detailed API documentation
- `__main__` sections in each module - More examples

---

## 💡 Pro Tips

1. **Start Small**: Test with mock data first, then integrate gradually
2. **Save Often**: Save notebook after each successful integration step
3. **Version Control**: Commit working states to git
4. **Parallel Development**: Keep original notebook, create integration copy
5. **Documentation**: Take notes on customization decisions

---

## ⏱️ Time Estimates

- **This quick start**: 30 minutes
- **Full integration**: 1-2 weeks
- **Complete SOTA enhancement**: 3-4 weeks
- **Paper updates**: 2-3 weeks
- **Total to submission**: 8-12 weeks

---

## 🆘 Need Help?

**Check These Resources**:
1. Module docstrings (most detailed)
2. Example code in `__main__` sections
3. Integration guide troubleshooting section
4. Implementation summary common issues

**Remember**: The modules are designed to be customized. Don't worry if examples need adjustment for your specific case!

---

## 🎉 Ready to Go!

Once all tests pass, you have everything needed for SOTA enhancement!

The hard work (implementation) is done. Now it's just integration and customization.

**Good luck! 🚀**

---

*Quick Start Guide v1.0*
*Estimated completion time: 30 minutes*

