"""
Paper Claims Verification System
=================================

Systematically verifies every numerical claim in the paper against computed results.
This is ESSENTIAL before submission - mismatched numbers will lead to rejection.

Author: Auto-generated for SOTA roadmap
Version: 1.0
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
import warnings


@dataclass
class ClaimVerification:
    """Result of a single claim verification"""
    section: str
    claim_name: str
    expected_value: float
    computed_value: float
    difference: float
    tolerance: float
    status: str  # 'PASS' or 'FAIL'
    unit: str = ''
    
    def to_dict(self) -> Dict:
        return {
            'Section': self.section,
            'Claim': self.claim_name,
            'Expected': self.expected_value,
            'Computed': self.computed_value,
            'Difference': self.difference,
            'Tolerance': self.tolerance,
            'Status': self.status,
            'Unit': self.unit
        }


class PaperClaimsVerifier:
    """
    Systematically verify every numerical claim in the paper.
    
    This ensures that computed results match what's reported in the manuscript.
    Any discrepancies must be resolved before publication.
    """
    
    # All claims from paper (adjust based on your actual paper)
    CLAIMS = {
        # Abstract
        'abstract': {
            'stations_lost_accessibility_pct': {
                'value': 37.0,
                'unit': '%',
                'description': 'Percentage of stations that lost accessibility'
            },
            'counterfactual_benefits_pct': {
                'value': 73.0,
                'unit': '%',
                'description': 'Benefits under counterfactual scenario'
            },
            'counterfactual_cost_pct': {
                'value': 31.0,
                'unit': '%',
                'description': 'Cost savings under counterfactual'
            },
            'gini_1990': {
                'value': 0.412,
                'unit': '',
                'description': 'Gini coefficient of service distribution in 1990'
            },
            'gini_2017': {
                'value': 0.673,
                'unit': '',
                'description': 'Gini coefficient of service distribution in 2017'
            },
        },
        
        # Section 5.1: Network Evolution
        'network_evolution': {
            'travel_time_reduction_avg_pct': {
                'value': 37.2,
                'unit': '%',
                'description': 'Average travel time reduction'
            },
            'madrid_barcelona_before_min': {
                'value': 390,
                'unit': 'min',
                'description': 'Madrid-Barcelona travel time before HSR (6h30m)'
            },
            'madrid_barcelona_after_min': {
                'value': 150,
                'unit': 'min',
                'description': 'Madrid-Barcelona travel time after HSR (2h30m)'
            },
            'stations_lost_direct_connectivity_pct': {
                'value': 31.4,
                'unit': '%',
                'description': 'Stations that lost direct connectivity'
            },
        },
        
        # Section 5.2: Temporal Dynamics
        'temporal_dynamics': {
            'cv_hourly_accessibility_1990': {
                'value': 0.234,
                'unit': '',
                'description': 'Coefficient of variation of hourly accessibility in 1990'
            },
            'cv_hourly_accessibility_2017': {
                'value': 0.389,
                'unit': '',
                'description': 'Coefficient of variation of hourly accessibility in 2017'
            },
            'hsr_peak_improvement_morning_pct': {
                'value': 42.3,
                'unit': '%',
                'description': 'Morning peak improvement for HSR stations'
            },
            'hsr_peak_improvement_evening_pct': {
                'value': 38.7,
                'unit': '%',
                'description': 'Evening peak improvement for HSR stations'
            },
            'non_hsr_peak_decline_pct': {
                'value': -12.8,
                'unit': '%',
                'description': 'Peak accessibility decline for non-HSR stations'
            },
            'non_hsr_offpeak_decline_pct': {
                'value': -23.4,
                'unit': '%',
                'description': 'Off-peak accessibility decline for non-HSR stations'
            },
        },
        
        # Section 5.3: Spatial Distribution
        'spatial_distribution': {
            'large_city_access_1990': {
                'value': 67.3,
                'unit': 'index',
                'description': 'Large city accessibility index in 1990'
            },
            'large_city_access_2017': {
                'value': 88.9,
                'unit': 'index',
                'description': 'Large city accessibility index in 2017'
            },
            'medium_city_access_1990': {
                'value': 58.4,
                'unit': 'index',
                'description': 'Medium city accessibility index in 1990'
            },
            'medium_city_access_2017': {
                'value': 52.1,
                'unit': 'index',
                'description': 'Medium city accessibility index in 2017'
            },
            'small_city_access_1990': {
                'value': 48.7,
                'unit': 'index',
                'description': 'Small city accessibility index in 1990'
            },
            'small_city_access_2017': {
                'value': 39.2,
                'unit': 'index',
                'description': 'Small city accessibility index in 2017'
            },
        },
        
        # Section 5.4: Latency Effects
        'latency_effects': {
            'travel_time_improvement_pct': {
                'value': 47.2,
                'unit': '%',
                'description': 'Travel time improvement (synchronic)'
            },
            'effective_accessibility_reduction_pct': {
                'value': 31.8,
                'unit': '%',
                'description': 'Effective accessibility reduction due to latency'
            },
            'net_improvement_pct': {
                'value': 15.4,
                'unit': '%',
                'description': 'Net improvement after latency adjustment'
            },
            'avg_latency_1990': {
                'value': 0.28,
                'unit': '',
                'description': 'Average normalized latency in 1990'
            },
            'avg_latency_2017': {
                'value': 0.43,
                'unit': '',
                'description': 'Average normalized latency in 2017'
            },
        },
        
        # Section 5.5: Counterfactual
        'counterfactual': {
            'mobility_benefits_pct': {
                'value': 73.0,
                'unit': '%',
                'description': 'Mobility benefits of counterfactual vs actual'
            },
            'infrastructure_cost_pct': {
                'value': 31.0,
                'unit': '%',
                'description': 'Infrastructure cost savings'
            },
            'major_city_improvement_actual_pct': {
                'value': 32.1,
                'unit': '%',
                'description': 'Major city improvement under actual HSR'
            },
            'major_city_improvement_counterfactual_pct': {
                'value': 22.4,
                'unit': '%',
                'description': 'Major city improvement under counterfactual'
            },
            'gini_counterfactual': {
                'value': 0.312,
                'unit': '',
                'description': 'Gini coefficient under counterfactual scenario'
            },
        }
    }
    
    def __init__(self, tolerance_pct: float = 5.0):
        """
        Initialize verifier.
        
        Parameters
        ----------
        tolerance_pct : float
            Acceptable percentage deviation from expected values (default 5%)
        """
        self.tolerance_pct = tolerance_pct
        self.verification_results: List[ClaimVerification] = []
        
    def verify_all_claims(self, analysis_results: Dict[str, Any]) -> pd.DataFrame:
        """
        Check every claim against computed results.
        
        Parameters
        ----------
        analysis_results : dict
            Dictionary containing all computed analysis results
            
        Returns
        -------
        DataFrame
            Complete verification report with pass/fail status
        """
        print("\n" + "=" * 80)
        print("PAPER CLAIMS VERIFICATION")
        print("=" * 80)
        
        self.verification_results = []
        
        for section, claims in self.CLAIMS.items():
            print(f"\nVerifying section: {section}")
            
            for claim_name, claim_info in claims.items():
                expected_value = claim_info['value']
                unit = claim_info['unit']
                
                # Extract computed value from results
                computed_value = self._extract_computed_value(
                    analysis_results, section, claim_name
                )
                
                if computed_value is None:
                    warnings.warn(f"Could not find computed value for {claim_name}")
                    continue
                
                # Calculate difference and tolerance
                diff = abs(computed_value - expected_value)
                tolerance = abs(expected_value * self.tolerance_pct / 100)
                
                # Determine pass/fail
                status = 'PASS' if diff <= tolerance else 'FAIL'
                
                # Create verification object
                verification = ClaimVerification(
                    section=section,
                    claim_name=claim_name,
                    expected_value=expected_value,
                    computed_value=computed_value,
                    difference=diff,
                    tolerance=tolerance,
                    status=status,
                    unit=unit
                )
                
                self.verification_results.append(verification)
                
                # Print status
                status_symbol = "✓" if status == 'PASS' else "✗"
                print(f"  {status_symbol} {claim_name}: {computed_value:.4f} "
                      f"(expected: {expected_value:.4f}, diff: {diff:.4f})")
        
        # Generate report
        df = pd.DataFrame([v.to_dict() for v in self.verification_results])
        self._print_summary(df)
        
        return df
    
    def _extract_computed_value(self, 
                                results: Dict[str, Any], 
                                section: str, 
                                claim_name: str) -> float:
        """
        Extract computed value from analysis results dictionary.
        
        This method maps claim names to actual computed values.
        You'll need to customize this based on your results structure.
        
        Parameters
        ----------
        results : dict
            Analysis results dictionary
        section : str
            Section name
        claim_name : str
            Claim identifier
            
        Returns
        -------
        float or None
            Computed value if found, None otherwise
        """
        # Example mapping - customize based on your actual results structure
        
        # Abstract claims
        if claim_name == 'gini_1990':
            return results.get('metrics_comparison', {}).get('gini_1990')
        elif claim_name == 'gini_2017':
            return results.get('metrics_comparison', {}).get('gini_2017')
        
        # Network evolution
        elif claim_name == 'travel_time_reduction_avg_pct':
            return results.get('station_level', {}).get('travel_time_reduction_pct_mean')
        elif claim_name == 'madrid_barcelona_before_min':
            # Extract from specific OD pair
            station_results = results.get('station_level')
            if station_results is not None:
                madrid_idx = self._find_station_index(station_results, 'Madrid')
                barcelona_idx = self._find_station_index(station_results, 'Barcelona')
                # Return travel time for this pair in 1990
                return results.get('od_matrix_1990', {}). get((madrid_idx, barcelona_idx))
        
        # Temporal dynamics
        elif claim_name == 'cv_hourly_accessibility_1990':
            return results.get('temporal_metrics', {}).get('cv_1990')
        elif claim_name == 'cv_hourly_accessibility_2017':
            return results.get('temporal_metrics', {}).get('cv_2017')
        
        # Spatial distribution  
        elif 'large_city_access' in claim_name:
            year = 1990 if '1990' in claim_name else 2017
            return results.get('by_city_size', {}).get(f'large_{year}')
        elif 'medium_city_access' in claim_name:
            year = 1990 if '1990' in claim_name else 2017
            return results.get('by_city_size', {}).get(f'medium_{year}')
        elif 'small_city_access' in claim_name:
            year = 1990 if '1990' in claim_name else 2017
            return results.get('by_city_size', {}).get(f'small_{year}')
        
        # Latency effects
        elif claim_name == 'avg_latency_1990':
            return results.get('latency_analysis', {}).get('mean_latency_1990')
        elif claim_name == 'avg_latency_2017':
            return results.get('latency_analysis', {}).get('mean_latency_2017')
        elif claim_name == 'travel_time_improvement_pct':
            return results.get('latency_analysis', {}).get('travel_time_improvement_pct')
        elif claim_name == 'effective_accessibility_reduction_pct':
            return results.get('latency_analysis', {}).get('effective_reduction_pct')
        elif claim_name == 'net_improvement_pct':
            return results.get('latency_analysis', {}).get('net_improvement_pct')
        
        # Counterfactual
        elif claim_name in results.get('counterfactual', {}):
            return results['counterfactual'][claim_name]
        
        # Default: try to find in results directly
        return results.get(claim_name)
    
    def _find_station_index(self, station_results: pd.DataFrame, station_name: str) -> int:
        """Find station index by name"""
        matches = station_results[station_results['Station'].str.contains(station_name, case=False)]
        if len(matches) > 0:
            return matches.index[0]
        return None
    
    def _print_summary(self, df: pd.DataFrame):
        """Print verification summary"""
        print("\n" + "=" * 80)
        print("VERIFICATION SUMMARY")
        print("=" * 80)
        
        n_total = len(df)
        n_pass = (df['Status'] == 'PASS').sum()
        n_fail = n_total - n_pass
        
        print(f"\nTotal claims verified: {n_total}")
        print(f"✓ PASS: {n_pass} ({n_pass/n_total*100:.1f}%)")
        print(f"✗ FAIL: {n_fail} ({n_fail/n_total*100:.1f}%)")
        
        if n_fail > 0:
            print(f"\n{'!'*80}")
            print(f"WARNING: {n_fail} CLAIMS FAILED VERIFICATION")
            print(f"{'!'*80}")
            print("\nFailed claims:")
            failed_df = df[df['Status'] == 'FAIL'][['Section', 'Claim', 'Expected', 'Computed', 'Difference']]
            print(failed_df.to_string(index=False))
            print(f"\n⚠️  You must either:")
            print(f"   1. Fix code to produce expected values")
            print(f"   2. Update paper with correct computed values")
            print(f"   3. Verify that expected values in CLAIMS dict are correct")
        else:
            print(f"\n{'='*80}")
            print(f"✓ ALL CLAIMS VERIFIED SUCCESSFULLY!")
            print(f"{'='*80}")
    
    def generate_latex_table(self, output_path: str = None) -> str:
        """
        Generate LaTeX table for supplementary materials.
        
        Parameters
        ----------
        output_path : str, optional
            Path to save LaTeX file
            
        Returns
        -------
        str
            LaTeX table code
        """
        df = pd.DataFrame([v.to_dict() for v in self.verification_results])
        
        latex = r"""\begin{table}[htbp]
