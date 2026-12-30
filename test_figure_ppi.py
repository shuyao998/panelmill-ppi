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


if __name__ == "__main__":
    unittest.main()

