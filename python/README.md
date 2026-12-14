# energypal (Python)

[![Lifecycle: experimental](https://img.shields.io/badge/lifecycle-experimental-orange.svg)](https://lifecycle.r-lib.org/articles/stages.html#experimental)

Python binding of the R package [energypal](https://github.com/optimal2050/energypal): colour palettes for energy data, specified as YAML hierarchies of energy carriers and technologies. The palettes include variants that approximate the conventions of the EIA, EPA, IPCC and Our World in Data, the PyPSA-Eur technology colours, two combined palettes that hold every entry in one tree, and continuous scales from the Global Wind Atlas and Global Solar Atlas maps. A matcher resolves the source labels of datasets to palette entries in several stages.

```python
import energypal as ep

ep.energypal("carriers")                          # named colours
ep.energypal_colors(["Coal", "nat gas", "Solar PV", "COAL2"], gradient=True)
ep.energypal_match(["Petroleum", "Nuclear Electric Power"], palette="eia")
ep.energypal_table("carriers", order="carbon_intensity")
ep.energypal("windatlas", n=7)                    # interpolated ramp
ep.energypal_gradient("#FFA500", n=4)
```

## Scope

The binding covers the following parts of the R package.

- Palette files: `energypal_spec()` with `extends`, `energypal_register()`, `energypal_info()` and palette families.
- Tables and colour vectors: `energypal_table()` and `energypal()`.
- Matching: `energypal_match()` and `energypal_colors()`.
- Orderings and gradients: `energypal_orders()`, `energypal_sort()` and `energypal_gradient()`. In R, `energypal_sort()` returns a factor; in Python it returns the distinct labels in order, for use as `hue_order`, `category_orders` or the categories of a `pandas.Categorical`.
- Custom palettes: `energypal_create()`, `energypal_write()`, `energypal_validate()` and `energypal_validate_families()`.
- Nested scale: `energypal_scale()`.
- Display: `energypal_show()` and `energypal_show_nested()`.
- The dataset `owid_energy_mix`.

The ggplot2 scales have no direct counterpart. `energypal_cmap()` and `energypal_binned()` provide matplotlib colormaps in their place.

## Plotting

The plotting functions require matplotlib (`pip install energypal[plot]`).

A discrete palette is a mapping from labels to colours, which plotting libraries accept directly, so no scale object is needed.

```python
import matplotlib.pyplot as plt
import energypal as ep

labels = ["Coal", "nat gas", "Solar PV", "Wind"]
colors = ep.energypal_colors(labels)              # one colour per label
by_label = colors.as_dict()                       # {label: colour}

fig, ax = plt.subplots()
ax.bar(labels, [40, 25, 20, 15], color=colors)
```

Other libraries accept `by_label`: seaborn as `palette=`, plotly express as `color_discrete_map=`, and altair as the `domain` and `range` of a `Scale`.

A continuous palette is a colormap, either smooth or binned.

```python
import numpy as np

speed = np.linspace(0, 14, 200).reshape(1, -1).repeat(20, axis=0)

cmap = ep.energypal_cmap("windatlas")             # R: scale_fill_energy_c()
fig, ax = plt.subplots()
ax.imshow(speed, cmap=cmap, aspect="auto")

cmap, norm = ep.energypal_binned("windatlas")     # R: scale_fill_energy_b()
fig, ax = plt.subplots()
im = ax.imshow(speed, cmap=cmap, norm=norm, aspect="auto")
fig.colorbar(im, ax=ax)
```

`energypal_binned()` draws one declared colour per declared bin for any data range, as in R. `energypal_cmap()` keeps the declared colour stops but interpolates between them in RGB, whereas ggplot2 interpolates in Lab, so intermediate colours differ slightly from an R figure.

`ep.energypal_show("carriers")` draws a palette and returns the matplotlib figure. Given several names, it draws aligned rows. With `layout="rows"`, each discrete palette is drawn on rows of its own, a swatch per entry with the label the palette gives it.

## Nested scale

`ep.energypal_scale("carriers")` returns the hierarchy of a palette (category, carrier and type) and its aliases as a `nestedscales.NestedScale` (`pip install energypal[nested]`).

## Conventions

The palettes are the files of the R package (`inst/extdata/palettes/`), and the wheel carries a copy. Each palette states its licence and attribution in its `meta:` block (see `NOTICE`).

Function and argument names match R. A named colour vector is a `NamedColors`: a list of hex codes, as plotting libraries accept, with `.names`, indexable by name. The R option `options(energypal.palette =)` corresponds to `energypal.options["energypal.palette"]`.

Colours are identical to those of R. OKLAB and HCL conversions use the constants, clamping and rounding of farver, and interpolation reproduces `grDevices::colorRampPalette()`.

## Provenance

The R package is the original implementation. This Python binding was translated from it with the AI coding assistant Claude Code, function by function, and is checked against results generated from the R sources (see Verification). Human review and contributions are welcome; issues and pull requests go to <https://github.com/optimal2050/energypal>.

## Verification

`specs/json/` holds test cases written by `tools/specs/make_json_goldens.R` from the R sources and the shipped palettes, and `specs/fixtures/` holds the additional palette files they use.

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[test]"
.venv/Scripts/python -m pytest -q
Rscript tools/specs/make_json_goldens.R      # from the repository root
```
