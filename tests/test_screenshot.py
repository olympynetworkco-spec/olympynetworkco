"""Tests for screenshot size validation and capture planning."""

from pathlib import Path
import tempfile
import unittest

from olympy.tools.screenshot import MIN_SCREENSHOT_BYTES, plan_screenshot, validate_screenshot


class ScreenshotTests(unittest.TestCase):
    def test_size_gate_and_png_dimensions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            small = Path(directory) / "small.png"
            small.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 24)
            self.assertFalse(validate_screenshot(small).passed)

            valid = Path(directory) / "valid.png"
            header = (
                b"\x89PNG\r\n\x1a\n"
                + b"\x00\x00\x00\x0dIHDR"
                + (640).to_bytes(4, "big")
                + (480).to_bytes(4, "big")
            )
            valid.write_bytes(header + b"\x00" * (MIN_SCREENSHOT_BYTES + 1 - len(header)))
            report = validate_screenshot(valid)
            self.assertTrue(report.passed)
            self.assertEqual((report.width, report.height), (640, 480))
            self.assertFalse(validate_screenshot(Path(directory) / "missing.png").passed)

    def test_capture_plan_and_engine_validation(self) -> None:
        plan = plan_screenshot("https://example.test", "chart.png")
        self.assertEqual(plan.engine, "playwright")
        self.assertIn("chart.png", plan.command)
        self.assertEqual(plan_screenshot("url", "out.png", "Obscura").engine, "obscura")
        with self.assertRaises(ValueError):
            plan_screenshot("url", "out.png", "browser")


if __name__ == "__main__":
    unittest.main()
