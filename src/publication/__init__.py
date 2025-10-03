"""
Publication Module
==================

Tools for generating publication-ready materials.
"""

from .supplementary_generator import SupplementaryMaterialsGenerator
from .methods_section_generator import MethodsSectionGenerator

__all__ = [
    'SupplementaryMaterialsGenerator',
    'MethodsSectionGenerator',
]

