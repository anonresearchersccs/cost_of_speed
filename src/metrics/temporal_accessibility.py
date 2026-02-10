"""
Temporal Accessibility Metrics
================================

This module implements time-dependent accessibility measures with different
temporal aggregation schemes:

1. Uniform temporal weighting (structural measure)
2. Demand-weighted temporal aggregation (behavioral measure)

Author: Federico Pablo-Martí et al.
Date: October 2025
"""

import numpy as np
from typing import Dict, Tuple, Optional, Callable
from dataclasses import dataclass


@dataclass
class TemporalWeights:
    """
    Temporal weighting schemes for accessibility aggregation.
    
    Attributes
    ----------
    name : str
        Name of the weighting scheme
    weights : np.ndarray
        Array of weights for each time slot (must sum to 1)
    description : str
        Description of the weighting rationale
    """
    name: str
    weights: np.ndarray
    description: str
    
    def __post_init__(self):
        """Validate that weights sum to 1."""
        if not np.isclose(self.weights.sum(), 1.0):
            raise ValueError(f"Weights must sum to 1, got {self.weights.sum()}")


def create_uniform_weights(n_slots: int) -> TemporalWeights:
    """
    Create uniform temporal weights (equal probability at all times).
    
    This represents a purely structural measure of network accessibility,
    independent of behavioral assumptions about when people want to travel.
    
    Parameters
    ----------
    n_slots : int
        Number of time slots in the day
        
    Returns
    -------
    TemporalWeights
        Uniform weighting scheme
        
    Example
    -------
    >>> weights = create_uniform_weights(288)  # 5-min slots
    >>> weights.weights[0]  # All equal
    0.003472222...
    """
    weights = np.ones(n_slots) / n_slots
    
    return TemporalWeights(
        name="uniform",
        weights=weights,
        description="Equal probability of travel at any time (structural measure)"
    )


def create_stylized_demand_weights(
    n_slots: int,
    slot_duration_min: int = 5
) -> TemporalWeights:
    """
    Create stylized demand weights based on typical intercity travel patterns.
    
    We assign relative hourly weights reflecting general regularities in 
    intercity travel: business-hour concentration, morning/evening peaks,
    and substantially reduced night demand:

    - Morning peak (07:00-09:00): 7.5% weight per hour
    - Business hours (09:00-18:00): 8% weight per hour
    - Evening peak (18:00-21:00): 5% weight per hour
    - Night/off-peak (21:00-07:00): 2% weight per hour
    
    After normalization: business hours ~59%, morning peak ~12%, 
    evening peak ~12%, night ~16%. This is a stylized profile, 
    not calibrated to specific Spanish hourly demand data.
    
    Parameters
    ----------
    n_slots : int
        Number of time slots in the day
    slot_duration_min : int
        Duration of each slot in minutes (default: 5)
        
    Returns
    -------
    TemporalWeights
        Demand-weighted scheme
        
    Notes
    -----
    This assumes homogeneous demand patterns across all stations, which is
    a simplification. Station-specific patterns would require observed demand data.
    """
    weights = np.zeros(n_slots)
    
    # Calculate slots per hour
    slots_per_hour = 60 // slot_duration_min
    
    # Helper function to set weights for time range (uniform within hour slots)
    def set_time_range_weight(start_hour, end_hour, weight_per_hour):
        start_slot = (start_hour * 60) // slot_duration_min
        end_slot = (end_hour * 60) // slot_duration_min
        n_hours = end_hour - start_hour
        
        # Handle case where start and end are in same slot (low temporal resolution)
        if end_slot <= start_slot:
            # Distribute weight to the slot containing this time range
            if start_slot < n_slots:
                weights[start_slot] += weight_per_hour * n_hours
        else:
            weight_per_slot = (weight_per_hour * n_hours) / (end_slot - start_slot)
            weights[start_slot:end_slot] = weight_per_slot
    
    # Morning peak: 07:00-09:00 (15% total, ~7.5% per hour)
    set_time_range_weight(7, 9, 0.075)

    # Business hours: 09:00-18:00 (8% per hour)
    set_time_range_weight(9, 18, 0.08)

    # Evening peak: 18:00-21:00 (15% total, ~5% per hour)
    set_time_range_weight(18, 21, 0.05)

    # Night/early morning: 21:00-07:00 (2% per hour, totals 20%)
    # 21:00-24:00
    set_time_range_weight(21, 24, 0.02)
    # 00:00-07:00
    set_time_range_weight(0, 7, 0.02)
    
    # Normalize to ensure sum = 1
    weights = weights / weights.sum()
    
    description = (
        "Stylized intercity demand profile: relative weights per hour "
        "(morning 7.5%, business 8%, evening 5%, night 2%) normalized to sum=1. "
        "After normalization: business hours ~59%, morning ~12%, evening ~12%, night ~16%."
    )
    
    return TemporalWeights(
        name="stylized_demand",
        weights=weights,
        description=description
    )


