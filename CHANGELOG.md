# Changelog

## 0.1.0 — 2026-12-14

- Initial release: `ZoomSpec`, `build_filter`, and `build_command` API.
- `ffmpeg-safe-zoom` CLI with `--print-filter` and `--print-command`.
- Zoom-in and zoom-out via `scale` (`eval=frame`) + centered `crop`,
  avoiding the `zoompan` per-input-frame duration trap.
