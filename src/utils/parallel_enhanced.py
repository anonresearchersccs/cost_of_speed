"""
Enhanced Parallel Processing Utilities
=======================================

Optimized for high-performance computing with many cores and large RAM.
Uses joblib for better memory management and progress monitoring.

Author: Railway Network Analysis Team
Date: 2025
Version: 2.0 - Enhanced for 12+ cores
"""

import numpy as np
from joblib import Parallel, delayed, cpu_count
from typing import Callable, Iterable, Any, List, Tuple, Optional
import warnings
from functools import partial


def parallel_map_enhanced(func: Callable, 
                          iterable: Iterable, 
                          n_cores: int = None, 
                          batch_size: str = 'auto',
                          prefer: str = 'processes',
                          verbose: int = 0) -> List[Any]:
    """
    Enhanced parallel map using joblib for better performance.
    
    Parameters
    ----------
    func : callable
        Function to apply to each element
    iterable : iterable
        Items to process
    n_cores : int, optional
        Number of cores (default: all available)
    batch_size : int or 'auto', optional
        Batch size for parallel execution (default: 'auto')
    prefer : str, optional
        Backend preference: 'processes' or 'threads' (default: 'processes')
    verbose : int, optional
        Verbosity level (0=silent, 1-10=progress, 50=detailed)
        
    Returns
    -------
    list
        Results from applying func to each element
        
    Notes
    -----
    Advantages over basic multiprocessing:
    - Better memory management (copy-on-write)
    - Progress bars (when verbose > 0)
    - Automatic batch size optimization
    - More robust error handling
    """
    if n_cores is None:
        n_cores = cpu_count()
    
    if n_cores == 1:
        return [func(item) for item in iterable]
    
    try:
        results = Parallel(
            n_jobs=n_cores, 
            batch_size=batch_size,
            prefer=prefer,
            verbose=verbose
        )(delayed(func)(item) for item in iterable)
        
        return results
    
    except Exception as e:
        warnings.warn(f"Parallel execution failed: {e}. Falling back to sequential.")
        return [func(item) for item in iterable]


def parallel_starmap_enhanced(func: Callable, 
                               iterable: Iterable[Tuple], 
                               n_cores: int = None,
                               verbose: int = 0) -> List[Any]:
    """
    Enhanced parallel starmap using joblib.
    
    Parameters
    ----------
    func : callable
        Function to apply
    iterable : iterable of tuples
        Arguments for each function call
    n_cores : int, optional
        Number of cores
    verbose : int, optional
        Verbosity level (0-50)
        
    Returns
    -------
    list
        Results from function calls
    """
    if n_cores is None:
        n_cores = cpu_count()
    
    if n_cores == 1:
        return [func(*args) for args in iterable]
    
    try:
        results = Parallel(n_jobs=n_cores, verbose=verbose)(
            delayed(func)(*args) for args in iterable
        )
        return results
    
    except Exception as e:
        warnings.warn(f"Parallel execution failed: {e}. Falling back to sequential.")
        return [func(*args) for args in iterable]


