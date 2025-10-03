"""
Railway Data Loader
===================

Handles loading and preprocessing of railway network data with quality control.

Author: Railway Network Analysis Team  
Date: 2025
"""

import numpy as np
import pandas as pd
import geopandas as gpd
from pathlib import Path
from typing import Dict, Optional, Tuple
import warnings

from .data_validator import DataValidator
# Import from utils (absolute import when src is in path)
try:
    from utils.geospatial import haversine_matrix
except ImportError:
    from ..utils.geospatial import haversine_matrix


class RailwayDataLoader:
    """
    Handles loading and preprocessing of railway network data.
    
    This class manages all data loading operations including:
    - Station geographic data (shapefiles)
    - Train schedule data (Excel/CSV)
    - Data validation and quality control
    - Distance matrix computation
    - Data preprocessing and cleaning
    
    Attributes
    ----------
    config : AnalysisConfig
        Configuration object with data paths and parameters
    validator : DataValidator
        Data validation framework instance
    schedules : dict
        Dictionary mapping year -> schedule DataFrame
    stations : GeoDataFrame
        Station locations and attributes
    distance_matrix : ndarray
        Pairwise haversine distance matrix (km)
        
    Examples
    --------
    >>> from src.data import RailwayDataLoader
    >>> config = AnalysisConfig(mode='full')
    >>> loader = RailwayDataLoader(config)
    >>> success = loader.load_all_data()
    >>> if success:
    ...     stations = loader.stations
    ...     schedule_1990 = loader.schedules[1990]
    """
    
    def __init__(self, config):
        """
        Initialize data loader.
        
        Parameters
        ----------
        config : AnalysisConfig
            Configuration object with data paths
        """
        self.config = config
        self.validator = DataValidator()
        
        # Data containers
        self.schedules: Dict[int, pd.DataFrame] = {}
        self.stations: Optional[gpd.GeoDataFrame] = None
        self.distance_matrix: Optional[np.ndarray] = None
        
        print("=" * 60)
        print("RAILWAY DATA LOADER INITIALIZED")
        print("=" * 60)
        print(f"Data directory: {self.config.data_dir}")
        print(f"Years: {self.config.year_baseline}, {self.config.year_comparison}")
        
    def load_all_data(self) -> bool:
        """
        Load all required data files.
        
        Performs the following steps:
        1. Load and validate station data
        2. Load and validate schedule data for both years
        3. Check consistency between datasets
        4. Calculate distance matrix
        5. Generate validation report
        
        Returns
        -------
        bool
            True if all data loaded successfully
            
        Examples
        --------
        >>> loader = RailwayDataLoader(config)
        >>> if loader.load_all_data():
        ...     print("Data ready for analysis")
        ... else:
        ...     print("Data loading failed")
        """
        print("\n" + "=" * 60)
        print("LOADING DATA")
        print("=" * 60)
        
        try:
            # Step 1: Load stations
            if not self._load_stations():
                return False
            
            # Step 2: Load schedules
            if not self._load_schedule(self.config.year_baseline):
                return False
                
            if not self._load_schedule(self.config.year_comparison):
                return False
            
            # Step 3: Consistency check
            for year in [self.config.year_baseline, self.config.year_comparison]:
                self.validator.validate_schedule_stations_consistency(
                    self.schedules[year], 
                    self.stations
                )
            
            # Step 4: Calculate distances
            self._calculate_distances()
            
            # Step 5: Validation summary
            print("\n" + self.validator.get_validation_report())
            
            if self.validator.errors:
                print("\n✗ Data loading failed due to validation errors")
                return False
            
            print("\n✓ All data loaded successfully")
            self._print_summary()
            return True
            
        except Exception as e:
            print(f"\n✗ Error loading data: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _load_stations(self) -> bool:
        """Load and validate station geographic data."""
        print("\n### Loading Station Data ###")
        
        stations_path = self.config.data_dir / 'RailroadStationsSpain2017.shp'
        
        if not stations_path.exists():
            self.validator._error(f"Stations file not found: {stations_path}")
            return False
        
        try:
            self.stations = gpd.read_file(stations_path)
            print(f"  Loaded {len(self.stations)} stations from shapefile")
            
            # Extract coordinates from geometry (most reliable)
            print("  Extracting coordinates from geometry...")
            self.stations['Longitude'] = self.stations.geometry.x
            self.stations['Latitude'] = self.stations.geometry.y
            
            # Validate
            if not self.validator.validate_stations_data(self.stations):
                return False
            
            return True
            
        except Exception as e:
            self.validator._error(f"Failed to load stations: {e}")
            return False
    
    def _load_schedule(self, year: int) -> bool:
        """
        Load and validate schedule data for a specific year.
        
        Parameters
        ----------
        year : int
            Year to load (e.g., 1990, 2017)
            
        Returns
        -------
        bool
            True if loaded successfully
        """
        print(f"\n### Loading {year} Schedule Data ###")
        
        # Try different file formats
        possible_files = [
            self.config.data_dir / f'TN_Ferrocarril_{year}.xlsx',
            self.config.data_dir / f'TN_Ferrocarril_{year}.csv',
            self.config.data_dir / f'schedules_{year}.xlsx',
            self.config.data_dir / f'schedules_{year}.csv',
        ]
        
        schedule_file = None
        for file_path in possible_files:
            if file_path.exists():
                schedule_file = file_path
                break
        
        if schedule_file is None:
            self.validator._error(
                f"Schedule file for {year} not found. Tried: {[f.name for f in possible_files]}"
            )
            return False
        
        try:
            # Load based on file type
            if schedule_file.suffix == '.xlsx':
                df = pd.read_excel(schedule_file)
            else:
                df = pd.read_csv(schedule_file)
            
            print(f"  Loaded {len(df)} schedule records from {schedule_file.name}")
            
            # Validate
            if not self.validator.validate_schedule_data(df, year):
                return False
            
            # Basic preprocessing
            df = self._preprocess_schedule(df, year)
            
            # Store
            self.schedules[year] = df
            
            return True
            
        except Exception as e:
            self.validator._error(f"Failed to load {year} schedule: {e}")
            return False
    
    def _preprocess_schedule(self, df: pd.DataFrame, year: int) -> pd.DataFrame:
        """
        Preprocess schedule data.
        
        - Remove self-loops
        - Handle missing values
        - Convert data types
        - Sort by time
        
        Parameters
        ----------
        df : DataFrame
            Raw schedule data
        year : int
            Year for logging
            
        Returns
        -------
        DataFrame
            Preprocessed schedule data
        """
        print(f"  Preprocessing {year} schedule...")
        
        original_len = len(df)
        
        # Remove self-loops
        df = df[df['DepStat'] != df['ArrStat']].copy()
        removed_self_loops = original_len - len(df)
        if removed_self_loops > 0:
            print(f"    Removed {removed_self_loops} self-loop connections")
        
        # Ensure integer types for time
        df['DepHour'] = df['DepHour'].astype(int)
        df['DepMin'] = df['DepMin'].astype(int)
        df['ArrHour'] = df['ArrHour'].astype(int)
        df['ArrMin'] = df['ArrMin'].astype(int)
        
        # Sort by departure time
        df = df.sort_values(['DepHour', 'DepMin']).reset_index(drop=True)
        
        print(f"  ✓ Preprocessed: {len(df)} records")
        
        return df
    
    def _calculate_distances(self):
        """Calculate pairwise haversine distance matrix."""
        print("\n### Calculating Distance Matrix ###")
        
        # Extract coordinates
        coords = np.column_stack([
            self.stations['Longitude'].values,
            self.stations['Latitude'].values
        ])
        
        # Calculate haversine distances
        self.distance_matrix = haversine_matrix(coords)
        
        print(f"  ✓ Distance matrix: {self.distance_matrix.shape}")
        print(f"    Mean distance: {self.distance_matrix[self.distance_matrix > 0].mean():.1f} km")
        print(f"    Max distance: {self.distance_matrix.max():.1f} km")
    
    def _print_summary(self):
        """Print summary of loaded data."""
        print("\n" + "=" * 60)
        print("DATA SUMMARY")
        print("=" * 60)
        
        print(f"\n📍 Stations: {len(self.stations)}")
        print(f"   Coordinate range:")
        print(f"     Latitude: [{self.stations['Latitude'].min():.2f}, "
              f"{self.stations['Latitude'].max():.2f}]")
        print(f"     Longitude: [{self.stations['Longitude'].min():.2f}, "
              f"{self.stations['Longitude'].max():.2f}]")
        print(f"   Population: {self.stations['Population'].sum():,.0f} total")
        
        for year, schedule in self.schedules.items():
            print(f"\n🚆 {year} Schedule:")
            print(f"   Records: {len(schedule):,}")
            print(f"   Unique trains: {schedule['Train'].nunique()}")
            print(f"   Unique stations used: {len(set(schedule['DepStat']) | set(schedule['ArrStat']))}")
            print(f"   Daily services: ~{len(schedule)}")
        
        print("\n" + "=" * 60)
    
    def get_station_by_id(self, station_id: int) -> Optional[pd.Series]:
        """
        Get station information by ID.
        
        Parameters
        ----------
        station_id : int
            Station ID (Leo column)
            
        Returns
        -------
        Series or None
            Station data if found
        """
        matches = self.stations[self.stations['Leo'] == station_id]
        if len(matches) > 0:
            return matches.iloc[0]
        return None
    
    def get_station_by_name(self, name: str, partial_match: bool = True) -> Optional[pd.Series]:
        """
        Get station information by name.
        
        Parameters
        ----------
        name : str
            Station name to search for
        partial_match : bool, optional
            Allow partial string matching (default: True)
            
        Returns
        -------
        Series or None
            Station data if found
        """
        if partial_match:
            matches = self.stations[
                self.stations['name'].str.contains(name, case=False, na=False)
            ]
        else:
            matches = self.stations[self.stations['name'].str.lower() == name.lower()]
        
        if len(matches) > 0:
            if len(matches) > 1:
                warnings.warn(f"Multiple stations match '{name}': {matches['name'].tolist()}")
            return matches.iloc[0]
        return None
    
    def get_distance(self, station1_id: int, station2_id: int) -> float:
        """
        Get distance between two stations.
        
        Parameters
        ----------
        station1_id : int
            First station ID
        station2_id : int
            Second station ID
            
        Returns
        -------
        float
            Distance in kilometers
        """
        if self.distance_matrix is None:
            raise ValueError("Distance matrix not calculated. Call load_all_data() first.")
        
        # Find indices
        idx1 = self.stations[self.stations['Leo'] == station1_id].index[0]
        idx2 = self.stations[self.stations['Leo'] == station2_id].index[0]
        
        return self.distance_matrix[idx1, idx2]


# Example usage
if __name__ == "__main__":
    print("Railway Data Loader Module")
    print("=" * 60)
    print("\nThis module handles all data loading operations.")
    print("\nUsage:")
    print("""
    from src.data import RailwayDataLoader
    from config import AnalysisConfig
    
    config = AnalysisConfig(mode='full')
    loader = RailwayDataLoader(config)
    
    if loader.load_all_data():
        # Access loaded data
        stations = loader.stations
        schedule_1990 = loader.schedules[1990]
        schedule_2017 = loader.schedules[2017]
        distances = loader.distance_matrix
        
        # Query stations
        madrid = loader.get_station_by_name('Madrid')
        barcelona = loader.get_station_by_name('Barcelona')
        distance = loader.get_distance(madrid['Leo'], barcelona['Leo'])
        print(f"Madrid to Barcelona: {distance:.1f} km")
    """)