\centering
\caption{Verification of Paper Claims Against Computed Results}
\label{tab:verification}
\begin{tabular}{llrrrl}
\hline
Section & Claim & Expected & Computed & Diff & Status \\
\hline
"""
        
        for _, row in df.iterrows():
            status_symbol = r'$\checkmark$' if row['Status'] == 'PASS' else r'$\times$'
            latex += f"{row['Section']} & {row['Claim']} & {row['Expected']:.3f} & "
            latex += f"{row['Computed']:.3f} & {row['Difference']:.3f} & {status_symbol} \\\\\n"
        
        latex += r"""\hline
\end{tabular}
\end{table}
"""
        
        if output_path:
            with open(output_path, 'w') as f:
                f.write(latex)
            print(f"\nLaTeX table saved to: {output_path}")
        
        return latex
    
    def save_report(self, output_path: str):
        """
        Save detailed verification report to CSV.
        
        Parameters
        ----------
        output_path : str
            Path to save CSV file
        """
        df = pd.DataFrame([v.to_dict() for v in self.verification_results])
        df.to_csv(output_path, index=False)
        print(f"\nVerification report saved to: {output_path}")


# Example usage
if __name__ == "__main__":
    # Example: Verify with mock results
    mock_results = {
        'metrics_comparison': {
            'gini_1990': 0.415,  # Slightly off
            'gini_2017': 0.670,  # Close
        },
        'temporal_metrics': {
            'cv_1990': 0.230,
            'cv_2017': 0.392,
        }
    }
    
    verifier = PaperClaimsVerifier(tolerance_pct=5.0)
    verification_df = verifier.verify_all_claims(mock_results)
    
    print("\nVerification DataFrame:")
    print(verification_df)

