"""
Validation Module
=================

Tools for verifying paper claims and testing sensitivity to parameters.
"""

from .claims_verification import PaperClaimsVerifier, ClaimVerification
from .sensitivity_analysis import SensitivityAnalyzer, ParameterSpec

__all__ = [
    'PaperClaimsVerifier',
    'ClaimVerification',
    'SensitivityAnalyzer',
    'ParameterSpec',
]

