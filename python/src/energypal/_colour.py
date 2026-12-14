"""Colour arithmetic reproducing R exactly: farver's OKLAB and HCL (polar
Luv) conversions with its constants, clamping and rounding, and
`grDevices::colorRampPalette()` with R's `seq.int()` and `approx()`.

farver uses its own linear-sRGB <-> LMS matrices rather than the published
OKLAB ones, so its results differ from other OKLAB implementations in the
fourth decimal; the constants below are farver 2.1's.
"""
from __future__ import annotations

import json
import math
from functools import cache
from importlib import resources

from ._utils import _stop


@cache
def _r_colours() -> dict[str, tuple[int, int, int]]:
    """R's named colours (`grDevices::colors()`), exported by tools/python_data.R."""
    d = json.loads(resources.files(__package__).joinpath(
        "data", "r_colours.json").read_text(encoding="utf-8"))
    return {k: tuple(v) for k, v in d.items()}


def _rgb(colour: str) -> tuple[int, int, int]:
    """8-bit sRGB of a hex code (#RRGGBB or #RRGGBBAA) or an R colour name."""
    if not isinstance(colour, str):
        _stop("Unknown colour name: %s" % colour)
    if colour.startswith("#") and len(colour) in (7, 9):
        try:
            return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))
        except ValueError:
            pass
    rgb = _r_colours().get(colour.lower().replace(" ", ""))
    if rgb is None:
        _stop("Unknown colour name: %s" % colour)
    return rgb


def _hex(rgb: tuple[int, int, int]) -> str:
    return "#%02X%02X%02X" % rgb


def _linear(c: int) -> float:
    c = c / 255.0
    return math.pow((c + 0.055) / 1.055, 2.4) if c > 0.04045 else c / 12.92


def _companded(c: float) -> float:
    c = (1.055 * math.pow(c, 1 / 2.4) - 0.055) if c > 0.0031308 else 12.92 * c
    return c * 255.0


def _byte(c: float) -> int:
    # farver's double2int: round half to even, then clamp to 0..255
    return min(255, max(0, round(c)))


def to_oklab(colour: str) -> tuple[float, float, float]:
    """farver::decode_colour(colour, to = "oklab")."""
    r, g, b = (_linear(c) for c in _rgb(colour))
    l = 0.4121656120 * r + 0.5362752080 * g + 0.0514575653 * b  # noqa: E741
    m = 0.2118591070 * r + 0.6807189584 * g + 0.1074065790 * b
    s = 0.0883097947 * r + 0.2818474174 * g + 0.6302613616 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))  # noqa: E741
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def from_oklab(lab: tuple[float, float, float]) -> str:
    """farver::encode_colour(lab, from = "oklab")."""
    L, A, B = lab
    L = min(max(L, 0.0), 1.0)
    l = L + 0.3963377774 * A + 0.2158037573 * B  # noqa: E741
    m = L - 0.1055613458 * A - 0.0638541728 * B
    s = L - 0.0894841775 * A - 1.2914855480 * B
    l, m, s = l * l * l, m * m * m, s * s * s  # noqa: E741
    r = 4.0767245293 * l - 3.3072168827 * m + 0.2307590544 * s
    g = -1.2681437731 * l + 2.6093323231 * m - 0.3411344290 * s
    b = -0.0041119885 * l - 0.7034763098 * m + 1.7068625689 * s
    return _hex((_byte(_companded(r)), _byte(_companded(g)), _byte(_companded(b))))


# share of the gamut limit kept when a target chroma falls outside it
_GAMUT_MARGIN = 0.995
_TOL = 1e-6


def _in_gamut(L: float, a: float, b: float) -> bool:
    """Unclipped OKLAB -> linear sRGB with farver's encoding constants."""
    l = L + 0.3963377774 * a + 0.2158037573 * b  # noqa: E741
    m = L - 0.1055613458 * a - 0.0638541728 * b
    s = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l * l * l, m * m * m, s * s * s  # noqa: E741
    r = 4.0767245293 * l - 3.3072168827 * m + 0.2307590544 * s
    g = -1.2681437731 * l + 2.6093323231 * m - 0.3411344290 * s
    bl = -0.0041119885 * l - 0.7034763098 * m + 1.7068625689 * s
    return all(-_TOL <= v <= 1 + _TOL for v in (r, g, bl))


