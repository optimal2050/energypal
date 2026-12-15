# Energy colour scales for ggplot2

Colour the series of a plot from an energy palette. The discrete scale
resolves the labels of the data, such as `"Coal"`, `"nat gas"` and
`"COAL1"`, through
[`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md),
so no preprocessing is required. The `_c` and `_b` variants take a
continuous palette and give a smooth gradient or binned steps.

## Usage

``` r
scale_fill_energy(
  palette = NULL,
  file = NULL,
  order = NULL,
  direction = 1,
  label_style = c("asis", "id", "short", "long", "default"),
  unmapped_color = "#999999",
  gradient = FALSE,
  backup_palette = NULL,
  guide = "legend",
  adjust = NULL,
  ...
)

scale_colour_energy(
  palette = NULL,
  file = NULL,
  order = NULL,
  direction = 1,
  label_style = c("asis", "id", "short", "long", "default"),
  unmapped_color = "#999999",
  gradient = FALSE,
  backup_palette = NULL,
  guide = "legend",
  adjust = NULL,
  ...
)

scale_color_energy(
  palette = NULL,
  file = NULL,
  order = NULL,
  direction = 1,
  label_style = c("asis", "id", "short", "long", "default"),
  unmapped_color = "#999999",
  gradient = FALSE,
  backup_palette = NULL,
  guide = "legend",
  adjust = NULL,
  ...
)

scale_fill_energy_c(
  palette = "windatlas",
  file = NULL,
  direction = 1,
  na.value = "grey50",
  adjust = NULL,
  ...
)

scale_colour_energy_c(
  palette = "windatlas",
  file = NULL,
  direction = 1,
  na.value = "grey50",
  adjust = NULL,
  ...
)

scale_color_energy_c(
  palette = "windatlas",
  file = NULL,
  direction = 1,
  na.value = "grey50",
  adjust = NULL,
  ...
)

scale_fill_energy_b(
  palette = "windatlas",
  file = NULL,
  breaks = NULL,
  direction = 1,
  na.value = "grey50",
  adjust = NULL,
  ...
)

scale_colour_energy_b(
  palette = "windatlas",
  file = NULL,
  breaks = NULL,
  direction = 1,
  na.value = "grey50",
  adjust = NULL,
  ...
)

scale_color_energy_b(
  palette = "windatlas",
  file = NULL,
  breaks = NULL,
  direction = 1,
  na.value = "grey50",
  adjust = NULL,
  ...
)
```

## Arguments

- palette:

  Name of a built-in or registered palette. Defaults to the
  `energypal.palette` option, or `"carriers"`. The `_c()` and `_b()`
  variants need a continuous palette and default to `"windatlas"`.

- file:

  Path to a palette file, taking precedence over `palette`.

- order:

  Legend order. `NULL` keeps the data's own order; otherwise a declared
  ordering such as `"carbon_intensity"` or `"merit_order"`, a computed
  one such as `"alpha"`, or an explicit vector. See
  [`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md).
  The argument arranges the legend only: ggplot2 stacks series in the
  order of the factor levels, which
  [`energypal_sort()`](https://optimal2050.github.io/energypal/reference/energypal_sort.md)
  sets from the same orderings.

  Orderings are for presentation only: they arrange the legend and are
  not model inputs.

- direction:

  `1` (default) or `-1` to reverse the order.

- label_style:

  How to label the legend: `"asis"` (default) keeps the labels of the
  data; `"id"` shows the canonical identifier; `"short"`, `"long"` and
  `"default"` use the palette's display labels.

- unmapped_color:

  Colour for labels the palette cannot resolve (default `"#999999"`),
  which marks them as unmapped.

- gradient:

  Logical; shade labels that resolve to the same carrier into distinct
  tones of it (default `FALSE`). See
  [`energypal_gradient()`](https://optimal2050.github.io/energypal/reference/energypal_gradient.md).

- backup_palette:

  Optional character vector of palette names, consulted in turn for
  labels that `palette` leaves without a colour. See
  [`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md).
  With `order`, their labels follow those of `palette`, in the backup's
  ordering of the same name.

- guide, na.value, ...:

  Passed to the underlying ggplot2 scale.

- adjust:

  Optional list with `chroma` and/or `lightness`, applied to the scale's
  colours by
  [`energypal_adjust()`](https://optimal2050.github.io/energypal/reference/energypal_adjust.md):
  the resolved colours of the discrete scales, the stops of the `_c()`
  and `_b()` variants. `NULL` (default) uses the `energypal.adjust`
  option, read when the scale is made;
  [`list()`](https://rdrr.io/r/base/list.html) turns it off. See
  [`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md).

- breaks:

  For `_b()`, the bin boundaries. `NULL` (default) uses the palette's
  declared breaks.

## Value

A ggplot2 scale, to be added to a plot with `+`.

## Choosing a variant

- `scale_fill_energy()`:

  discrete data: carriers, processes, sectors.

- `scale_fill_energy_c()`:

  continuous data with a smooth ramp.

- `scale_fill_energy_b()`:

  continuous data in bins, using the palette's own break points unless
  `breaks` is given. Resource maps are conventionally drawn in this way.

Passing a continuous palette to the discrete scale, or the reverse, is
an error.

## See also

[`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md)
for the palette,
[`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
for the colours alone,
[`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md)
for the available orderings,
[`energypal_sort()`](https://optimal2050.github.io/energypal/reference/energypal_sort.md)
to order the data.

## Examples

``` r
if (requireNamespace("ggplot2", quietly = TRUE)) {
  library(ggplot2)
  d <- subset(owid_energy_mix, year == max(owid_energy_mix$year))

  # the data says "Coal", "Natural Gas", "Oil" - no preprocessing needed
  ggplot(d, aes(country, percentage, fill = source)) +
    geom_col() +
    scale_fill_energy()

  # a published colour scheme
  ggplot(d, aes(country, percentage, fill = source)) +
    geom_col() +
    scale_fill_energy(palette = "ipcc")

  # stack and legend in order of carbon intensity
  d$source <- energypal_sort(d$source, "carbon_intensity")
  ggplot(d, aes(country, percentage, fill = source)) +
    geom_col() +
    scale_fill_energy()
}
```
