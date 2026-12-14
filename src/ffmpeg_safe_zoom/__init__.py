"""Safe still-image zoom filter builder for FFmpeg."""

from .core import ZoomSpec, build_command, build_filter

__all__ = ["ZoomSpec", "build_command", "build_filter"]
__version__ = "0.1.0"