def _gamut_scale(L: float, a: float, b: float, hi: float) -> float:
    """Largest factor in [0, hi] by which a and b can be scaled in gamut."""
    lo, hi = 0.0, float(hi)
    for _ in range(40):
        mid = (lo + hi) / 2
        if _in_gamut(L, a * mid, b * mid):
            lo = mid
        else:
            hi = mid
    return lo


def fit_gamut(lab: tuple[float, float, float]) -> tuple[float, float, float]:
    """An OKLAB colour brought inside sRGB by lowering chroma at fixed
    lightness and hue (R: .fit_gamut()); a colour inside is untouched."""
    L, a, b = lab
    if _in_gamut(L, a, b):
        return lab
    k = _gamut_scale(L, a, b, 1) * _GAMUT_MARGIN
    return (L, a * k, b * k)


# farver's D65 white, from its chromaticity coordinates
_WX = 100 / 0.32902 * 0.31271
_WY = 100.0
_WZ = 100 / 0.32902 * (1 - (0.31271 + 0.32902))


def to_hcl(colour: str) -> tuple[float, float, float]:
    """farver::decode_colour(colour, to = "hcl"): (h, c, l), polar CIE Luv."""
    r, g, b = (_linear(c) * 100.0 for c in _rgb(colour))
    x = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
    y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
    z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041
    yr = y / _WY
    temp = x + 15 * y + 3 * z
    tempr = _WX + 15 * _WY + 3 * _WZ
    L = 116 * math.pow(yr, 1 / 3) - 16 if yr > 216 / 24389 else 24389 / 27 * yr
    u = 52 * L * ((x / temp if temp > 1e-3 else 0) - _WX / tempr)
    v = 117 * L * ((y / temp if temp > 1e-3 else 0) - _WY / tempr)
    h = math.atan2(v, u) / math.pi * 180
    if h < 0:
        h += 360
    elif h >= 360:
        h -= 360
    return (h, math.sqrt(u * u + v * v), L)


def seq_int(start: float, stop: float, n: int) -> list[float]:
    """R's internal `seq.int(from, to, length.out = n)` (src/main/seq.c)."""
    if n <= 0:
        return []
    out = [start] + [0.0] * (n - 1)
    if n > 1:
        out[-1] = stop
    if n > 2:
        by = (stop - start) / (n - 1)
        for i in range(1, n - 1):
            out[i] = start + i * by
    return out


def seq_len_out(start: float, stop: float, n: int) -> list[float]:
    """R's `seq(from, to, length.out = n)` (seq.default) for doubles."""
    if n <= 2:
        return [start, stop][:n]
    if start == stop:
        return [start] * n
    n1 = n - 1
    by = (stop - start) / n1
    return [start, *(start + i * by for i in range(1, n1)), stop]


def _approx(x: list[float], y: list[float], v: float) -> float:
    """R's `approx()` (method "linear") at one point inside the range."""
    i, j = 0, len(x) - 1
    while i < j - 1:
        ij = (i + j) // 2
        if v < x[ij]:
            j = ij
        else:
            i = ij
    if v == x[j]:
        return y[j]
    if v == x[i]:
        return y[i]
    return y[i] + (y[j] - y[i]) * ((v - x[i]) / (x[j] - x[i]))


def colour_ramp(colours: list[str], n: int) -> list[str]:
    """`grDevices::colorRampPalette(colours)(n)`: linear in sRGB."""
    if isinstance(colours, str):
        colours = [colours]
    rgb = [[c / 255 for c in _rgb(col)] for col in colours]
    n = int(math.ceil(n))
    if len(rgb) == 1:
        xs, rgb = [0.0, 1.0], rgb * 2
    else:
        xs = seq_int(0.0, 1.0, len(rgb))
    out = []
    for v in seq_int(0.0, 1.0, n):
        chans = []
        for k in range(3):
            c = min(max(_approx(xs, [r[k] for r in rgb], v), 0.0), 1.0) * 255
            # rgb(maxColorValue = 255) coerces to integer: truncation
            chans.append(int(c))
        out.append(_hex(tuple(chans)))
    return out
