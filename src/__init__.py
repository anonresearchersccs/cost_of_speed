"""
SOTA Enhancement Modules for Temporal Network Analysis
========================================================

This package provides publication-ready enhancements for temporal network analysis:

- validation: Paper claims verification and sensitivity analysis
- metrics: Explicit accessibility index calculation

Author: Auto-generated for SOTA roadmap
Version: 1.0
"""

__version__ = "1.0.0"

# Import key classes for convenient access
from .validation.claims_verification import PaperClaimsVerifier, ClaimVerification
from .validation.sensitivity_analysis import SensitivityAnalyzer, ParameterSpec
from .metrics.accessibility_index import AccessibilityIndexCalculator, IndexBaseline

__all__ = [
    'PaperClaimsVerifier',
    'ClaimVerification',
    'SensitivityAnalyzer',
    'ParameterSpec',
    'AccessibilityIndexCalculator',
    'IndexBaseline',
]

