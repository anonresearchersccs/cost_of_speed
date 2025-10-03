"""
Sensitivity Analysis Framework
===============================

Tests robustness of findings to parameter variations.
Essential for demonstrating that results are not artifacts of specific parameter choices.

Author: Auto-generated for SOTA roadmap
Version: 1.0
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Callable, Any, Optional
from dataclasses import dataclass
from joblib import Parallel, delayed
import warnings


@dataclass
class ParameterSpec:
    """Specification for a parameter to test"""
    name: str
    baseline_value: float
    test_values: List[float]
    unit: str
    description: str


class SensitivityAnalyzer:
    """
    Test robustness of findings to parameter variations.
    
    Implements one-at-a-time (OAT) sensitivity analysis and
    generates tornado diagrams showing parameter importance.
    """
    
    # Define parameter ranges for testing
    PARAMETER_SPECS = {
        'beta': ParameterSpec(
            name='distance_decay_beta',
            baseline_value=1.5,
            test_values=[1.0, 1.25, 1.5, 1.75, 2.0],
            unit='',
            description='Distance decay exponent'
        ),
        'alpha': ParameterSpec(
            name='latency_weight_alpha',
            baseline_value=0.4,
            test_values=[0.2, 0.3, 0.4, 0.5, 0.6],
            unit='',
            description='Latency weight parameter'
        ),
        'road_speed': ParameterSpec(
            name='road_speed_kmh',
            baseline_value=40.0,
            test_values=[30, 35, 40, 45, 50],
            unit='km/h',
            description='Average road speed for multimodal connections'
        ),
        'road_threshold': ParameterSpec(
            name='road_threshold_km',
            baseline_value=50.0,
            test_values=[30, 40, 50, 60, 70],
            unit='km',
            description='Maximum distance for road connections'
        ),
        'slot_duration': ParameterSpec(
            name='slot_duration_minutes',
            baseline_value=5,
            test_values=[5, 10, 15, 30],
            unit='min',
            description='Temporal discretization resolution'
        ),
    }
    
    def __init__(self, 
                 baseline_config: Any,
                 analysis_function: Callable,
                 n_jobs: int = -1):
        """
        Initialize sensitivity analyzer.
        
        Parameters
        ----------
        baseline_config : AnalysisConfig
            Baseline configuration object
        analysis_function : callable
            Function that runs analysis and returns key metrics
            Signature: analysis_function(config) -> dict of metrics
        n_jobs : int
            Number of parallel jobs (default: -1 = all cores)
        """
        self.baseline_config = baseline_config
        self.analysis_function = analysis_function
        self.n_jobs = n_jobs
        self.results: Dict[str, pd.DataFrame] = {}
        
    def run_full_sensitivity_analysis(self, 
                                      parameters: Optional[List[str]] = None) -> Dict[str, pd.DataFrame]:
        """
        Systematically vary each parameter and measure impact.
        
        Parameters
        ----------
        parameters : list of str, optional
            List of parameter names to test. If None, test all.
            
        Returns
        -------
        dict
            Dictionary mapping parameter names to result DataFrames
        """
        print("\n" + "=" * 80)
        print("SENSITIVITY ANALYSIS")
        print("=" * 80)
        
        if parameters is None:
            parameters = list(self.PARAMETER_SPECS.keys())
        
        self.results = {}
        
        for param_key in parameters:
            if param_key not in self.PARAMETER_SPECS:
                warnings.warn(f"Unknown parameter: {param_key}")
                continue
            
            spec = self.PARAMETER_SPECS[param_key]
            print(f"\nTesting parameter: {spec.description}")
            print(f"  Baseline: {spec.baseline_value} {spec.unit}")
            print(f"  Test values: {spec.test_values}")
            
            # Run sensitivity analysis for this parameter
            param_results = self._test_parameter(spec)
            self.results[param_key] = param_results
            
            # Print summary
            self._print_parameter_summary(param_key, param_results)
        
        print("\n" + "=" * 80)
        print("SENSITIVITY ANALYSIS COMPLETE")
        print("=" * 80)
        
        return self.results
    
    def _test_parameter(self, spec: ParameterSpec) -> pd.DataFrame:
        """
        Vary one parameter while holding others constant.
        
        Parameters
        ----------
        spec : ParameterSpec
            Parameter specification
            
        Returns
        -------
        DataFrame
            Results for each parameter value
        """
        results = []
        
        # Create configs with different parameter values
        configs = []
        for value in spec.test_values:
            config = self._create_modified_config(spec.name, value)
            configs.append((value, config))
        
        # Run analysis for each configuration
        # Parallel execution for efficiency
        def compute_metrics(value_config_tuple):
            value, config = value_config_tuple
            try:
                metrics = self.analysis_function(config)
                metrics['parameter_value'] = value
                return metrics
            except Exception as e:
                warnings.warn(f"Error with {spec.name}={value}: {str(e)}")
                return None
        
        if self.n_jobs == 1:
            # Sequential execution for debugging
            results = [compute_metrics(vc) for vc in configs]
        else:
            # Parallel execution
            results = Parallel(n_jobs=self.n_jobs)(
                delayed(compute_metrics)(vc) for vc in configs
            )
        
        # Filter out failed runs
        results = [r for r in results if r is not None]
        
        if len(results) == 0:
            warnings.warn(f"All runs failed for parameter {spec.name}")
            return pd.DataFrame()
        
        df = pd.DataFrame(results)
        
        # Reorder columns: parameter_value first
        cols = ['parameter_value'] + [c for c in df.columns if c != 'parameter_value']
        df = df[cols]
        
        return df
    
    def _create_modified_config(self, param_name: str, value: float) -> Any:
        """
        Create a copy of baseline config with one parameter modified.
        
        Parameters
        ----------
        param_name : str
            Name of parameter to modify
        value : float
            New value for the parameter
            
        Returns
        -------
        AnalysisConfig
            Modified configuration object
        """
        # Create a copy of baseline config
        import copy
        config = copy.deepcopy(self.baseline_config)
        
        # Set the parameter
        setattr(config, param_name, value)
        
        # Adjust dependent parameters if needed
        if param_name == 'slot_duration_minutes':
            # Recalculate slots_per_day
            config.slots_per_day = (24 * 60) // value
        
        return config
    
    def _print_parameter_summary(self, param_key: str, results: pd.DataFrame):
        """Print summary statistics for a parameter"""
        if results.empty:
            print("  ⚠️  No results available")
            return
        
        spec = self.PARAMETER_SPECS[param_key]
        
        # Identify key outcome columns
        outcome_cols = [c for c in results.columns if c != 'parameter_value']
        
        if len(outcome_cols) == 0:
            print("  ⚠️  No outcome metrics found")
            return
        
        print(f"\n  Range of outcomes:")
        for col in outcome_cols[:5]:  # Show first 5 metrics
            min_val = results[col].min()
            max_val = results[col].max()
            range_pct = (max_val - min_val) / min_val * 100 if min_val != 0 else 0
            print(f"    {col}: [{min_val:.3f}, {max_val:.3f}] (range: {abs(range_pct):.1f}%)")
    
    def compute_all_station_pairs(self, temporal_network):
        """
        Calculate key metrics for sensitivity analysis.
        
        This is the analysis function that gets called for each parameter value.
        
        Parameters
        ----------
        config : AnalysisConfig
            Configuration to use for analysis
            
        Returns
        -------
        dict
            Dictionary of key metrics
        """
        # This should be customized based on your analysis
        # Return key outcomes that you want to track
        
        metrics = {}
        
        # Example metrics (customize based on your needs):
        # 1. Aggregate accessibility
        # 2. Gini coefficient
        # 3. Mean latency effect
        # 4. Percentage of stations improved
        # 5. Network efficiency
        
        return metrics
    
    def generate_tornado_plot(self, 
                              outcome_metric: str,
                              output_path: Optional[str] = None) -> plt.Figure:
        """
        Generate tornado diagram showing parameter importance.
        
        Shows which parameters have the largest impact on a key outcome.
        
        Parameters
        ----------
        outcome_metric : str
            Name of outcome metric to plot (must be in results)
        output_path : str, optional
            Path to save figure
            
        Returns
        -------
        Figure
            Matplotlib figure object
        """
        if not self.results:
            raise ValueError("No results available. Run sensitivity analysis first.")
        
        # Calculate ranges for each parameter
        ranges = []
        param_labels = []
        
        for param_key, param_df in self.results.items():
            if outcome_metric not in param_df.columns:
                warnings.warn(f"Metric '{outcome_metric}' not found in results for {param_key}")
                continue
            
            spec = self.PARAMETER_SPECS[param_key]
            
            # Get baseline value
            baseline_row = param_df[param_df['parameter_value'] == spec.baseline_value]
            if baseline_row.empty:
                # Use median as baseline
                baseline_value = param_df[outcome_metric].median()
            else:
                baseline_value = baseline_row[outcome_metric].values[0]
            
            # Calculate range
            min_val = param_df[outcome_metric].min()
            max_val = param_df[outcome_metric].max()
            
            # Store as percentage deviation from baseline
            lower_dev = (min_val - baseline_value) / baseline_value * 100
            upper_dev = (max_val - baseline_value) / baseline_value * 100
            
            ranges.append((lower_dev, upper_dev))
            param_labels.append(spec.description)
        
        # Sort by total range (magnitude)
        magnitudes = [abs(r[1] - r[0]) for r in ranges]
        sorted_indices = np.argsort(magnitudes)[::-1]  # Descending order
        
        ranges = [ranges[i] for i in sorted_indices]
        param_labels = [param_labels[i] for i in sorted_indices]
        
        # Create tornado plot
        fig, ax = plt.subplots(figsize=(10, 6))
        
        y_pos = np.arange(len(param_labels))
        
        # Plot bars
        for i, (lower, upper) in enumerate(ranges):
            ax.barh(i, upper, left=0, height=0.8, 
                   color='#2E86AB', alpha=0.7, label='High' if i == 0 else '')
            ax.barh(i, abs(lower), left=lower, height=0.8,
                   color='#A23B72', alpha=0.7, label='Low' if i == 0 else '')
        
        # Formatting
        ax.set_yticks(y_pos)
        ax.set_yticklabels(param_labels)
        ax.set_xlabel(f'Change in {outcome_metric} (%)', fontsize=12)
        ax.set_title('Sensitivity Analysis: Parameter Importance\n(Tornado Diagram)', 
                     fontsize=14, fontweight='bold')
        ax.axvline(0, color='black', linewidth=0.8)
        ax.grid(axis='x', alpha=0.3)
        ax.legend(loc='lower right')
        
        plt.tight_layout()
        
        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f"\nTornado plot saved to: {output_path}")
        
        return fig
    
    def generate_parameter_sweep_plots(self, 
                                       output_dir: Optional[str] = None) -> Dict[str, plt.Figure]:
        """
        Generate line plots showing how outcomes vary with each parameter.
        
        Parameters
        ----------
        output_dir : str, optional
            Directory to save figures
            
        Returns
        -------
        dict
            Dictionary mapping parameter names to figure objects
        """
        if not self.results:
            raise ValueError("No results available. Run sensitivity analysis first.")
        
        figures = {}
        
        for param_key, param_df in self.results.items():
            spec = self.PARAMETER_SPECS[param_key]
            
            # Get outcome columns (excluding parameter_value)
            outcome_cols = [c for c in param_df.columns if c != 'parameter_value']
            
            # Create subplot grid
            n_outcomes = len(outcome_cols)
            n_cols = 3
            n_rows = int(np.ceil(n_outcomes / n_cols))
            
            fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 4*n_rows))
            axes = axes.flatten() if n_outcomes > 1 else [axes]
            
            for idx, outcome in enumerate(outcome_cols):
                ax = axes[idx]
                
                # Plot
                ax.plot(param_df['parameter_value'], param_df[outcome], 
                       marker='o', linewidth=2, markersize=8)
                
                # Mark baseline
                baseline_val = spec.baseline_value
                baseline_row = param_df[param_df['parameter_value'] == baseline_val]
                if not baseline_row.empty:
                    ax.axvline(baseline_val, color='red', linestyle='--', 
                              alpha=0.5, label='Baseline')
                    ax.plot(baseline_val, baseline_row[outcome].values[0],
                           'r*', markersize=15, label='Baseline value')
                
                ax.set_xlabel(f'{spec.description} ({spec.unit})', fontsize=10)
                ax.set_ylabel(outcome, fontsize=10)
                ax.set_title(f'{outcome} vs {spec.description}', fontsize=11)
                ax.grid(True, alpha=0.3)
                ax.legend(fontsize=8)
            
            # Hide extra subplots
            for idx in range(n_outcomes, len(axes)):
                axes[idx].set_visible(False)
            
            fig.suptitle(f'Sensitivity to {spec.description}', 
                        fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            figures[param_key] = fig
            
            if output_dir:
                import os
                os.makedirs(output_dir, exist_ok=True)
                filepath = os.path.join(output_dir, f'sensitivity_{param_key}.png')
                fig.savefig(filepath, dpi=300, bbox_inches='tight')
                print(f"Saved: {filepath}")
        
        return figures
    
    def generate_summary_table(self, output_path: Optional[str] = None) -> pd.DataFrame:
        """
        Generate summary table of sensitivity analysis results.
        
        Parameters
        ----------
        output_path : str, optional
            Path to save CSV file
            
        Returns
        -------
        DataFrame
            Summary table
        """
        if not self.results:
            raise ValueError("No results available. Run sensitivity analysis first.")
        
        summary_rows = []
        
        for param_key, param_df in self.results.items():
            spec = self.PARAMETER_SPECS[param_key]
            
            # Get baseline
            baseline_row = param_df[param_df['parameter_value'] == spec.baseline_value]
            
            outcome_cols = [c for c in param_df.columns if c != 'parameter_value']
            
            for outcome in outcome_cols:
                if baseline_row.empty:
                    baseline_value = param_df[outcome].median()
                else:
                    baseline_value = baseline_row[outcome].values[0]
                
                min_val = param_df[outcome].min()
                max_val = param_df[outcome].max()
                
                range_pct = (max_val - min_val) / baseline_value * 100 if baseline_value != 0 else 0
                
                summary_rows.append({
                    'Parameter': spec.description,
                    'Outcome': outcome,
                    'Baseline': baseline_value,
                    'Min': min_val,
                    'Max': max_val,
                    'Range (%)': range_pct,
                    'Unit': spec.unit
                })
        
        summary_df = pd.DataFrame(summary_rows)
        
        if output_path:
            summary_df.to_csv(output_path, index=False)
            print(f"\nSummary table saved to: {output_path}")
        
        return summary_df
    
    def save_all_results(self, output_dir: str):
        """
        Save all sensitivity analysis results to CSV files.
        
        Parameters
        ----------
        output_dir : str
            Directory to save files
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        for param_key, param_df in self.results.items():
            filepath = os.path.join(output_dir, f'sensitivity_{param_key}.csv')
            param_df.to_csv(filepath, index=False)
            print(f"Saved: {filepath}")
        
        # Save summary
        summary_df = self.generate_summary_table()
        summary_path = os.path.join(output_dir, 'sensitivity_summary.csv')
        summary_df.to_csv(summary_path, index=False)
        print(f"Saved: {summary_path}")


