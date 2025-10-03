"""
Accessibility Index Calculator
===============================

Defines the "normalized accessibility index" with explicit formulas.
This addresses the critical gap where the paper mentions accessibility index values
but doesn't define the normalization method.

Author: Auto-generated for SOTA roadmap
Version: 1.0
"""

import numpy as np
import pandas as pd
from typing import Optional, Dict, Tuple
from dataclasses import dataclass


@dataclass
class IndexBaseline:
    """Reference baseline for index normalization"""
    reference_year: int
    mean_accessibility: float
    std_accessibility: float
    min_accessibility: float
    max_accessibility: float
    normalization_method: str


class AccessibilityIndexCalculator:
    """
    Calculates normalized accessibility indices with explicit formulas.
    
    The paper reports accessibility index values (e.g., "67.3 to 88.9") but
    doesn't define how they're calculated. This class provides three standard
    normalization methods and documents the choice.
    """
    
    NORMALIZATION_METHODS = {
        'inverse_time': {
            'name': 'Inverse Time Normalization',
            'formula': 'Index = (A_ref / A_current) × 100',
            'interpretation': 'Higher index = better accessibility (less travel time)',
            'properties': 'Reference year = 100. Ratio scale.'
        },
        'min_max': {
            'name': 'Min-Max Normalization',
            'formula': 'Index = (A_max - A_current) / (A_max - A_min) × 100',
            'interpretation': 'Scale from 0 (worst) to 100 (best)',
            'properties': 'Bounded [0,100]. Sensitive to outliers.'
        },
        'z_score': {
            'name': 'Z-Score Standardization',
            'formula': 'Index = [(A_current - μ) / σ] × (-10) + 50',
            'interpretation': 'Mean = 50, SD = 10. Lower accessibility = higher index',
            'properties': 'Unbounded. Preserves distribution shape.'
        }
    }
    
    def __init__(self, 
                 stations: pd.DataFrame,
                 normalization_method: str = 'inverse_time',
                 reference_baseline: Optional[IndexBaseline] = None):
        """
        Initialize calculator.
        
        Parameters
        ----------
        stations : DataFrame
            Station data with population and coordinates
        normalization_method : str
            Normalization method: 'inverse_time', 'min_max', or 'z_score'
            Default: 'inverse_time' (recommended for interpretability)
        reference_baseline : IndexBaseline, optional
            Pre-computed baseline. If None, will be computed from 1990 data.
        """
        self.stations = stations
        self.normalization_method = normalization_method
        self.baseline = reference_baseline
        
        if normalization_method not in self.NORMALIZATION_METHODS:
            raise ValueError(f"Unknown normalization method: {normalization_method}")
        
        print(f"\nAccessibility Index Calculator initialized")
        print(f"  Normalization method: {self.NORMALIZATION_METHODS[normalization_method]['name']}")
        print(f"  Formula: {self.NORMALIZATION_METHODS[normalization_method]['formula']}")
        print(f"  Interpretation: {self.NORMALIZATION_METHODS[normalization_method]['interpretation']}")
    
    def establish_baseline(self, 
                          accessibility_matrix_1990: np.ndarray,
                          reference_year: int = 1990) -> IndexBaseline:
        """
        Establish normalization baseline using reference year network.
        
        Parameters
        ----------
        accessibility_matrix_1990 : array, shape (n_stations, n_stations)
            Accessibility matrix for reference year (typically 1990)
        reference_year : int
            Reference year (default: 1990)
            
        Returns
        -------
        IndexBaseline
            Computed baseline statistics
        """
        print(f"\nEstablishing baseline from {reference_year} data...")
        
        # Aggregate by station (population-weighted mean)
        station_accessibility = self._aggregate_by_station(accessibility_matrix_1990)
        
        # Compute statistics
        baseline = IndexBaseline(
            reference_year=reference_year,
            mean_accessibility=np.mean(station_accessibility),
            std_accessibility=np.std(station_accessibility),
            min_accessibility=np.min(station_accessibility),
            max_accessibility=np.max(station_accessibility),
            normalization_method=self.normalization_method
        )
        
        self.baseline = baseline
        
        print(f"  Mean accessibility: {baseline.mean_accessibility:.1f} minutes")
        print(f"  Std accessibility: {baseline.std_accessibility:.1f} minutes")
        print(f"  Range: [{baseline.min_accessibility:.1f}, {baseline.max_accessibility:.1f}] minutes")
        
        return baseline
    
    def _aggregate_by_station(self, accessibility_matrix: np.ndarray) -> np.ndarray:
        """
        Compute population-weighted mean accessibility for each station.
        
        Formula:
        A_i = Σ_j [p(j) × A(i,j)] / Σ_j p(j)
        
        Where:
        - A(i,j) is accessibility from station i to station j
        - p(j) is population at destination j
        
        Parameters
        ----------
        accessibility_matrix : array, shape (n_stations, n_stations)
            Accessibility matrix (in minutes)
            
        Returns
        -------
        array, shape (n_stations,)
            Population-weighted accessibility for each station
        """
        n_stations = len(self.stations)
        population = self.stations['Population'].values
        total_pop = population.sum()
        
        station_accessibility = np.zeros(n_stations)
        
        for i in range(n_stations):
            # Get accessibility to all destinations
            access_i = accessibility_matrix[i, :]
            
            # Weight by destination population
            # Exclude self-trips and infinite values
            mask = (np.arange(n_stations) != i) & np.isfinite(access_i)
            
            if mask.sum() > 0:
                weighted_sum = np.sum(population[mask] * access_i[mask])
                weight_sum = population[mask].sum()
                station_accessibility[i] = weighted_sum / weight_sum if weight_sum > 0 else np.inf
            else:
                station_accessibility[i] = np.inf
        
        return station_accessibility
    
    def calculate_index(self, 
                       accessibility_matrix: np.ndarray,
                       year: int) -> pd.DataFrame:
        """
        Convert raw accessibility to normalized index.
        
        Parameters
        ----------
        accessibility_matrix : array, shape (n_stations, n_stations)
            Accessibility matrix for target year
        year : int
            Year for this accessibility data
            
        Returns
        -------
        DataFrame
            Index values for each station with columns:
            - Station: station name
            - Year: year
            - Accessibility_Minutes: raw accessibility (minutes)
            - Accessibility_Index: normalized index
            - City_Size: city size category
        """
        if self.baseline is None:
            raise ValueError("Baseline not established. Call establish_baseline() first.")
        
        # Aggregate by station
        station_accessibility = self._aggregate_by_station(accessibility_matrix)
        
        # Calculate index based on method
        if self.normalization_method == 'inverse_time':
            index = self._inverse_time_normalization(station_accessibility)
        elif self.normalization_method == 'min_max':
            index = self._min_max_normalization(station_accessibility)
        elif self.normalization_method == 'z_score':
            index = self._z_score_normalization(station_accessibility)
        else:
            raise ValueError(f"Unknown normalization method: {self.normalization_method}")
        
        # Create result DataFrame
        result_df = pd.DataFrame({
            'Station': self.stations['Estacion'].values if 'Estacion' in self.stations.columns else self.stations.index,
            'Year': year,
            'Accessibility_Minutes': station_accessibility,
            'Accessibility_Index': index,
        })
        
        # Add city size if available
        if 'CitySize' in self.stations.columns:
            result_df['City_Size'] = self.stations['CitySize'].values
        elif 'Population' in self.stations.columns:
            # Infer city size from population
            pop = self.stations['Population'].values
            result_df['City_Size'] = pd.cut(
                pop,
                bins=[0, 100000, 500000, np.inf],
                labels=['Small', 'Medium', 'Large']
            )
        
        return result_df
    
    def _inverse_time_normalization(self, accessibility: np.ndarray) -> np.ndarray:
        """
        Inverse time normalization (RECOMMENDED).
        
        Formula: Index = (A_ref / A_current) × 100
        
        Properties:
        - Reference year = 100
        - Higher index = better accessibility (lower travel time)
        - Ratio scale: 150 is 50% better than 100
        - Intuitive interpretation
        
        Parameters
        ----------
        accessibility : array
            Raw accessibility values (minutes)
            
        Returns
        -------
        array
            Normalized index values
        """
        # Avoid division by zero or inf
        index = np.zeros_like(accessibility)
        mask = np.isfinite(accessibility) & (accessibility > 0)
        
        index[mask] = (self.baseline.mean_accessibility / accessibility[mask]) * 100
        index[~mask] = 0  # No accessibility
        
        return index
    
    def _min_max_normalization(self, accessibility: np.ndarray) -> np.ndarray:
        """
        Min-max normalization to [0, 100] scale.
        
        Formula: Index = (A_max - A_current) / (A_max - A_min) × 100
        
        Properties:
        - Bounded [0, 100]
        - 0 = worst accessibility in dataset
        - 100 = best accessibility in dataset
        - Sensitive to outliers
        
        Parameters
        ----------
        accessibility : array
            Raw accessibility values (minutes)
            
        Returns
        -------
        array
            Normalized index values [0, 100]
        """
        # Use baseline min/max for consistent scale across years
        a_min = self.baseline.min_accessibility
        a_max = self.baseline.max_accessibility
        
        # Inverse: lower accessibility (higher minutes) = lower index
        index = 100 * (a_max - accessibility) / (a_max - a_min)
        
        # Clip to [0, 100]
        index = np.clip(index, 0, 100)
        
        return index
    
    def _z_score_normalization(self, accessibility: np.ndarray) -> np.ndarray:
        """
        Z-score standardization with scaling.
        
        Formula: Index = [(A_current - μ) / σ] × (-10) + 50
        
        Properties:
        - Mean = 50, SD = 10
        - Lower accessibility (more minutes) = higher z-score = lower index
        - Unbounded (can exceed [0, 100])
        - Preserves distribution shape
        
        Parameters
        ----------
        accessibility : array
            Raw accessibility values (minutes)
            
        Returns
        -------
        array
            Normalized index values (approximately 20-80 for ±3σ)
        """
        # Standardize
        z_scores = (accessibility - self.baseline.mean_accessibility) / self.baseline.std_accessibility
        
        # Scale: invert sign (lower time = higher index) and rescale to mean=50, sd=10
        index = -10 * z_scores + 50
        
        return index
    
    def compare_years(self,
                     accessibility_1990: np.ndarray,
                     accessibility_2017: np.ndarray) -> pd.DataFrame:
        """
        Compare accessibility indices between two years.
        
        Parameters
        ----------
        accessibility_1990 : array
            Accessibility matrix for 1990
        accessibility_2017 : array
            Accessibility matrix for 2017
            
        Returns
        -------
        DataFrame
            Comparison table with changes
        """
        # Establish baseline from 1990
        if self.baseline is None:
            self.establish_baseline(accessibility_1990, reference_year=1990)
        
        # Calculate indices for both years
        index_1990 = self.calculate_index(accessibility_1990, year=1990)
        index_2017 = self.calculate_index(accessibility_2017, year=2017)
        
        # Merge and calculate changes
        comparison = index_1990.merge(
            index_2017,
            on='Station',
            suffixes=('_1990', '_2017')
        )
        
        comparison['Index_Change'] = (
            comparison['Accessibility_Index_2017'] - 
            comparison['Accessibility_Index_1990']
        )
        
        comparison['Index_Change_Pct'] = (
            comparison['Index_Change'] / 
            comparison['Accessibility_Index_1990'] * 100
        )
        
        comparison['Time_Change_Minutes'] = (
            comparison['Accessibility_Minutes_2017'] - 
            comparison['Accessibility_Minutes_1990']
        )
        
        comparison['Time_Change_Pct'] = (
            comparison['Time_Change_Minutes'] / 
            comparison['Accessibility_Minutes_1990'] * 100
        )
        
        return comparison
    
    def summarize_by_city_size(self, index_df: pd.DataFrame) -> pd.DataFrame:
        """
        Summarize accessibility indices by city size category.
        
        This produces the statistics commonly reported in papers:
        "Large cities: 67.3 → 88.9"
        
        Parameters
        ----------
        index_df : DataFrame
            Result from compare_years()
            
        Returns
        -------
        DataFrame
            Summary statistics by city size
        """
        if 'City_Size_1990' not in index_df.columns:
            print("Warning: City_Size not available")
            return pd.DataFrame()
        
        summary = index_df.groupby('City_Size_1990').agg({
            'Accessibility_Index_1990': 'mean',
            'Accessibility_Index_2017': 'mean',
            'Index_Change': 'mean',
            'Index_Change_Pct': 'mean',
            'Station': 'count'
        }).round(1)
        
        summary.columns = [
            'Index_1990',
            'Index_2017',
            'Change',
            'Change_Pct',
            'N_Stations'
        ]
        
        return summary
    
    def document_normalization_choice(self) -> str:
        """
        Generate text documenting the normalization choice for paper.
        
        Returns
        -------
        str
            LaTeX or markdown text explaining the method
        """
        method_info = self.NORMALIZATION_METHODS[self.normalization_method]
        
        doc = f"""
## Accessibility Index Normalization

We calculate a normalized accessibility index to facilitate comparison across years 
and city size categories. The index is computed as follows:

**Method**: {method_info['name']}

**Formula**: {method_info['formula']}

**Interpretation**: {method_info['interpretation']}

**Properties**: {method_info['properties']}

**Baseline**: The normalization uses {self.baseline.reference_year} as the reference year, 
with mean accessibility of {self.baseline.mean_accessibility:.1f} minutes.

This normalization method was chosen for its {
    'intuitive interpretation as a ratio scale relative to the baseline year' 
    if self.normalization_method == 'inverse_time'
    else 'bounded scale and ease of comparison'
    if self.normalization_method == 'min_max'
    else 'preservation of distributional properties'
}.
"""
        return doc


# Example usage
if __name__ == "__main__":
    # Mock data
    n_stations = 50
    
    mock_stations = pd.DataFrame({
        'Estacion': [f'Station_{i}' for i in range(n_stations)],
        'Population': np.random.randint(50000, 3000000, n_stations)
    })
    
    # Mock accessibility matrices (travel times in minutes)
    accessibility_1990 = np.random.uniform(60, 300, (n_stations, n_stations))
    accessibility_2017 = accessibility_1990 * np.random.uniform(0.6, 1.1, (n_stations, n_stations))
    np.fill_diagonal(accessibility_1990, 0)
    np.fill_diagonal(accessibility_2017, 0)
    
    # Initialize calculator
    calculator = AccessibilityIndexCalculator(
        stations=mock_stations,
        normalization_method='inverse_time'
    )
    
    # Compare years
    comparison = calculator.compare_years(accessibility_1990, accessibility_2017)
    
    print("\nComparison Results:")
    print(comparison.head())
    
    # Generate documentation
    doc = calculator.document_normalization_choice()
    print(doc)

