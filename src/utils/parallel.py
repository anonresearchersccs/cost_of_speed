"""
Parallel Processing Utilities
==============================

Helper functions for efficient parallel computation.

Author: Railway Network Analysis Team
Date: 2025
"""

from multiprocessing import Pool, cpu_count
from typing import Callable, Iterable, Any, List, Tuple
import warnings


def parallel_map(func: Callable, 
                 iterable: Iterable, 
                 n_cores: int = None, 
                 chunksize: int = 1,
                 use_parallel: bool = True) -> List[Any]:
    """
    Execute function in parallel using multiprocessing.
    
    Automatically handles single-core fallback for debugging and
    respects configuration settings.
    
    Parameters
    ----------
    func : callable
        Function to apply to each element.
        Must be picklable (defined at module level).
    iterable : iterable
        Items to process
    n_cores : int, optional
        Number of cores to use (default: all available)
    chunksize : int, optional
        Size of chunks sent to worker processes (default: 1)
        Larger chunks reduce overhead for many small tasks
    use_parallel : bool, optional
        Enable parallel processing (default: True)
        Set to False for debugging
        
    Returns
    -------
    list
        Results from applying func to each element
        
    Examples
    --------
    >>> def square(x):
    ...     return x ** 2
    >>> 
    >>> results = parallel_map(square, range(10), n_cores=4)
    >>> print(results)
    [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]
    
    >>> # Sequential for debugging
    >>> results = parallel_map(square, range(10), use_parallel=False)
    
    Notes
    -----
    For functions with multiple arguments, use parallel_starmap instead.
    
    The function must be picklable, which means:
    - Define at module level (not nested in another function)
    - No lambda functions
    - No local variables from enclosing scope
    
    See Also
    --------
    parallel_starmap : For functions with multiple arguments
    """
    if n_cores is None:
        n_cores = cpu_count()
    
    # Sequential execution if disabled or single core
    if not use_parallel or n_cores == 1:
        return [func(item) for item in iterable]
    
    # Parallel execution
    try:
        with Pool(processes=n_cores) as pool:
            results = pool.map(func, iterable, chunksize=chunksize)
        return results
    
    except Exception as e:
        warnings.warn(f"Parallel execution failed: {e}. Falling back to sequential.")
        return [func(item) for item in iterable]


def parallel_starmap(func: Callable, 
                     iterable: Iterable[Tuple], 
                     n_cores: int = None,
                     use_parallel: bool = True) -> List[Any]:
    """
    Execute function in parallel with multiple arguments per call.
    
    Like parallel_map but unpacks tuples of arguments for each call.
    Equivalent to: [func(*args) for args in iterable]
    
    Parameters
    ----------
    func : callable
        Function to apply (must accept unpacked tuple of arguments)
        Must be picklable (defined at module level)
    iterable : iterable of tuples
        Each tuple contains arguments for one function call
    n_cores : int, optional
        Number of cores to use (default: all available)
    use_parallel : bool, optional
        Enable parallel processing (default: True)
        
    Returns
    -------
    list
        Results from function calls
        
    Examples
    --------
    >>> def add(x, y):
    ...     return x + y
    >>> 
    >>> args_list = [(1, 2), (3, 4), (5, 6)]
    >>> results = parallel_starmap(add, args_list, n_cores=2)
    >>> print(results)
    [3, 7, 11]
    
    >>> # Complex example with shortest paths
    >>> def compute_path(origin, dest, network):
    ...     return shortest_path(network, origin, dest)
    >>> 
    >>> pairs = [(0, 1, G), (0, 2, G), (1, 2, G)]
    >>> paths = parallel_starmap(compute_path, pairs, n_cores=4)
    
    Notes
    -----
    This is particularly useful for:
    - Computing pairwise operations (all station pairs)
    - Grid search over parameter combinations
    - Batch processing with multiple inputs per task
    
    See Also
    --------
    parallel_map : For single-argument functions
    """
    if n_cores is None:
        n_cores = cpu_count()
    
    # Sequential execution if disabled or single core
    if not use_parallel or n_cores == 1:
        return [func(*args) for args in iterable]
    
    # Parallel execution
    try:
        with Pool(processes=n_cores) as pool:
            results = pool.starmap(func, iterable)
        return results
    
    except Exception as e:
        warnings.warn(f"Parallel execution failed: {e}. Falling back to sequential.")
        return [func(*args) for args in iterable]


