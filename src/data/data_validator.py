"""
Data Validation Framework
==========================

Comprehensive validation to ensure data quality before analysis.

Author: Railway Network Analysis Team
Date: 2025
"""

import pandas as pd
import geopandas as gpd
from typing import List, Tuple
import warnings


class DataValidator:
    """
    Validates railway network data for analysis.
    
    Performs comprehensive checks on schedule and station data including:
    - Required columns presence
    - Data type validation
    - Value range checks
    - Consistency checks
    - Quality warnings
    
    Attributes
    ----------
    validation_log : list
        Log of all validation messages
    errors : list
        Critical errors that prevent analysis
    warnings : list
        Non-critical issues that should be reviewed
        
    Examples
    --------
    >>> validator = DataValidator()
    >>> is_valid = validator.validate_schedule_data(schedule_df, year=1990)
    >>> if not is_valid:
    ...     print(validator.get_validation_report())
    """
    
    def __init__(self):
        """Initialize validator."""
        self.validation_log: List[str] = []
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def validate_schedule_data(self, df: pd.DataFrame, year: int) -> bool:
        """
        Validate schedule DataFrame structure and content.
        
        Checks for:
        - Required columns: DepStat, ArrStat, DepHour, DepMin, ArrHour, ArrMin, Train
        - Valid data types (numeric for stations, integers for time)
        - Valid time ranges (hours 0-23, minutes 0-59)
        - No self-loops (except for maintenance)
        - Duplicate detection
        - Missing value detection
        
        Parameters
        ----------
        df : DataFrame
            Schedule data to validate
        year : int
            Year for logging purposes
            
        Returns
        -------
        bool
            True if validation passes (no errors)
            
        Examples
        --------
        >>> schedule_df = pd.DataFrame({
        ...     'DepStat': [1, 2, 3],
        ...     'ArrStat': [2, 3, 1],
        ...     'DepHour': [8, 10, 14],
        ...     'DepMin': [0, 30, 15],
        ...     'ArrHour': [9, 12, 15],
        ...     'ArrMin': [30, 0, 45],
        ...     'Train': ['T1', 'T2', 'T3']
        ... })
        >>> validator = DataValidator()
        >>> validator.validate_schedule_data(schedule_df, 1990)
        True
        """
        self._log(f"Validating {year} schedule data...")
        
        # Check required columns
        required_cols = ['DepStat', 'ArrStat', 'DepHour', 'DepMin', 
                         'ArrHour', 'ArrMin', 'Train']
        missing_cols = set(required_cols) - set(df.columns)
        
        if missing_cols:
            self._error(f"Missing required columns: {missing_cols}")
            return False
        
        # Check data types
        if not pd.api.types.is_numeric_dtype(df['DepStat']):
            self._error("DepStat must be numeric (station IDs)")
            return False
        
        if not pd.api.types.is_numeric_dtype(df['ArrStat']):
            self._error("ArrStat must be numeric (station IDs)")
            return False
        
        # Check time ranges
        if (df['DepHour'] < 0).any() or (df['DepHour'] > 23).any():
            self._error("DepHour out of range [0, 23]")
            return False
        
        if (df['DepMin'] < 0).any() or (df['DepMin'] > 59).any():
            self._error("DepMin out of range [0, 59]")
            return False
        
        if (df['ArrHour'] < 0).any() or (df['ArrHour'] > 47).any():  # Allow next day
            self._warning("ArrHour has unusual values - may indicate overnight travel")
        
        if (df['ArrMin'] < 0).any() or (df['ArrMin'] > 59).any():
            self._error("ArrMin out of range [0, 59]")
            return False
        
        # Check for self-loops
        self_loops = (df['DepStat'] == df['ArrStat']).sum()
        if self_loops > 0:
            self._warning(
                f"Found {self_loops} self-loop connections (same origin/destination). "
                "These will be filtered in preprocessing."
            )
        
        # Check for duplicates
        duplicate_cols = ['DepStat', 'ArrStat', 'DepHour', 'DepMin', 'Train']
        duplicates = df.duplicated(subset=duplicate_cols).sum()
        if duplicates > 0:
            self._warning(
                f"Found {duplicates} duplicate schedule entries. "
                "Consider removing duplicates."
            )
        
        # Missing values
        missing = df.isnull().sum()
        if missing.any():
            missing_info = missing[missing > 0]
            self._warning(f"Missing values found:\n{missing_info}")
        
        # Station ID ranges
        min_stat = min(df['DepStat'].min(), df['ArrStat'].min())
        max_stat = max(df['DepStat'].max(), df['ArrStat'].max())
        self._log(f"Station ID range: [{min_stat}, {max_stat}]")
        
        # Train types
        n_trains = df['Train'].nunique()
        self._log(f"Unique train services: {n_trains}")
        
        self._log(f"✓ {year} schedule validation complete: {len(df)} records")
        return len(self.errors) == 0
    
    def validate_stations_data(self, gdf: gpd.GeoDataFrame) -> bool:
        """
        Validate stations GeoDataFrame.
        
        Checks for:
        - Required columns: Leo (station ID), name, Latitude, Longitude, Population
        - Valid coordinate ranges (world: ±90 lat, ±180 lon)
        - Spain-specific coordinate ranges (for warnings)
        - Non-negative population
        - No duplicate station codes
        - Valid geometries
        
        Parameters
        ----------
        gdf : GeoDataFrame
            Stations data to validate
            
        Returns
        -------
        bool
            True if validation passes (no errors)
            
        Examples
        --------
        >>> stations_gdf = gpd.GeoDataFrame({
        ...     'Leo': [1, 2, 3],
        ...     'name': ['Madrid', 'Barcelona', 'Valencia'],
        ...     'Latitude': [40.4, 41.4, 39.5],
        ...     'Longitude': [-3.7, 2.2, -0.4],
        ...     'Population': [3200000, 1600000, 800000]
        ... })
        >>> validator = DataValidator()
        >>> validator.validate_stations_data(stations_gdf)
        True
        """
        self._log("Validating stations data...")
        
        # Check required columns
        required_cols = ['Leo', 'name', 'Latitude', 'Longitude', 'Population']
        missing_cols = set(required_cols) - set(gdf.columns)
        
        if missing_cols:
            self._error(f"Missing required columns: {missing_cols}")
            return False
        
        # Check coordinate ranges (world)
        if (gdf['Latitude'] < -90).any() or (gdf['Latitude'] > 90).any():
            self._error("Latitude out of valid range [-90, 90]")
            return False
        
        if (gdf['Longitude'] < -180).any() or (gdf['Longitude'] > 180).any():
            self._error("Longitude out of valid range [-180, 180]")
            return False
        
        # Check for Spain-specific coordinates (warnings only)
        spain_lat_range = (35, 44)
        spain_lon_range = (-10, 5)
        
        outside_lat = ((gdf['Latitude'] < spain_lat_range[0]) | 
                       (gdf['Latitude'] > spain_lat_range[1])).sum()
        if outside_lat > 0:
            self._warning(
                f"{outside_lat} stations have latitudes outside typical Spain range "
                f"{spain_lat_range}. Verify these are correct."
            )
        
        outside_lon = ((gdf['Longitude'] < spain_lon_range[0]) | 
                       (gdf['Longitude'] > spain_lon_range[1])).sum()
        if outside_lon > 0:
            self._warning(
                f"{outside_lon} stations have longitudes outside typical Spain range "
                f"{spain_lon_range}. Verify these are correct."
            )
        
        # Check population
        if (gdf['Population'] < 0).any():
            self._error("Negative population values found")
            return False
        
        zero_pop = (gdf['Population'] == 0).sum()
        if zero_pop > 0:
            self._warning(
                f"{zero_pop} stations have zero population. "
                "These may be small villages or data quality issues."
            )
        
        # Check for duplicate station codes
        if gdf['Leo'].duplicated().any():
            duplicates = gdf[gdf['Leo'].duplicated()]['name'].tolist()
            self._error(f"Duplicate station codes (Leo) found for: {duplicates}")
            return False
        
        # Check geometries if present
        if 'geometry' in gdf.columns:
            invalid_geom = gdf.geometry.isna().sum()
            if invalid_geom > 0:
                self._warning(f"{invalid_geom} stations have invalid geometries")
        
        # Summary statistics
        self._log(f"Population range: [{gdf['Population'].min():,.0f}, "
                 f"{gdf['Population'].max():,.0f}]")
        self._log(f"Mean population: {gdf['Population'].mean():,.0f}")
        
        self._log(f"✓ Stations validation complete: {len(gdf)} stations")
        return len(self.errors) == 0
    
    def validate_schedule_stations_consistency(self, 
                                               schedule_df: pd.DataFrame,
                                               stations_gdf: gpd.GeoDataFrame) -> bool:
        """
        Validate consistency between schedule and stations data.
        
        Checks that all stations referenced in schedule exist in stations data.
        
        Parameters
        ----------
        schedule_df : DataFrame
            Schedule data
        stations_gdf : GeoDataFrame
            Stations data
            
        Returns
        -------
        bool
            True if consistent
        """
        self._log("Validating schedule-stations consistency...")
        
        # Get unique station IDs from schedule
        schedule_stations = set(schedule_df['DepStat'].unique()) | \
                           set(schedule_df['ArrStat'].unique())
        
        # Get station IDs from stations data
        available_stations = set(stations_gdf['Leo'].unique())
        
        # Check for missing stations
        missing_stations = schedule_stations - available_stations
        
        if missing_stations:
            self._warning(
                f"{len(missing_stations)} stations in schedule not found in stations data: "
                f"{sorted(list(missing_stations))[:10]}..."
            )
        
        # Check for unused stations
        unused_stations = available_stations - schedule_stations
        if unused_stations:
            self._log(
                f"{len(unused_stations)} stations in data not used in schedule "
                "(may be closed or inactive)"
            )
        
        coverage = len(schedule_stations & available_stations) / len(schedule_stations) * 100
        self._log(f"Station coverage: {coverage:.1f}%")
        
        return True  # This is a warning-only check
    
    def _log(self, message: str):
        """Add message to validation log."""
        self.validation_log.append(message)
        print(f"  {message}")
    
    def _error(self, message: str):
        """Log critical error."""
        self.errors.append(message)
        print(f"  ✗ ERROR: {message}")
    
    def _warning(self, message: str):
        """Log warning."""
        self.warnings.append(message)
        print(f"  ⚠ WARNING: {message}")
    
    def get_validation_report(self) -> str:
        """
        Generate comprehensive validation report.
        
        Returns
        -------
        str
            Formatted validation report
            
        Examples
        --------
        >>> validator = DataValidator()
        >>> # ... perform validation ...
        >>> print(validator.get_validation_report())
        """
        report = "=" * 60 + "\n"
        report += "DATA VALIDATION REPORT\n"
        report += "=" * 60 + "\n\n"
        
        # Errors section
        report += f"❌ ERRORS: {len(self.errors)}\n"
        if self.errors:
            for i, error in enumerate(self.errors, 1):
                report += f"  {i}. {error}\n"
        else:
            report += "  None\n"
        
        # Warnings section
        report += f"\n⚠️  WARNINGS: {len(self.warnings)}\n"
        if self.warnings:
            for i, warning in enumerate(self.warnings, 1):
                report += f"  {i}. {warning}\n"
        else:
            report += "  None\n"
        
        # Summary
        report += "\n" + "=" * 60 + "\n"
        if self.errors:
            report += "STATUS: ❌ VALIDATION FAILED\n"
            report += "Action required: Fix errors before proceeding with analysis.\n"
        elif self.warnings:
            report += "STATUS: ⚠️  VALIDATION PASSED WITH WARNINGS\n"
            report += "Proceed with caution and review warnings.\n"
        else:
            report += "STATUS: ✅ VALIDATION PASSED\n"
            report += "Data quality checks successful.\n"
        
        report += "=" * 60
        return report
    
    def reset(self):
        """Reset validation state for reuse."""
        self.validation_log = []
        self.errors = []
        self.warnings = []


# Example usage
if __name__ == "__main__":
    print("Data Validation Framework")
    print("=" * 60)
    
    # Create sample data for testing
    schedule_df = pd.DataFrame({
        'DepStat': [1, 2, 3, 1],
        'ArrStat': [2, 3, 1, 3],
        'DepHour': [8, 10, 14, 16],
        'DepMin': [0, 30, 15, 45],
        'ArrHour': [9, 12, 15, 18],
        'ArrMin': [30, 0, 45, 30],
        'Train': ['T1', 'T2', 'T3', 'T4']
    })
    
    # Validate
    validator = DataValidator()
    is_valid = validator.validate_schedule_data(schedule_df, year=1990)
    
    print("\n" + validator.get_validation_report())