def create_business_hours_weights(
    n_slots: int,
    slot_duration_min: int = 5
) -> TemporalWeights:
    """
    Create weights focusing only on business hours (07:00-21:00).
    
    This variant assigns zero weight to night hours, focusing exclusively
    on typical business/leisure travel periods.
    
    Parameters
    ----------
    n_slots : int
        Number of time slots
    slot_duration_min : int
        Duration of each slot in minutes
        
    Returns
    -------
    TemporalWeights
        Business hours weighting scheme
    """
    weights = np.zeros(n_slots)
    
    start_slot = (7 * 60) // slot_duration_min
    end_slot = (21 * 60) // slot_duration_min
    
    # Uniform within business hours
    weights[start_slot:end_slot] = 1.0
    weights = weights / weights.sum()
    
    return TemporalWeights(
        name="business_hours",
        weights=weights,
        description="Uniform distribution during business hours (07:00-21:00) only"
    )


class TemporalAccessibilityCalculator:
    """
    Calculator for time-dependent accessibility metrics with multiple
    temporal aggregation schemes.
    
    Attributes
    ----------
    n_slots : int
        Number of time slots per day
    slot_duration_min : int
        Duration of each time slot in minutes
    weighting_schemes : Dict[str, TemporalWeights]
        Available temporal weighting schemes
    """
    
    def __init__(self, n_slots: int = 288, slot_duration_min: int = 5):
        """
        Initialize calculator with temporal resolution.
        
        Parameters
        ----------
        n_slots : int
            Number of time slots per day (default: 288 for 5-min resolution)
        slot_duration_min : int
            Duration of each slot in minutes (default: 5)
        """
        self.n_slots = n_slots
        self.slot_duration_min = slot_duration_min
        
        # Initialize standard weighting schemes
        self.weighting_schemes = {
            'uniform': create_uniform_weights(n_slots),
            'stylized_demand': create_stylized_demand_weights(n_slots, slot_duration_min),
            'business_hours': create_business_hours_weights(n_slots, slot_duration_min)
        }
    
    def add_weighting_scheme(self, scheme: TemporalWeights):
        """
        Add a custom weighting scheme.
        
        Parameters
        ----------
        scheme : TemporalWeights
            Custom weighting scheme
        """
        if len(scheme.weights) != self.n_slots:
            raise ValueError(
                f"Scheme must have {self.n_slots} weights, got {len(scheme.weights)}"
            )
        self.weighting_schemes[scheme.name] = scheme
    
    def calculate_temporal_accessibility(
        self,
        accessibility_matrix: np.ndarray,
        scheme: str = 'uniform'
    ) -> np.ndarray:
        """
        Calculate time-averaged accessibility with specified weighting scheme.
        
        Parameters
        ----------
        accessibility_matrix : np.ndarray
            3D array of shape (n_origins, n_destinations, n_time_slots)
            containing accessibility A(i,j,t) for each OD pair and time slot
        scheme : str
            Name of weighting scheme to use ('uniform', 'stylized_demand', etc.)
            
        Returns
        -------
        np.ndarray
            2D array of shape (n_origins, n_destinations) containing
            time-averaged accessibility A_daily(i,j)
            
        Notes
        -----
        Computes: A_daily(i,j) = Σ_t w(t) * A(i,j,t)
        where w(t) are the temporal weights.
        """
        if scheme not in self.weighting_schemes:
            raise ValueError(
                f"Unknown scheme '{scheme}'. Available: {list(self.weighting_schemes.keys())}"
            )
        
        weights = self.weighting_schemes[scheme].weights
        
        # Validate dimensions
        if accessibility_matrix.shape[2] != self.n_slots:
            raise ValueError(
                f"Accessibility matrix must have {self.n_slots} time slots, "
                f"got {accessibility_matrix.shape[2]}"
            )
        
        # Weighted average over time dimension
        # Shape: (n_origins, n_destinations, n_slots) @ (n_slots,) 
        #     -> (n_origins, n_destinations)
        weighted_accessibility = np.tensordot(
            accessibility_matrix,
            weights,
            axes=([2], [0])
        )
        
        return weighted_accessibility
    
    def calculate_all_schemes(
        self,
        accessibility_matrix: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """
        Calculate temporal accessibility for all available weighting schemes.
        
        Parameters
        ----------
        accessibility_matrix : np.ndarray
            3D accessibility array
            
        Returns
        -------
        Dict[str, np.ndarray]
            Dictionary mapping scheme names to time-averaged accessibility matrices
        """
        results = {}
        for scheme_name in self.weighting_schemes:
            results[scheme_name] = self.calculate_temporal_accessibility(
                accessibility_matrix,
                scheme=scheme_name
            )
        return results
    
    def compare_schemes(
        self,
        accessibility_matrix: np.ndarray,
        population_weights: Optional[np.ndarray] = None
    ) -> Dict[str, float]:
        """
        Compare aggregate accessibility across different weighting schemes.
        
        Parameters
        ----------
        accessibility_matrix : np.ndarray
            3D accessibility array
        population_weights : np.ndarray, optional
            Population weights for stations. If None, uses uniform weights.
            
        Returns
        -------
        Dict[str, float]
            Dictionary mapping scheme names to aggregate accessibility values
        """
        n_stations = accessibility_matrix.shape[0]
        
        if population_weights is None:
            population_weights = np.ones(n_stations) / n_stations
        else:
            # Normalize
            population_weights = population_weights / population_weights.sum()
        
        results = {}
        
        for scheme_name in self.weighting_schemes:
            # Get time-averaged accessibility
            A_daily = self.calculate_temporal_accessibility(
                accessibility_matrix,
                scheme=scheme_name
            )
            
            # Population-weighted aggregate
            # Aggregate = Σ_i Σ_j p(i) * p(j) * A(i,j)
            aggregate = np.sum(
                population_weights[:, np.newaxis] * 
                population_weights[np.newaxis, :] * 
                A_daily
            )
            
            results[scheme_name] = aggregate
        
        return results
    
    def sensitivity_analysis(
        self,
        accessibility_matrix: np.ndarray,
        population_weights: Optional[np.ndarray] = None,
        n_perturbations: int = 100,
        perturbation_scale: float = 0.1
    ) -> Dict[str, Dict[str, float]]:
        """
        Sensitivity analysis: perturb temporal weights and measure impact.
        
        Parameters
        ----------
        accessibility_matrix : np.ndarray
            3D accessibility array
        population_weights : np.ndarray, optional
            Population weights
        n_perturbations : int
            Number of random perturbations to test
        perturbation_scale : float
            Scale of random perturbations (fraction of original weights)
            
        Returns
        -------
        Dict[str, Dict[str, float]]
            For each scheme, statistics on aggregate accessibility variation
        """
        base_results = self.compare_schemes(accessibility_matrix, population_weights)
        
        sensitivity = {}
        
        for scheme_name, base_value in base_results.items():
            base_weights = self.weighting_schemes[scheme_name].weights.copy()
            perturbed_values = []
            
            for _ in range(n_perturbations):
                # Random perturbation
                perturbation = np.random.normal(
                    0, 
                    perturbation_scale * base_weights,
                    size=self.n_slots
                )
                perturbed_weights = base_weights + perturbation
                perturbed_weights = np.maximum(perturbed_weights, 0)  # Non-negative
                perturbed_weights = perturbed_weights / perturbed_weights.sum()  # Normalize
                
                # Calculate with perturbed weights
                A_daily = np.tensordot(accessibility_matrix, perturbed_weights, axes=([2], [0]))
                
                if population_weights is not None:
                    pw = population_weights / population_weights.sum()
                    aggregate = np.sum(pw[:, np.newaxis] * pw[np.newaxis, :] * A_daily)
                else:
                    aggregate = A_daily.mean()
                
                perturbed_values.append(aggregate)
            
            # Statistics
            perturbed_values = np.array(perturbed_values)
            sensitivity[scheme_name] = {
                'base': base_value,
                'mean': perturbed_values.mean(),
                'std': perturbed_values.std(),
                'min': perturbed_values.min(),
                'max': perturbed_values.max(),
                'cv': perturbed_values.std() / perturbed_values.mean() if perturbed_values.mean() != 0 else np.nan
            }
        
        return sensitivity


# Example usage and testing
if __name__ == "__main__":
    # Create calculator
    calc = TemporalAccessibilityCalculator(n_slots=288, slot_duration_min=5)
    
    # Display available schemes
    print("Available weighting schemes:")
    for name, scheme in calc.weighting_schemes.items():
        print(f"\n{name}:")
        print(f"  {scheme.description}")
        print(f"  Sum of weights: {scheme.weights.sum():.6f}")
        print(f"  Mean weight: {scheme.weights.mean():.6f}")
        print(f"  Max weight: {scheme.weights.max():.6f}")
    
    # Test with synthetic data
    n_stations = 10
    n_slots = 288
    
    # Synthetic accessibility: better during day, worse at night
    np.random.seed(42)
    base_accessibility = np.random.uniform(100, 200, (n_stations, n_stations))
    
    # Add temporal variation
    time_factor = np.ones(n_slots)
    # Worse at night (slots 0-7am and 9pm-midnight)
    time_factor[:84] = 1.3  # 0-7am (worse)
    time_factor[252:] = 1.2  # 9pm-midnight (worse)
    
    accessibility_3d = base_accessibility[:, :, np.newaxis] * time_factor[np.newaxis, np.newaxis, :]
    
    # Calculate for all schemes
    results = calc.calculate_all_schemes(accessibility_3d)
    
    print("\n\nTest Results (synthetic data):")
    print("Mean accessibility by scheme:")
    for scheme_name, A_daily in results.items():
        print(f"  {scheme_name}: {A_daily.mean():.2f} minutes")
    
    # Compare aggregate
    pop = np.random.uniform(10000, 1000000, n_stations)
    aggregates = calc.compare_schemes(accessibility_3d, pop)
    
    print("\nPopulation-weighted aggregate:")
    for scheme_name, value in aggregates.items():
        print(f"  {scheme_name}: {value:.2f}")


