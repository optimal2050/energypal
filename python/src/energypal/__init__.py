"""energypal: energy-focused colour palettes for data visualisation.

Python binding of the R package of the same name. Palettes are the R
package's YAML files; function names and messages match R. Colours are
reproduced exactly: OKLAB and HCL follow farver, interpolation follows
grDevices::colorRampPalette(). The ggplot2 scales stay in R; matplotlib
colormaps and the palette display are in `energypal.plot`.
"""
from ._utils import EnergypalError, EnergypalWarning, options
from .adjust import energypal_adjust
from .gradient import energypal_gradient
from .mapping import MATCH_METHODS, energypal_colors, energypal_colours, energypal_match
from .nested import energypal_scale
from .order import COMPUTED_ORDERS, energypal_orders, energypal_sort
from .palettes import (
    energypal_create,
    energypal_info,
    energypal_register,
    energypal_spec,
    energypal_validate,
    energypal_validate_families,
    energypal_write,
)
from .plot import (
    energypal_binned,
    energypal_cmap,
    energypal_show,
    energypal_show_nested,
)
from .table import NamedColors, energypal, energypal_table

_DATASETS = ("owid_energy_mix",)


def __getattr__(name: str):
    if name in _DATASETS:
        from . import data

        return getattr(data, name)()
    raise AttributeError("module %r has no attribute %r" % (__name__, name))


__version__ = "0.1.1.dev0"

__all__ = [
    "COMPUTED_ORDERS", "MATCH_METHODS", "EnergypalError", "EnergypalWarning",
    "NamedColors", "energypal", "energypal_adjust", "energypal_binned", "energypal_cmap",
    "energypal_colors", "energypal_colours",
    "energypal_create", "energypal_gradient", "energypal_info", "energypal_match",
    "energypal_orders", "energypal_register", "energypal_scale", "energypal_show",
    "energypal_show_nested",
    "energypal_sort", "energypal_spec", "energypal_table",
    "energypal_validate", "energypal_validate_families", "energypal_write",
    "options", "owid_energy_mix",
]
