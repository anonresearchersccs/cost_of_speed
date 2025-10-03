"""
Utility Functions Package
==========================

General-purpose utility functions for the railway network analysis.

Modules
-------
geospatial : Geographic distance calculations
statistics : Statistical metrics and inference
time_utils : Time conversion utilities
parallel : Parallel processing helpers
"""

from .geospatial import (
    haversine_distance,
    haversine_matrix,
)

from .statistics import (
    gini_coefficient,
    lorenz_curve,
    bootstrap_confidence_interval,
)

from .time_utils import (
    time_to_slot,
    slot_to_time,
    minutes_to_hhmm,
    hhmm_to_minutes,
)

from .parallel import (
    parallel_map,
    parallel_starmap,
)

__all__ = [
    # Geospatial
    'haversine_distance',
    'haversine_matrix',
    # Statistics
    'gini_coefficient',
    'lorenz_curve',
    'bootstrap_confidence_interval',
    # Time
    'time_to_slot',
    'slot_to_time',
    'minutes_to_hhmm',
    'hhmm_to_minutes',
    # Parallel
    'parallel_map',
    'parallel_starmap',
]

