# ffmpeg-safe-zoom

Render smooth zoom-in / zoom-out (Ken Burns) clips from a still image with
FFmpeg — without the `zoompan` duration trap.

## Why

FFmpeg's `zoompan` filter applies its `d` (duration) option to **every input
frame**. Combine it with `-loop 1` and a clip that should be 5 seconds can
come out hundreds of times longer, rendering for tens of minutes.

`ffmpeg-safe-zoom` builds the same visual effect from `scale` with
`eval=frame` plus a centered `crop`. The scale is evaluated once per output
frame, so duration, frame rate, and render time behave exactly as specified.

## Install

```bash
pip install .
```

Requires Python 3.10+ and `ffmpeg` on your PATH for rendering.
Printing filters/commands needs no FFmpeg.

## Usage

Render a 5-second vertical zoom-in clip:

```bash
ffmpeg-safe-zoom photo.jpg clip.mp4 --width 1080 --height 1920 \
  --duration 5 --fps 30 --zoom-start 1.0 --zoom-end 1.2
```

Zoom out instead:

```bash
ffmpeg-safe-zoom photo.jpg clip.mp4 --zoom-start 1.3 --zoom-end 1.0
```

Just print the filtergraph to use in your own FFmpeg pipeline:

```bash
ffmpeg-safe-zoom photo.jpg --print-filter --width 1080 --height 1920
```

Or print the full command:

```bash
ffmpeg-safe-zoom photo.jpg clip.mp4 --print-command
```

## Python API

```python
from ffmpeg_safe_zoom import ZoomSpec, build_filter, build_command

spec = ZoomSpec(width=1080, height=1920, duration=5, zoom_end=1.2)
print(build_filter(spec))
print(build_command(spec, "photo.jpg", "clip.mp4"))
```

## How it works

1. Scale/crop the input to cover the target frame.
2. Scale up over time: `scale=w='ceil(in_w*(z0+dz*t/duration)/2)*2':...:eval=frame`
   (even dimensions keep `yuv420p` encoders happy).
3. Center-crop back to the target size each frame.

Note: `crop` width/height expressions do not accept `t`, which is why the
time-varying part lives in `scale` and the crop stays fixed.

## Development

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
