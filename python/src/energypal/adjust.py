"""Chroma and lightness adjustment of resolved colours (port of R/adjust.R).

The palette files are never changed: the adjustment is applied to the hex
codes after they are looked up. Chroma is scaled at fixed OKLAB lightness and
hue, and capped just inside the sRGB gamut rather than clipped.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ._colour import (
    _GAMUT_MARGIN,
    _gamut_scale,
    _hex,
    _in_gamut,
    _rgb,
    from_oklab,
    to_oklab,
)
from ._utils import _stop, options
from .table import NamedColors


def _check_adjust(adjust: Mapping[str, Any] | None) -> dict[str, float]:
    # an empty R list() arrives from JSON as []
    if adjust is None or (isinstance(adjust, (Mapping, list, tuple)) and not adjust):
        return {"chroma": 1, "lightness": 0}
    if not isinstance(adjust, Mapping) or not set(adjust) <= {"chroma", "lightness"}:
        _stop("`adjust` must be a list with elements `chroma` and/or `lightness`.")
    chroma = adjust.get("chroma", 1)
    lightness = adjust.get("lightness", 0)
    if isinstance(chroma, bool) or not isinstance(chroma, (int, float)) \
            or chroma != chroma or chroma < 0:
        _stop("`chroma` must be a single non-negative number.")
    if isinstance(lightness, bool) or not isinstance(lightness, (int, float)) \
            or lightness != lightness or abs(lightness) > 1:
        _stop("`lightness` must be a single number between -1 and 1.")
    return {"chroma": chroma, "lightness": lightness}


def _alpha(colour: str) -> str:
    """The alpha digits of #RRGGBBAA, or "" when opaque."""
    if colour.startswith("#") and len(colour) == 9 and colour[7:].upper() != "FF":
        return colour[7:].upper()
    return ""


def _adjust_one(colour: str, chroma: float, lightness: float) -> str:
    if chroma == 1 and lightness == 0:
        return _hex(_rgb(colour)) + _alpha(colour)
    L0, a0, b0 = to_oklab(colour)
    L = min(max(L0 + lightness, 0.0), 1.0)
    k = (chroma if _in_gamut(L, a0 * chroma, b0 * chroma)
         else _gamut_scale(L, a0, b0, chroma) * _GAMUT_MARGIN)
    # at its own lightness the input is in gamut, so a boost never mutes it
    if lightness == 0:
        k = max(k, min(chroma, 1))
    return from_oklab((L, a0 * k, b0 * k)) + _alpha(colour)


def energypal_adjust(color: str | Sequence[str | None] | Mapping[str, str],
                     chroma: float = 1, lightness: float = 0) -> list | NamedColors:
    """Scale the chroma and shift the OKLAB lightness of colours, hue fixed.

    A target chroma outside the sRGB gamut is reduced to just inside it at the
    same lightness and hue. `None` and "" are returned as they are; an alpha
    channel is kept.
    Named input (a mapping or `NamedColors`) gives `NamedColors`.
    """
    a = _check_adjust({"chroma": chroma, "lightness": lightness})
    names = None
    if isinstance(color, Mapping):
        names, color = list(color.keys()), list(color.values())
    elif isinstance(color, NamedColors):
        names, color = color.names, list(color)
    elif isinstance(color, str):
        color = [color]
    out = [c if c is None or c == "" else _adjust_one(c, a["chroma"], a["lightness"])
           for c in color]
    return out if names is None else NamedColors(out, names)


def _resolve_adjust(adjust: Mapping[str, Any] | None) -> dict[str, float]:
    """The `adjust` argument as passed, or the energypal.adjust option."""
    return _check_adjust(options.get("energypal.adjust") if adjust is None else adjust)


def _apply_adjust(cols: list[str], adjust: dict[str, float]) -> list[str]:
    if adjust["chroma"] == 1 and adjust["lightness"] == 0:
        return cols
    return energypal_adjust(cols, **adjust)
