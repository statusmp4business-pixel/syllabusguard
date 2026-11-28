"""Explainable offline syllabus coverage analysis."""

from .engine import analyze
from .models import AnalysisRequest, Syllabus, Topic

__version__ = "0.1.0"
__all__ = ["AnalysisRequest", "Syllabus", "Topic", "analyze", "__version__"]