# Example usage
if __name__ == "__main__":
    # Mock example
    class MockConfig:
        def __init__(self):
            self.distance_decay_beta = 1.5
            self.latency_weight_alpha = 0.4
            self.road_speed_kmh = 40.0
            self.road_threshold_km = 50.0
            self.slot_duration_minutes = 5
            self.slots_per_day = 288
    
    def mock_analysis_function(config):
        """Mock analysis that returns fake metrics"""
        # Simulate analysis results dependent on parameters
        return {
            'aggregate_accessibility': 100 * config.distance_decay_beta,
            'gini_coefficient': 0.5 + 0.1 * config.latency_weight_alpha,
            'mean_latency': 0.3 * config.latency_weight_alpha,
        }
    
    baseline_config = MockConfig()
    
    analyzer = SensitivityAnalyzer(
        baseline_config=baseline_config,
        analysis_function=mock_analysis_function,
        n_jobs=1
    )
    
    # Run sensitivity analysis
    results = analyzer.run_full_sensitivity_analysis(parameters=['beta', 'alpha'])
    
    # Generate plots
    fig = analyzer.generate_tornado_plot('aggregate_accessibility')
    plt.show()
    
    # Generate summary
    summary = analyzer.generate_summary_table()
    print("\nSummary:")
    print(summary)