def parallel_dijkstra(distance_matrix: np.ndarray,
                      origins: Optional[List[int]] = None,
                      n_cores: int = None,
                      verbose: int = 0) -> np.ndarray:
    """
    Compute shortest paths from multiple origins in parallel.
    
    Optimized for large networks with many origins.
    
    Parameters
    ----------
    distance_matrix : ndarray, shape (n_nodes, n_nodes)
        Distance/cost matrix (sparse or dense)
    origins : list of int, optional
        Origin indices (default: all nodes)
    n_cores : int, optional
        Number of cores
    verbose : int, optional
        Progress verbosity (0-50)
        
    Returns
    -------
    distances : ndarray, shape (len(origins), n_nodes)
        Shortest distances from each origin to all nodes
        
    Examples
    --------
    >>> # Calculate accessibility from all stations
    >>> from scipy.sparse.csgraph import dijkstra
    >>> dist_matrix = np.random.rand(100, 100)
    >>> distances = parallel_dijkstra(dist_matrix, n_cores=12, verbose=10)
    >>> print(distances.shape)
    (100, 100)
    
    Notes
    -----
    For very large matrices (>10K nodes), consider using sparse format.
    Speedup is near-linear up to 12 cores for independent origins.
    """
    from scipy.sparse.csgraph import dijkstra
    from scipy.sparse import issparse, csr_matrix
    
    if n_cores is None:
        n_cores = cpu_count()
    
    n_nodes = distance_matrix.shape[0]
    
    if origins is None:
        origins = list(range(n_nodes))
    
    # Convert to sparse if not already
    if not issparse(distance_matrix):
        if distance_matrix.size > 1e6:  # Only for large matrices
            distance_matrix = csr_matrix(distance_matrix)
    
    def compute_single_origin(origin_idx):
        """Compute shortest paths from single origin."""
        return dijkstra(
            distance_matrix, 
            directed=False, 
            indices=origin_idx,
            return_predecessors=False
        )
    
    # Parallel execution
    if n_cores == 1 or len(origins) < n_cores:
        distances = [compute_single_origin(orig) for orig in origins]
    else:
        distances = Parallel(n_jobs=n_cores, verbose=verbose, prefer='processes')(
            delayed(compute_single_origin)(orig) for orig in origins
        )
    
    return np.array(distances)


def parallel_bootstrap(func: Callable,
                       data: np.ndarray,
                       n_iterations: int = 1000,
                       n_cores: int = None,
                       random_state: int = None,
                       verbose: int = 0,
                       **kwargs) -> np.ndarray:
    """
    Parallel bootstrap resampling.
    
    Distributes bootstrap iterations across cores for maximum speed.
    
    Parameters
    ----------
    func : callable
        Function to apply to each bootstrap sample
        Signature: func(sample_data, **kwargs) -> scalar or array
    data : ndarray
        Data to bootstrap
    n_iterations : int, optional
        Number of bootstrap iterations (default: 1000)
    n_cores : int, optional
        Number of cores
    random_state : int, optional
        Random seed for reproducibility
    verbose : int, optional
        Progress verbosity
    **kwargs
        Additional arguments passed to func
        
    Returns
    -------
    results : ndarray, shape (n_iterations,) or (n_iterations, ...)
        Bootstrap results
        
    Examples
    --------
    >>> # Bootstrap mean calculation
    >>> def my_stat(data):
    ...     return np.mean(data)
    >>> 
    >>> data = np.random.randn(1000)
    >>> boot_results = parallel_bootstrap(my_stat, data, n_iterations=10000, n_cores=12)
    >>> ci_lower, ci_upper = np.percentile(boot_results, [2.5, 97.5])
    >>> print(f"95% CI: [{ci_lower:.3f}, {ci_upper:.3f}]")
    
    Notes
    -----
    Each core processes n_iterations // n_cores bootstrap samples.
    Uses independent random seeds per worker for true independence.
    """
    if n_cores is None:
        n_cores = cpu_count()
    
    # Set base random state
    if random_state is not None:
        np.random.seed(random_state)
    
    # Generate independent seeds for each worker
    seeds = np.random.randint(0, 2**31, n_iterations)
    
    def single_bootstrap_iteration(seed):
        """Single bootstrap iteration with independent seed."""
        rng = np.random.RandomState(seed)
        sample_indices = rng.choice(len(data), len(data), replace=True)
        sample_data = data[sample_indices]
        return func(sample_data, **kwargs)
    
    # Parallel execution
    if n_cores == 1:
        results = [single_bootstrap_iteration(seed) for seed in seeds]
    else:
        results = Parallel(n_jobs=n_cores, verbose=verbose, prefer='processes')(
            delayed(single_bootstrap_iteration)(seed) for seed in seeds
        )
    
    return np.array(results)


