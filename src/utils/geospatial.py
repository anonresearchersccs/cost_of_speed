"""
Geospatial Utility Functions
=============================

Functions for geographic distance calculations and coordinate operations.

Author: Railway Network Analysis Team
Date: 2025
"""

import numpy as np
from typing import Tuple, Union


def haversine_distance(coord1: np.ndarray, coord2: np.ndarray) -> float:
    """
    Calculate great circle distance between two points on Earth.
    
    Uses the haversine formula for accurate great-circle distance calculation
    on a sphere. Suitable for distances up to a few thousand kilometers.
    
    Parameters
    ----------
    coord1 : array-like, shape (2,)
        First coordinate as [longitude, latitude] in degrees
    coord2 : array-like, shape (2,)
        Second coordinate as [longitude, latitude] in degrees
        
    Returns
    -------
    float
        Distance in kilometers
        
    Notes
    -----
    Haversine formula:
    
    .. math::
        a = \sin^2(\Delta\phi/2) + \cos\phi_1 \cdot \cos\phi_2 \cdot \sin^2(\Delta\lambda/2)
        
        c = 2 \cdot \text{atan2}(\sqrt{a}, \sqrt{1-a})
        
        d = R \cdot c
    
    where:
    - φ is latitude
    - λ is longitude  
    - R is Earth's radius (6371 km)
    
    Examples
    --------
    >>> madrid = [-3.7038, 40.4168]  # [lon, lat]
    >>> barcelona = [2.1734, 41.3851]
    >>> distance = haversine_distance(madrid, barcelona)
    >>> print(f"Distance: {distance:.1f} km")
    Distance: 504.6 km
    """
    lon1, lat1 = np.radians(coord1)
    lon2, lat2 = np.radians(coord2)
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))  # Clip to avoid numerical issues
    
    earth_radius_km = 6371.0
    return earth_radius_km * c


def haversine_matrix(coords: np.ndarray) -> np.ndarray:
    """
    Compute pairwise haversine distances for multiple coordinates.
    
    Efficiently calculates distances between all pairs of coordinates
    using vectorized operations.
    
    Parameters
    ----------
    coords : array-like, shape (n, 2)
        Coordinates as [longitude, latitude] in degrees.
        Each row is a coordinate pair.
        
    Returns
    -------
    ndarray, shape (n, n)
        Symmetric pairwise distance matrix in kilometers.
        Element (i, j) contains distance from point i to point j.
        
    Notes
    -----
    The resulting matrix is symmetric with zeros on the diagonal.
    
    For large datasets (n > 1000), consider using spatial indexing or
    chunked computation to reduce memory usage.
    
    Examples
    --------
    >>> coords = np.array([
    ...     [-3.7038, 40.4168],  # Madrid
    ...     [2.1734, 41.3851],   # Barcelona
    ...     [-0.3763, 39.4699]   # Valencia
    ... ])
    >>> distances = haversine_matrix(coords)
    >>> print(distances.round(1))
    [[  0.  504.6 302.1]
     [504.6   0.  303.5]
     [302.1 303.5   0. ]]
    """
    n = len(coords)
    distances = np.zeros((n, n))
    
    # Convert to radians
    lon = np.radians(coords[:, 0])
    lat = np.radians(coords[:, 1])
    
    # Vectorized calculation for each row
    for i in range(n):
        dlon = lon - lon[i]
        dlat = lat - lat[i]
        
        a = np.sin(dlat/2)**2 + np.cos(lat[i]) * np.cos(lat) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
        distances[i] = 6371.0 * c
    
    return distances


def validate_coordinates(lon: Union[float, np.ndarray], 
                        lat: Union[float, np.ndarray],
                        region: str = 'spain') -> bool:
    """
    Validate if coordinates are within expected ranges.
    
    Parameters
    ----------
    lon : float or array
        Longitude(s) in degrees
    lat : float or array
        Latitude(s) in degrees
    region : str, optional
        Region to validate against. Options: 'spain', 'world'
        
    Returns
    -------
    bool
        True if all coordinates are valid
        
    Examples
    --------
    >>> validate_coordinates(-3.7038, 40.4168, region='spain')
    True
    >>> validate_coordinates(100, 40, region='spain')
    False
    """
    lon = np.atleast_1d(lon)
    lat = np.atleast_1d(lat)
    
    if region == 'spain':
        # Spain boundaries (approximate)
        valid_lon = np.all((lon >= -10) & (lon <= 5))
        valid_lat = np.all((lat >= 35) & (lat <= 44))
        return valid_lon and valid_lat
    
    elif region == 'world':
        valid_lon = np.all((lon >= -180) & (lon <= 180))
        valid_lat = np.all((lat >= -90) & (lat <= 90))
        return valid_lon and valid_lat
    
    else:
        raise ValueError(f"Unknown region: {region}")


# Example usage
if __name__ == "__main__":
    print("Geospatial Utilities Module")
    print("=" * 60)
    
    # Test haversine distance
    madrid = np.array([-3.7038, 40.4168])
    barcelona = np.array([2.1734, 41.3851])
    
    distance = haversine_distance(madrid, barcelona)
    print(f"\nMadrid to Barcelona: {distance:.1f} km")
    
    # Test matrix calculation
    coords = np.array([madrid, barcelona])
    matrix = haversine_matrix(coords)
    print(f"\nDistance matrix:\n{matrix.round(1)}")
    
    # Test validation
    print(f"\nMadrid coordinates valid for Spain: {validate_coordinates(*madrid, 'spain')}")
    print(f"Invalid coordinates: {validate_coordinates(100, 40, 'spain')}")

