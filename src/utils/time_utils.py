"""
Time Conversion Utilities
==========================

Functions for time conversions and temporal slot management.

Author: Railway Network Analysis Team
Date: 2025
"""

import numpy as np
from typing import Tuple, Union
from datetime import datetime, timedelta


def time_to_slot(hour: int, minute: int, slot_size: int = 5) -> int:
    """
    Convert time (hour, minute) to discrete slot index.
    
    Parameters
    ----------
    hour : int
        Hour of day (0-23)
    minute : int
        Minute of hour (0-59)
    slot_size : int, optional
        Duration of each slot in minutes (default: 5)
        
    Returns
    -------
    int
        Slot index (0 to slots_per_day-1)
        
    Examples
    --------
    >>> time_to_slot(0, 0, slot_size=5)  # Midnight
    0
    >>> time_to_slot(12, 30, slot_size=5)  # 12:30
    150
    >>> time_to_slot(23, 55, slot_size=5)  # 23:55
    287
    
    Notes
    -----
    With 5-minute slots, there are 288 slots per day (24*60/5 = 288).
    """
    if not (0 <= hour <= 23):
        raise ValueError(f"Hour must be in [0, 23], got {hour}")
    if not (0 <= minute <= 59):
        raise ValueError(f"Minute must be in [0, 59], got {minute}")
    
    total_minutes = hour * 60 + minute
    return total_minutes // slot_size


def slot_to_time(slot: int, slot_size: int = 5) -> Tuple[int, int]:
    """
    Convert slot index back to time (hour, minute).
    
    Parameters
    ----------
    slot : int
        Slot index (0 to slots_per_day-1)
    slot_size : int, optional
        Duration of each slot in minutes (default: 5)
        
    Returns
    -------
    hour : int
        Hour of day (0-23)
    minute : int
        Minute of hour (0-59)
        
    Examples
    --------
    >>> slot_to_time(0, slot_size=5)  # First slot
    (0, 0)
    >>> slot_to_time(150, slot_size=5)  # 12:30
    (12, 30)
    >>> slot_to_time(287, slot_size=5)  # Last slot
    (23, 55)
    """
    total_minutes = slot * slot_size
    hour = (total_minutes // 60) % 24
    minute = total_minutes % 60
    return hour, minute


def minutes_to_hhmm(minutes: Union[int, float]) -> str:
    """
    Convert minutes to HH:MM string format.
    
    Parameters
    ----------
    minutes : int or float
        Total minutes
        
    Returns
    -------
    str
        Time in "HH:MM" format
        
    Examples
    --------
    >>> minutes_to_hhmm(90)
    '01:30'
    >>> minutes_to_hhmm(750)
    '12:30'
    >>> minutes_to_hhmm(1439)
    '23:59'
    """
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    return f"{hours:02d}:{mins:02d}"


def hhmm_to_minutes(time_str: str) -> int:
    """
    Convert "HH:MM" string to total minutes.
    
    Parameters
    ----------
    time_str : str
        Time in "HH:MM" format
        
    Returns
    -------
    int
        Total minutes from midnight
        
    Examples
    --------
    >>> hhmm_to_minutes("01:30")
    90
    >>> hhmm_to_minutes("12:30")
    750
    >>> hhmm_to_minutes("23:59")
    1439
    """
    parts = time_str.split(':')
    if len(parts) != 2:
        raise ValueError(f"Invalid time format: {time_str}. Expected HH:MM")
    
    hours = int(parts[0])
    minutes = int(parts[1])
    
    return hours * 60 + minutes


def slot_to_hhmm(slot: int, slot_size: int = 5) -> str:
    """
    Convert slot index directly to HH:MM string.
    
    Parameters
    ----------
    slot : int
        Slot index
    slot_size : int, optional
        Duration of each slot in minutes
        
    Returns
    -------
    str
        Time in "HH:MM" format
        
    Examples
    --------
    >>> slot_to_hhmm(0, slot_size=5)
    '00:00'
    >>> slot_to_hhmm(150, slot_size=5)
    '12:30'
    >>> slot_to_hhmm(287, slot_size=5)
    '23:55'
    """
    hour, minute = slot_to_time(slot, slot_size)
    return f"{hour:02d}:{minute:02d}"


def circular_time_difference(slot1: int, slot2: int, slots_per_day: int = 288) -> int:
    """
    Calculate minimum time difference considering circular time.
    
    Since time is circular (after 23:59 comes 00:00), this calculates
    the shortest distance between two time slots considering wrap-around.
    
    Parameters
    ----------
    slot1 : int
        First time slot
    slot2 : int
        Second time slot
    slots_per_day : int, optional
        Total number of slots per day (default: 288 for 5-min slots)
        
    Returns
    -------
    int
        Minimum slot difference (can be negative)
        
    Examples
    --------
    >>> circular_time_difference(10, 20, slots_per_day=288)
    10
    >>> circular_time_difference(280, 10, slots_per_day=288)  # Near midnight
    18
    
    Notes
    -----
    This is useful for calculating waiting times that may wrap around midnight.
    """
    diff = (slot2 - slot1) % slots_per_day
    
    # Take shorter path around the circle
    if diff > slots_per_day // 2:
        diff = diff - slots_per_day
    
    return diff


def generate_time_slots(slot_size: int = 5) -> np.ndarray:
    """
    Generate array of all time slots for a day.
    
    Parameters
    ----------
    slot_size : int, optional
        Duration of each slot in minutes (default: 5)
        
    Returns
    -------
    ndarray
        Array of slot indices for the entire day
        
    Examples
    --------
    >>> slots = generate_time_slots(slot_size=60)  # Hourly
    >>> len(slots)
    24
    >>> slots = generate_time_slots(slot_size=5)  # 5-minute
    >>> len(slots)
    288
    """
    slots_per_day = (24 * 60) // slot_size
    return np.arange(slots_per_day)


def format_duration(minutes: Union[int, float]) -> str:
    """
    Format duration in human-readable format.
    
    Parameters
    ----------
    minutes : int or float
        Duration in minutes
        
    Returns
    -------
    str
        Formatted duration string
        
    Examples
    --------
    >>> format_duration(45)
    '45 min'
    >>> format_duration(90)
    '1h 30min'
    >>> format_duration(1500)
    '1 day 1h 0min'
    """
    if minutes < 60:
        return f"{int(minutes)} min"
    
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    
    if hours < 24:
        return f"{hours}h {mins}min"
    
    days = hours // 24
    remaining_hours = hours % 24
    
    return f"{days} day{'s' if days > 1 else ''} {remaining_hours}h {mins}min"


# Example usage
if __name__ == "__main__":
    print("Time Utilities Module")
    print("=" * 60)
    
    # Test conversions
    print("\n### Time Conversions ###")
    print(f"12:30 -> Slot: {time_to_slot(12, 30, slot_size=5)}")
    print(f"Slot 150 -> Time: {slot_to_time(150, slot_size=5)}")
    print(f"Slot 150 -> HH:MM: {slot_to_hhmm(150, slot_size=5)}")
    
    # Test circular difference
    print("\n### Circular Time Difference ###")
    print(f"Diff(10, 20): {circular_time_difference(10, 20)}")
    print(f"Diff(280, 10): {circular_time_difference(280, 10)}")  # Across midnight
    
    # Test duration formatting
    print("\n### Duration Formatting ###")
    print(f"90 minutes: {format_duration(90)}")
    print(f"1500 minutes: {format_duration(1500)}")

