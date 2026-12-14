"""Colour gradients for repeated carriers (port of R/gradient.R).

When several series map to one carrier (COAL1, COAL2, COAL_OLD) they would
all get one colour; this spreads them into shades of it in OKLAB,
symmetrically around the base colour, so there is always room in at least
one direction.
"""
from __future__ import annotations

import math

from ._colour import fit_gamut, from_oklab, seq_len_out, to_oklab
from ._utils import _match_arg, _stop

# Usable OKLAB lightness range; outside it 8-bit rounding folds shades together.
_L_LO = 0.04
_L_HI = 0.98
# Smallest lightness step that survives the round trip to an 8-bit hex.
_L_STEP = 0.015


def _fit_window(centre: float, width: float, lo: float, hi: float) -> tuple:
    """A window of `width` around `centre`, slid (never squashed) into [lo, hi]."""
    width = min(width, hi - lo)
    start, stop = centre - width / 2, centre + width / 2
    if start < lo:
        stop, start = stop + (lo - start), lo
    if stop > hi:
        start, stop = start - (stop - hi), hi
    return max(start, lo), min(stop, hi)


def _shift_lightness(lab: tuple, n: int, spread: float) -> list[str]:
    width = max(2 * spread, (n - 1) * _L_STEP)
    w = _fit_window(lab[0], width, _L_LO, _L_HI)
    return [from_oklab(fit_gamut((lv, lab[1], lab[2])))
            for lv in seq_len_out(w[0], w[1], n)]


def _shift_chroma(lab: tuple, n: int, spread: float) -> list[str]:
    # scale a and b together: saturation changes, hue stays
    return [from_oklab(fit_gamut((lab[0], lab[1] * f, lab[2] * f)))
            for f in seq_len_out(max(0.15, 1 - spread * 4), 1 + spread * 4, n)]


def energypal_gradient(color: str, n: int = 3, spread: float = 0.10,
                       along: str = "lightness") -> list[str]:
    """`n` shades of `color`, spread in OKLAB lightness (or chroma)."""
    along = _match_arg(along, ("lightness", "chroma"), "along")
    if not isinstance(color, str):
        _stop("`color` must be a single colour.")
    if isinstance(n, bool) or not isinstance(n, (int, float)) or n < 1:
        _stop("`n` must be a single positive number.")
    n = int(n)
    lab = to_oklab(color)
    if n == 1:
        return [from_oklab(lab)]
    # a grey has no chroma to vary
    if along == "chroma" and math.sqrt(lab[1] ** 2 + lab[2] ** 2) < 1e-4:
        along = "lightness"
    out = (_shift_lightness if along == "lightness" else _shift_chroma)(lab, n, spread)
    # chroma can run out of saturation: widen once, then fall back to lightness
    if len(set(out)) < len(out):
        out = _shift_chroma(lab, n, spread * 2)
    if len(set(out)) < len(out):
        out = _shift_lightness(lab, n, spread)
    return out


def _apply_gradient(cols: list[str], matched: list, spread: float,
                    along: str) -> list[str]:
    """Spread each group of labels sharing a matched entry into shades of its
    colour; grouping is by entry id, not by hex."""
    cols = list(cols)
    ids = list(dict.fromkeys(m for m in matched if m is not None))
    for i in ids:
        idx = [k for k, m in enumerate(matched) if m == i]
        if len(idx) < 2:
            continue
        for k, c in zip(idx, energypal_gradient(cols[idx[0]], n=len(idx),
                                                spread=spread, along=along),
                        strict=True):
            cols[k] = c
    return cols
