"""Check source pixel budgets for scientific figures, without modifying images."""
import argparse
import csv
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path
import sys
import warnings

MM = Decimal("25.4")


def measure(px, width_mm, dpi, cols=1):
    """Check one panel in a grid whose net width excludes gaps and margins."""
    width = Decimal(str(width_mm))
    if px <= 0 or dpi <= 0 or cols <= 0 or not width.is_finite() or width <= 0:
        raise ValueError("width, pixels, columns and dpi must be positive")
    # Divide only once. A repeating per-column decimal can round an exact
    # pixel count slightly upward before the final ceiling.
    required = int((width * dpi / (MM * cols)).to_integral_value(rounding=ROUND_CEILING))
    ppi = (px * MM * cols / width).quantize(Decimal("0.01"), rounding=ROUND_FLOOR)
    limit = (px * MM / dpi).quantize(Decimal("0.01"), rounding=ROUND_FLOOR)
    return ppi, required, limit


def read_width(path):
    from PIL import Image
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(path) as img:
            if getattr(img, "n_frames", 1) != 1:
                raise ValueError("export a single frame or page first")
            orientation = img.getexif().get(274, 1)
            return img.height if orientation in (5, 6, 7, 8) else img.width


def safe_name(name):
    return "'" + name if name.lstrip().startswith(("=", "+", "-", "@")) else name


def millimetres(value):
    try:
        return Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("expected a number in millimetres") from None


def main(args=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="*", type=Path, help="local raster images")
    p.add_argument("--pixels", type=int, nargs="+", help="known pixel widths instead of files")
    p.add_argument("--width", required=True, type=millimetres, help="whole figure width (mm)")
    p.add_argument("--cols", type=int, default=1, help="number of equal-width columns")
    p.add_argument("--gap", type=millimetres, default=Decimal("0"), help="between columns (mm)")
    p.add_argument("--margin", type=millimetres, default=Decimal("0"), help="each outer margin (mm)")
    p.add_argument("--dpi", type=int, default=600, help="target pixels per inch")
    p.add_argument("--csv", action="store_true", help="write a report to standard output")
    opt = p.parse_args(args)
    if bool(opt.files) == bool(opt.pixels):
        p.error("choose either image files or --pixels")
    for n in (opt.width, opt.gap, opt.margin):
        if not n.is_finite() or n < 0 or n > 10000 or n.as_tuple().exponent < -8:
            p.error("use millimetres from 0 to 10000 with at most eight decimal places")
    if not 1 <= opt.cols <= 1000 or not 1 <= opt.dpi <= 100000:
        p.error("columns must be 1–1000 and dpi must be 1–100000")
    if opt.pixels and not all(0 < x <= 10**10 for x in opt.pixels):
        p.error("pixel counts must be positive and at most ten billion")
    available = opt.width - opt.margin * 2 - opt.gap * (opt.cols - 1)
    if available <= 0:
        p.error("gaps and margins consume the whole figure")
    width = available / opt.cols
    if opt.files:
        try:
            import PIL  # noqa: F401
        except ImportError:
            p.error("file mode requires Pillow (python -m pip install Pillow)")
    out = csv.writer(sys.stdout, lineterminator="\n")
    if opt.csv:
        out.writerow(["panel", "width_px", "width_mm", "effective_ppi", "target_dpi",
                      "required_px", "max_width_mm", "status"])
    else:
        print(f"Each panel: {width:.4f} mm at {opt.dpi} DPI")
    result = 0
    for i, item in enumerate(opt.files or opt.pixels, 1):
        name = item.name if opt.files else f"Panel {i}"
        try:
            px = read_width(item) if opt.files else item
            ppi, need, limit = measure(px, available, opt.dpi, opt.cols)
        except (OSError, ValueError, SyntaxError, TypeError, Warning, OverflowError) as exc:
            print(f"{name}: {exc}", file=sys.stderr)
            result = 2
            continue
        status = "OK" if px >= need else "LOW"
        result = max(result, int(px < need))
        if opt.csv:
            out.writerow([safe_name(name), px, f"{width:.6f}", ppi, opt.dpi, need, limit, status])
        else:
            print(f"{status:3}  {name}  {px}/{need} px  {ppi} PPI  max {limit} mm")
    return result


if __name__ == "__main__":
    sys.exit(main())

