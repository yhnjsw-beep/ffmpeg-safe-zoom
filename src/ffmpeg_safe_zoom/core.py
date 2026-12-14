"""Build safe zoom filters for still images in FFmpeg.

FFmpeg's ``zoompan`` filter applies its ``d`` (duration) option to every
input frame. Combined with ``-loop 1`` that makes the output many times
longer than intended and renders extremely slowly. This module builds an
equivalent Ken Burns style zoom from ``scale`` (with ``eval=frame``) plus a
centered ``crop``, which evaluates once per output frame as expected.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ZoomSpec:
    """Parameters for a still-image zoom clip."""

    width: int = 1920
    height: int = 1080
    duration: float = 5.0
    fps: int = 30
    zoom_start: float = 1.0
    zoom_end: float = 1.2

    def validate(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
        if self.width % 2 or self.height % 2:
            raise ValueError("width and height must be even for yuv420p output")
        if self.duration <= 0:
            raise ValueError("duration must be positive")
        if self.fps <= 0:
            raise ValueError("fps must be positive")
        if self.zoom_start < 1.0 or self.zoom_end < 1.0:
            raise ValueError("zoom factors must be >= 1.0 (crop cannot exceed the frame)")


def _fmt(value: float) -> str:
    return f"{value:.6f}".rstrip("0").rstrip(".")


def build_filter(spec: ZoomSpec) -> str:
    """Return an FFmpeg video filtergraph string for ``spec``.

    The graph first scales/crops the input to cover the target frame, then
    scales it up over time and center-crops back to the target size, which
    produces a smooth zoom-in (zoom_end > zoom_start) or zoom-out.
    """
    spec.validate()
    delta = spec.zoom_end - spec.zoom_start
    zoom_expr = f"({_fmt(spec.zoom_start)}+{_fmt(delta)}*t/{_fmt(spec.duration)})"
    return ",".join(
        [
            f"scale={spec.width}:{spec.height}:force_original_aspect_ratio=increase",
            f"crop={spec.width}:{spec.height}",
            f"scale=w='ceil(in_w*{zoom_expr}/2)*2'"
            f":h='ceil(in_h*{zoom_expr}/2)*2':eval=frame",
            f"crop={spec.width}:{spec.height}"
            ":x='(in_w-out_w)/2':y='(in_h-out_h)/2'",
            f"fps={spec.fps}",
            "format=yuv420p",
        ]
    )


def build_command(spec: ZoomSpec, input_path: str, output_path: str) -> list[str]:
    """Return a full ffmpeg argv list rendering the zoom clip."""
    spec.validate()
    return [
        "ffmpeg",
        "-y",
        "-loop",
        "1",
        "-i",
        input_path,
        "-vf",
        build_filter(spec),
        "-t",
        _fmt(spec.duration),
        "-r",
        str(spec.fps),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        output_path,
    ]