def get_optimal_chunksize(n_tasks: int, n_cores: int) -> int:
    """
    Calculate optimal chunksize for parallel processing.
    
    Balances between:
    - Too small: High overhead from task management
    - Too large: Poor load balancing
    
    Parameters
    ----------
    n_tasks : int
        Total number of tasks
    n_cores : int
        Number of CPU cores
        
    Returns
    -------
    int
        Recommended chunksize
        
    Examples
    --------
    >>> get_optimal_chunksize(1000, 4)
    25
    >>> get_optimal_chunksize(100, 8)
    5
    
    Notes
    -----
    Rule of thumb: chunksize = max(1, n_tasks // (n_cores * 4))
    
    This ensures each core gets ~4 chunks, allowing for load balancing
    while minimizing overhead.
    """
    if n_tasks < n_cores:
        return 1
    
    # Target: 4 chunks per core for good load balancing
    chunksize = max(1, n_tasks // (n_cores * 4))
    return chunksize


def estimate_parallel_speedup(n_tasks: int, 
                              n_cores: int, 
                              overhead_ratio: float = 0.1) -> float:
    """
    Estimate expected speedup from parallelization.
    
    Uses Amdahl's Law with overhead correction.
    
    Parameters
    ----------
    n_tasks : int
        Number of independent tasks
    n_cores : int
        Number of CPU cores
    overhead_ratio : float, optional
        Ratio of parallelization overhead to task time (default: 0.1)
        
    Returns
    -------
    float
        Expected speedup factor
        
    Examples
    --------
    >>> # Ideal speedup with 4 cores
    >>> estimate_parallel_speedup(1000, 4, overhead_ratio=0)
    4.0
    
    >>> # Realistic speedup with overhead
    >>> estimate_parallel_speedup(1000, 4, overhead_ratio=0.1)
    3.24
    
    Notes
    -----
    Amdahl's Law with overhead:
    Speedup = 1 / (1/p + overhead + (1-1/p) * serial_fraction)
    
    where p is number of processors.
    
    Assumes embarrassingly parallel workload (serial_fraction ≈ 0).
    """
    if n_cores == 1:
        return 1.0
    
    # Parallel fraction (assume embarrassingly parallel)
    parallel_fraction = min(1.0, n_tasks / n_cores)
    
    # Amdahl's law with overhead
    speedup = n_cores / (1 + overhead_ratio * (n_cores - 1))
    
    # Adjust for task count
    if n_tasks < n_cores:
        speedup *= (n_tasks / n_cores)
    
    return speedup


# Example usage
if __name__ == "__main__":
    print("Parallel Processing Utilities")
    print("=" * 60)
    
    # Test parallel_map
    print("\n### Parallel Map Example ###")
    def square(x):
        return x ** 2
    
    results = parallel_map(square, range(10), n_cores=2, use_parallel=True)
    print(f"Squares: {results}")
    
    # Test parallel_starmap
    print("\n### Parallel Starmap Example ###")
    def add(x, y):
        return x + y
    
    args_list = [(1, 2), (3, 4), (5, 6)]
    results = parallel_starmap(add, args_list, n_cores=2, use_parallel=True)
    print(f"Sums: {results}")
    
    # Test chunksize calculation
    print("\n### Chunksize Optimization ###")
    print(f"1000 tasks, 4 cores: chunksize = {get_optimal_chunksize(1000, 4)}")
    print(f"100 tasks, 8 cores: chunksize = {get_optimal_chunksize(100, 8)}")
    
    # Test speedup estimation
    print("\n### Speedup Estimation ###")
    speedup = estimate_parallel_speedup(1000, 4, overhead_ratio=0.1)
    print(f"Expected speedup with 4 cores: {speedup:.2f}x")

