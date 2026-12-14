"""Internal utilities: conditions, R's scalar coercions, and the package
state (port of R/zzz.R)."""
from __future__ import annotations

import math
import re
import warnings
from typing import Any


class EnergypalError(ValueError):
    """An error raised by energypal; the message is R's."""


class EnergypalWarning(UserWarning):
    """A warning raised by energypal; the message is R's."""


def _stop(msg: str) -> None:
    raise EnergypalError(msg)


def _warn(msg: str) -> None:
    warnings.warn(msg, EnergypalWarning, stacklevel=3)


#: R's `options()` for this package: `energypal.palette` is the palette used
#: when none is named; `energypal.adjust` ({"chroma": .., "lightness": ..}) is
#: applied to the colours `energypal_colors()` resolves.
options: dict[str, Any] = {"energypal.palette": "carriers", "energypal.adjust": None}

# cached palette specifications and family indexes (R: .energypal_cache)
_CACHE: dict[Any, Any] = {}


def _cache_clear() -> None:
    """Clear every cached palette specification."""
    _CACHE.clear()


def _num(x: float) -> str:
    """R's `as.character()` of a number: 15 significant digits."""
    if isinstance(x, bool):
        return "TRUE" if x else "FALSE"
    if isinstance(x, int):
        return str(x)
    if math.isnan(x):
        return "NaN"
    if math.isinf(x):
        return "Inf" if x > 0 else "-Inf"
    if x == int(x) and abs(x) < 1e15:
        return str(int(x))
    return "%.15g" % x


def _chr1(x: Any) -> str | None:
    """R's `.chr1()`: the first element as a string, None (NA) when empty."""
    if isinstance(x, (list, tuple)):
        if not x:
            return None
        x = x[0]
    if x is None or isinstance(x, dict):
        return None
    if isinstance(x, (bool, int, float)):
        return _num(x)
    return str(x)


def _nz(x: str | None) -> bool:
    """R's `nzchar()`, which is TRUE for NA."""
    return x is None or x != ""


def _is_hex(x: Any) -> bool:
    return isinstance(x, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", x) is not None


def _collate(s: str) -> tuple:
    """A sort key approximating R's `sort()` in an English locale:
    case-insensitive first, lower case before upper on ties."""
    return (s.lower(), s.swapcase())


def _unique(x):
    return list(dict.fromkeys(x))


def _match_arg(value: Any, choices: tuple, arg: str) -> str:
    """R's `match.arg()`: exact, else a unique prefix."""
    if value is None:
        return choices[0]
    if isinstance(value, str):
        if value in choices:
            return value
        hits = [c for c in choices if value and c.startswith(value)]
        if len(hits) == 1:
            return hits[0]
    _stop("'arg' should be one of %s" % ", ".join("“%s”" % c for c in choices))
