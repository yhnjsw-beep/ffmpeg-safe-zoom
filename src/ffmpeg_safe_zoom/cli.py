"""Command line interface for ffmpeg-safe-zoom."""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys

from .core import ZoomSpec, build_command, build_filter


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ffmpeg-safe-zoom",
        description=(
            "Render a smooth zoom-in/out clip from a still image with FFmpeg, "
            "without the zoompan duration trap."
        ),
    )
    parser.add_argument("input", help="input image path")
    parser.add_argument("output", nargs="?", help="output video path (omit with --print-filter)")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--duration", type=float, default=5.0, help="seconds (default 5)")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--zoom-start", type=float, default=1.0)
    parser.add_argument("--zoom-end", type=float, default=1.2)
    parser.add_argument(
        "--print-filter",
        action="store_true",
        help="print the filtergraph and exit without rendering",
    )
    parser.add_argument(
        "--print-command",
        action="store_true",
        help="print the full ffmpeg command and exit without rendering",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = make_parser().parse_args(argv)
    spec = ZoomSpec(
        width=args.width,
        height=args.height,
        duration=args.duration,
        fps=args.fps,
        zoom_start=args.zoom_start,
        zoom_end=args.zoom_end,
    )
    try:
        spec.validate()
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.print_filter:
        print(build_filter(spec))
        return 0
    if not args.output:
        print("error: output path is required unless --print-filter is used", file=sys.stderr)
        return 2

    command = build_command(spec, args.input, args.output)
    if args.print_command:
        print(shlex.join(command))
        return 0
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