def parallel_station_calculation(func: Callable,
                                  stations: np.ndarray,
                                  network_data: Any,
                                  n_cores: int = None,
                                  verbose: int = 10,
                                  **kwargs) -> List[Any]:
    """
    Parallel calculation for each station.
    
    Generic wrapper for station-wise parallel computation.
    
    Parameters
    ----------
    func : callable
        Function to apply per station
        Signature: func(station_id, network_data, **kwargs) -> result
    stations : ndarray
        Station IDs or indices
    network_data : any
        Network/graph data (passed to each worker)
    n_cores : int, optional
        Number of cores
    verbose : int, optional
        Progress verbosity (default: 10 for progress bar)
    **kwargs
        Additional arguments to func
        
    Returns
    -------
    results : list
        Results for each station
        
    Examples
    --------
    >>> # Calculate accessibility for each station
    >>> def calc_accessibility(station_id, network):
    ...     return network.accessibility_from(station_id)
    >>> 
    >>> results = parallel_station_calculation(
    ...     calc_accessibility,
    ...     station_ids,
    ...     network,
    ...     n_cores=12,
    ...     verbose=10
    ... )
    """
    if n_cores is None:
        n_cores = cpu_count()
    
    # Wrapper to include station ID
    def station_wrapper(station_id):
        return func(station_id, network_data, **kwargs)
    
    if n_cores == 1 or len(stations) < 4:
        results = [station_wrapper(sid) for sid in stations]
    else:
        results = Parallel(n_jobs=n_cores, verbose=verbose, prefer='processes')(
            delayed(station_wrapper)(sid) for sid in stations
        )
    
    return results


def parallel_matrix_operation(func: Callable,
                               matrix: np.ndarray,
                               axis: int = 0,
                               n_cores: int = None,
                               verbose: int = 0) -> np.ndarray:
    """
    Apply function to matrix rows/columns in parallel.
    
    Useful for row-wise or column-wise operations on large matrices.
    
    Parameters
    ----------
    func : callable
        Function to apply to each row/column
        Signature: func(row_or_col) -> result
    matrix : ndarray
        Input matrix
    axis : int, optional
        Axis to iterate (0=rows, 1=columns)
    n_cores : int, optional
        Number of cores
    verbose : int, optional
        Progress verbosity
        
    Returns
    -------
    results : ndarray
        Stacked results
        
    Examples
    --------
    >>> # Calculate row statistics in parallel
    >>> matrix = np.random.rand(10000, 500)
    >>> row_means = parallel_matrix_operation(
    ...     lambda row: np.mean(row),
    ...     matrix,
    ...     axis=0,
    ...     n_cores=12
    ... )
    """
    if n_cores is None:
        n_cores = cpu_count()
    
    if axis == 0:
        slices = [matrix[i, :] for i in range(matrix.shape[0])]
    else:
        slices = [matrix[:, i] for i in range(matrix.shape[1])]
    
    if n_cores == 1 or len(slices) < 4:
        results = [func(s) for s in slices]
    else:
        results = Parallel(n_jobs=n_cores, verbose=verbose)(
            delayed(func)(s) for s in slices
        )
    
    return np.array(results)


def get_memory_efficient_chunksize(n_tasks: int, 
                                    n_cores: int,
                                    task_memory_mb: float = 100) -> int:
    """
    Calculate chunk size considering available memory.
    
    Parameters
    ----------
    n_tasks : int
        Number of tasks
    n_cores : int
        Number of cores
    task_memory_mb : float, optional
        Estimated memory per task in MB (default: 100)
        
    Returns
    -------
    int
        Optimal chunk size
        
    Notes
    -----
    For systems with 128 GB RAM, this allows much larger batch sizes
    than default, reducing overhead significantly.
    """
    import psutil
    
    # Get available RAM
    available_ram_mb = psutil.virtual_memory().available / 1e6
    
    # Reserve 20% for OS and other processes
    usable_ram_mb = available_ram_mb * 0.8
    
    # Calculate how many tasks can fit in memory simultaneously
    max_simultaneous = int(usable_ram_mb / task_memory_mb)
    
    # Distribute across cores
    chunksize = max(1, min(
        max_simultaneous // n_cores,
        n_tasks // (n_cores * 4)  # At least 4 batches per core
    ))
    
    return chunksize


