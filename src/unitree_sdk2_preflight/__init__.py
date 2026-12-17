"""Zero-dependency Unitree Go2 EDU & G1 EDU SDK2/ROS 2 CycloneDDS preflight checker."""

from .checker import (
    DEFAULT_DEMO_MANIFEST,
    PreflightFinding,
    PreflightReport,
    audit_preflight,
)

__all__ = [
    "DEFAULT_DEMO_MANIFEST",
    "PreflightFinding",
    "PreflightReport",
    "audit_preflight",
]
__version__ = "1.0.0"
