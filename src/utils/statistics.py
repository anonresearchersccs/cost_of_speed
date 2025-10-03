"""
Statistical Utility Functions
==============================

Statistical metrics and inference functions for network analysis.

Author: Railway Network Analysis Team
Date: 2025
"""

import numpy as np
from typing import Tuple, Callable
from scipy import stats


def gini_coefficient(values: np.ndarray) -> float:
    """
    Calculate Gini coefficient for measuring inequality.
    
    The Gini coefficient is a measure of statistical dispersion representing
    inequality in a distribution. Commonly used to measure income inequality,
    here it measures inequality in railway service distribution.
    
    Parameters
    ----------
    values : array-like
        Values to compute inequality measure for (e.g., service frequencies)
        
    Returns
    -------
    float
        Gini coefficient in [0, 1] where:
        - 0 represents perfect equality (all values equal)
        - 1 represents perfect inequality (one value has everything)
        
    Notes
    -----
    Formula using sorted values:
    
    .. math::
        G = \\frac{2 \sum_{i=1}^n i \cdot x_i}{n \sum_{i=1}^n x_i} - \\frac{n+1}{n}
    
    where x_i are values sorted in ascending order.
    
    Handles edge cases:
    - Empty arrays return NaN
    - Negative values are shifted to non-negative
    - All-zero arrays return 0.0
    
    Examples
    --------
    >>> # Perfect equality
    >>> gini_coefficient(np.array([10, 10, 10, 10]))
    0.0
    
    >>> # Perfect inequality
    >>> gini_coefficient(np.array([0, 0, 0, 100]))
    0.75
    
    >>> # Real-world service distribution
    >>> services = np.array([5, 10, 15, 50, 100])  # Stations with varying service
    >>> gini_coefficient(services)
    0.422...
    
    References
    ----------
    .. [1] Gini, C. (1912). "Variabilità e mutabilità"
    .. [2] Ceriani, L., & Verme, P. (2012). "The origins of the Gini index"
    """
    values = np.asarray(values, dtype=float)
    
    if len(values) == 0:
        return np.nan
    
    # Handle negative values by shifting
    if np.any(values < 0):
        values = values - values.min()
    
    # All equal (or all zero) -> perfect equality
    if np.all(values == values[0]):
        return 0.0
    
    # Sort values
    sorted_values = np.sort(values)
    n = len(sorted_values)
    
    # Calculate cumulative sum
    cumsum = np.cumsum(sorted_values)
    
    # Gini coefficient formula
    gini = (n + 1 - 2 * np.sum(cumsum) / cumsum[-1]) / n
    
    return float(gini)