# Monitoring utilities
def monitor_parallel_performance(n_cores: int, duration_seconds: float = 5):
    """
    Monitor CPU and memory usage during parallel execution.
    
    Parameters
    ----------
    n_cores : int
        Expected number of cores in use
    duration_seconds : float, optional
        Monitoring duration in seconds
        
    Returns
    -------
    dict
        Performance metrics
    """
    import psutil
    import time
    
    print(f"\nMonitoring parallel performance for {duration_seconds}s...")
    print(f"Expected cores: {n_cores}")
    print("-" * 60)
    
    cpu_samples = []
    mem_samples = []
    
    start = time.time()
    while time.time() - start < duration_seconds:
        cpu_percent = psutil.cpu_percent(interval=0.5, percpu=True)
        mem = psutil.virtual_memory()
        
        cpu_samples.append(cpu_percent)
        mem_samples.append(mem.percent)
    
    # Compute statistics
    cpu_array = np.array(cpu_samples)
    avg_cpu_per_core = np.mean(cpu_array, axis=0)
    avg_total_cpu = np.mean(avg_cpu_per_core)
    cores_active = np.sum(avg_cpu_per_core > 10)  # Cores with >10% usage
    
    print(f"\nResults:")
    print(f"  Average CPU usage: {avg_total_cpu:.1f}%")
    print(f"  Active cores: {cores_active}/{len(avg_cpu_per_core)}")
    print(f"  CPU efficiency: {cores_active/n_cores*100:.1f}% ({cores_active}/{n_cores})")
    print(f"  Average RAM usage: {np.mean(mem_samples):.1f}%")
    print(f"  Peak RAM usage: {np.max(mem_samples):.1f}%")
    
    return {
        'avg_cpu_total': avg_total_cpu,
        'avg_cpu_per_core': avg_cpu_per_core,
        'cores_active': cores_active,
        'avg_mem_percent': np.mean(mem_samples),
        'peak_mem_percent': np.max(mem_samples)
    }


# Example usage
if __name__ == "__main__":
    print("Enhanced Parallel Processing Utilities")
    print("=" * 70)
    
    # Test enhanced parallel map
    print("\n### Enhanced Parallel Map ###")
    def square(x):
        import time
        time.sleep(0.01)  # Simulate work
        return x ** 2
    
    import time
    start = time.time()
    results = parallel_map_enhanced(square, range(100), n_cores=12, verbose=10)
    elapsed = time.time() - start
    print(f"Results (first 10): {results[:10]}")
    print(f"Time: {elapsed:.2f}s")
    
    # Test parallel Dijkstra
    print("\n### Parallel Dijkstra ###")
    from scipy.sparse import random as sparse_random
    dist_matrix = sparse_random(1000, 1000, density=0.1, format='csr')
    dist_matrix = dist_matrix + dist_matrix.T  # Make symmetric
    
    start = time.time()
    distances = parallel_dijkstra(dist_matrix, origins=list(range(100)), n_cores=12, verbose=0)
    elapsed = time.time() - start
    print(f"Computed distances for 100 origins in {elapsed:.2f}s")
    print(f"Result shape: {distances.shape}")
    
    # Test parallel bootstrap
    print("\n### Parallel Bootstrap ###")
    data = np.random.randn(10000)
    
    def my_statistic(sample):
        return np.percentile(sample, 95)
    
    start = time.time()
    boot_results = parallel_bootstrap(my_statistic, data, n_iterations=10000, n_cores=12, verbose=10)
    elapsed = time.time() - start
    print(f"10,000 bootstrap iterations in {elapsed:.2f}s")
    print(f"95% CI: [{np.percentile(boot_results, 2.5):.3f}, {np.percentile(boot_results, 97.5):.3f}]")




