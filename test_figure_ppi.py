import contextlib
from decimal import Decimal as D
import io
import unittest
from figure_ppi import main, measure, safe_name


class Tests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(measure(1200, 50.8, 600), (D("600"), 1200, D("50.8")))

    def test_short(self):
        self.assertEqual(measure(768, 74.5, 600), (D("261.84"), 1760, D("32.51")))

    def test_quote(self):
        self.assertEqual(safe_name("=A.png"), "'=A.png")

    def test_grid(self):
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            rc = main("--width 160 --cols 2 --gap 3 --margin 4 --dpi 600 --csv --pixels 1800 768".split())
        self.assertEqual(rc, 1)
        self.assertIn("1760,32.51,LOW", text.getvalue())

    def test_invalid(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main("--width 10 --margin 5 --pixels 100".split())

    def test_repeating_panel_width(self):
        for width, need, rc in [("88.9", 350, 0), ("88.90000001", 351, 1)]:
            with self.subTest(width=width):
                text = io.StringIO()
                with contextlib.redirect_stdout(text):
                    result = main(["--pixels", "350", "--width", width, "--cols", "6", "--dpi", "600"])
                self.assertEqual(result, rc)
                self.assertIn(f"350/{need} px", text.getvalue())
                if not rc:
                    self.assertIn("600.00 PPI", text.getvalue())

    def test_invalid_millimetres(self):
        for flag in ("--width", "--gap", "--margin"):
            with self.subTest(flag=flag):
                err = io.StringIO()
                args = ["--pixels", "800", "--width", "abc" if flag == "--width" else "160"]
                if flag != "--width":
                    args.extend([flag, "abc"])
                with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as exc:
                    main(args)
                self.assertEqual(exc.exception.code, 2)
                self.assertIn(flag + ": expected a number in millimetres", err.getvalue())
                self.assertNotIn("Traceback", err.getvalue())


if __name__ == "__main__":
    unittest.main()