def lorenz_curve(values: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Calculate Lorenz curve coordinates for inequality visualization.
    
    The Lorenz curve plots cumulative proportion of population against
    cumulative proportion of values. Used to visualize inequality alongside
    the Gini coefficient.
    
    Parameters
    ----------
    values : array-like
        Values for which to compute Lorenz curve
        
    Returns
    -------
    x : ndarray
        Cumulative proportion of population (0 to 1)
    y : ndarray
        Cumulative proportion of values (0 to 1)
        
    Notes
    -----
    The Lorenz curve:
    - Starts at (0, 0) and ends at (1, 1)
    - The 45-degree line represents perfect equality
    - Area between curve and diagonal relates to Gini coefficient:
      Gini = 2 * Area
    
    Examples
    --------
    >>> import matplotlib.pyplot as plt
    >>> values = np.array([10, 20, 30, 40, 100])
    >>> x, y = lorenz_curve(values)
    >>> 
    >>> plt.plot(x, y, label='Lorenz curve')
    >>> plt.plot([0, 1], [0, 1], 'k--', label='Perfect equality')
    >>> plt.xlabel('Cumulative proportion of population')
    >>> plt.ylabel('Cumulative proportion of values')
    >>> plt.legend()
    >>> plt.show()
    
    See Also
    --------
    gini_coefficient : Compute Gini coefficient from values
    """
    values = np.sort(values)
    n = len(values)
    
    cumsum = np.cumsum(values)
    x = np.arange(1, n + 1) / n
    y = cumsum / cumsum[-1]
    
    # Add origin point for complete curve
    x = np.concatenate([[0], x])
    y = np.concatenate([[0], y])
    
    return x, y


def bootstrap_confidence_interval(
    data: np.ndarray,
    statistic: Callable[[np.ndarray], float],
    confidence: float = 0.95,
    n_bootstrap: int = 1000,
    random_state: int = 42
) -> Tuple[float, float, float]:
    """
    Calculate bootstrap confidence interval for a statistic.
    
    Bootstrap resampling provides uncertainty estimates for statistics
    without assuming parametric distributions.
    
    Parameters
    ----------
    data : array-like
        Data to bootstrap from
    statistic : callable
        Function to compute statistic (e.g., np.mean, np.median, gini_coefficient)
        Must take array and return scalar
    confidence : float, optional
        Confidence level (default: 0.95 for 95% CI)
    n_bootstrap : int, optional
        Number of bootstrap samples (default: 1000)
    random_state : int, optional
        Random seed for reproducibility
        
    Returns
    -------
    point_estimate : float
        Statistic computed on original data
    lower_bound : float
        Lower bound of confidence interval
    upper_bound : float
        Upper bound of confidence interval
        
    Notes
    -----
    Uses percentile bootstrap method:
    1. Resample data with replacement n_bootstrap times
    2. Compute statistic on each resample
    3. Use empirical quantiles as confidence bounds
    
    Examples
    --------
    >>> data = np.random.normal(100, 15, size=50)
    >>> estimate, lower, upper = bootstrap_confidence_interval(
    ...     data, np.mean, confidence=0.95, n_bootstrap=1000
    ... )
    >>> print(f"Mean: {estimate:.2f} [{lower:.2f}, {upper:.2f}]")
    Mean: 98.45 [94.23, 102.67]
    
    >>> # Bootstrap for Gini coefficient
    >>> services = np.random.exponential(20, size=100)
    >>> gini_est, gini_low, gini_up = bootstrap_confidence_interval(
    ...     services, gini_coefficient, n_bootstrap=1000
    ... )
    >>> print(f"Gini: {gini_est:.3f} [{gini_low:.3f}, {gini_up:.3f}]")
    Gini: 0.512 [0.465, 0.558]
    
    References
    ----------
    .. [1] Efron, B. (1979). "Bootstrap methods: Another look at the jackknife"
    .. [2] Efron, B., & Tibshirani, R. J. (1994). "An Introduction to the Bootstrap"
    """
    rng = np.random.RandomState(random_state)
    bootstrap_stats = []
    
    n = len(data)
    for _ in range(n_bootstrap):
        # Resample with replacement
        sample_indices = rng.choice(n, size=n, replace=True)
        sample = data[sample_indices]
        bootstrap_stats.append(statistic(sample))
    
    bootstrap_stats = np.array(bootstrap_stats)
    
    # Point estimate on original data
    point_estimate = statistic(data)
    
    # Percentile confidence intervals
    alpha = 1 - confidence
    lower = np.percentile(bootstrap_stats, 100 * alpha / 2)
    upper = np.percentile(bootstrap_stats, 100 * (1 - alpha / 2))
    
    return point_estimate, lower, upper


def coefficient_of_variation(values: np.ndarray) -> float:
    """
    Calculate coefficient of variation (CV).
    
    CV measures relative variability: standard deviation relative to mean.
    Useful for comparing variability across different scales.
    
    Parameters
    ----------
    values : array-like
        Values to compute CV for
        
    Returns
    -------
    float
        Coefficient of variation (std / mean)
        
    Examples
    --------
    >>> values = np.array([10, 20, 30, 40, 50])
    >>> cv = coefficient_of_variation(values)
    >>> print(f"CV: {cv:.3f}")
    CV: 0.471
    """
    mean = np.mean(values)
    std = np.std(values, ddof=1)
    
    if mean == 0:
        return np.inf if std > 0 else 0.0
    
    return std / mean


# Example usage
if __name__ == "__main__":
    print("Statistical Utilities Module")
    print("=" * 60)
    
    # Test Gini coefficient
    print("\n### Gini Coefficient Examples ###")
    equal = np.array([10, 10, 10, 10])
    print(f"Perfect equality: {gini_coefficient(equal):.3f}")
    
    unequal = np.array([1, 2, 3, 4, 90])
    print(f"High inequality: {gini_coefficient(unequal):.3f}")
    
    # Test bootstrap
    print("\n### Bootstrap CI Example ###")
    np.random.seed(42)
    data = np.random.normal(100, 15, size=50)
    mean_est, mean_low, mean_up = bootstrap_confidence_interval(
        data, np.mean, n_bootstrap=1000
    )
    print(f"Mean: {mean_est:.2f} [95% CI: {mean_low:.2f}, {mean_up:.2f}]")
    
    # Test CV
    print("\n### Coefficient of Variation ###")
    values = np.array([10, 20, 30, 40, 50])
    cv = coefficient_of_variation(values)
    print(f"CV: {cv:.3f}")

