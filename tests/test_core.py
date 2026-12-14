import unittest

from ffmpeg_safe_zoom import ZoomSpec, build_command, build_filter


class BuildFilterTests(unittest.TestCase):
    def test_zoom_in_filter(self) -> None:
        graph = build_filter(ZoomSpec(width=1080, height=1920, duration=5, zoom_end=1.2))
        self.assertIn("scale=1080:1920:force_original_aspect_ratio=increase", graph)
        self.assertIn("eval=frame", graph)
        self.assertIn("(1+0.2*t/5)", graph)
        self.assertIn("crop=1080:1920", graph)
        self.assertNotIn("zoompan", graph)

    def test_zoom_out_filter(self) -> None:
        graph = build_filter(ZoomSpec(zoom_start=1.3, zoom_end=1.0))
        self.assertIn("(1.3+-0.3*t/5)", graph)

    def test_command_shape(self) -> None:
        command = build_command(ZoomSpec(duration=3), "in.jpg", "out.mp4")
        self.assertEqual(command[:5], ["ffmpeg", "-y", "-loop", "1", "-i"])
        self.assertIn("in.jpg", command)
        self.assertEqual(command[-1], "out.mp4")
        self.assertIn("3", command)

    def test_validation(self) -> None:
        with self.assertRaises(ValueError):
            build_filter(ZoomSpec(width=1919))
        with self.assertRaises(ValueError):
            build_filter(ZoomSpec(duration=0))
        with self.assertRaises(ValueError):
            build_filter(ZoomSpec(zoom_end=0.9))


if __name__ == "__main__":
    unittest.main()
