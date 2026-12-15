# Plot energy palettes

Draws the colours of a palette. Given several palette names, it draws
them as aligned rows, one row per palette and one column per entry,
which shows how published colour schemes differ. With `layout = "rows"`,
each discrete palette is drawn on rows of its own instead: a swatch per
entry, with the label the palette gives it underneath.

## Usage

``` r
energypal_show(
  palette = NULL,
  n = NULL,
  file = NULL,
  label_style = c("default", "id", "short", "long"),
  include_groups = FALSE,
  include_subtypes = FALSE,
  show_hex = TRUE,
  layout = c("auto", "rows"),
  ncol = NULL,
  adjust = NULL
)
```

## Arguments

- palette:

  Palette name, or a character vector of names to compare. Defaults to
  the `energypal.palette` option, or `"carriers"`. Pass
  `energypal_info()$name` to draw every palette.

- n:

  Number of colours to show from each palette. `NULL` shows all.

- file:

  Path to a palette file, taking precedence over `palette`. Only
  meaningful for a single palette.

- label_style:

  How to label entries: `"default"`, `"id"`, `"short"` or `"long"`. See
  [`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md).

- include_groups, include_subtypes:

  Passed to
  [`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md);
  both `FALSE` by default, matching the plotting palette.

- show_hex:

  Logical; show the hex code alongside the name in the single-palette
  view (default `TRUE`).

- layout:

  `"auto"` (default) draws a vertical list for one palette and aligned
  rows for several. `"rows"` draws each discrete palette on rows of its
  own, labelled in its own words.

- ncol:

  With `layout = "rows"`, the number of swatches in a row; a palette
  with more entries continues on further rows. `NULL` (default) takes as
  many as fit at a readable width.

- adjust:

  Optional list with `chroma` and/or `lightness`, applied to the colours
  drawn by
  [`energypal_adjust()`](https://optimal2050.github.io/energypal/reference/energypal_adjust.md).
  `NULL` (default) uses the `energypal.adjust` option;
  [`list()`](https://rdrr.io/r/base/list.html) shows the palette as
  published.

## Value

Invisibly, the palette(s) drawn: a named colour vector for a single
palette, or a named list of them.

## See also

[`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md)
for the colours themselves,
[`energypal_info()`](https://optimal2050.github.io/energypal/reference/energypal_info.md)
for the list of palettes.

## Examples

``` r
energypal_show("carriers")


# Compare published schemes
energypal_show(c("carriers", "eia", "ipcc", "owid"))


# Published schemes one by one, each in its own words
energypal_show(c("eia", "ipcc", "owid"), layout = "rows")


# Everything the package ships
energypal_show(energypal_info()$name)
```
