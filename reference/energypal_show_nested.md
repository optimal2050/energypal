# Plot the hierarchy of energy palettes

Draws a discrete palette as a nested, vertical chart of its tree: one
column per level, as deep as the palette goes, and one row per leaf,
with each entry spanning the rows of the leaves beneath it. An entry
with nothing beneath it spans the columns to its right, so a branch
takes only the columns it has. The columns are headed by the level names
the palette declares (group, carrier and type where it declares none).
Each cell takes the colour of its entry; an entry the palette does not
colour is drawn white. Given several palette names, the palettes are
drawn side by side with rows of equal height.

## Usage

``` r
energypal_show_nested(
  palette = NULL,
  order = NULL,
  direction = 1,
  label_style = c("default", "id", "short", "long"),
  ncol = 1,
  link = NULL,
  adjust = NULL
)
```

## Arguments

- palette:

  Palette name, or a character vector of names drawn side by side.
  Defaults to the `energypal.palette` option, or `"carriers"`.

- order:

  Optional ordering, as in
  [`energypal_table()`](https://optimal2050.github.io/energypal/reference/energypal_table.md).
  `NULL` keeps the order of the palette file.

- direction:

  `1` (default) or `-1` to reverse the order.

- label_style:

  How to label entries: `"default"`, `"id"`, `"short"` or `"long"`.

- ncol:

  Number of columns each palette is drawn in (default `1`). With more
  than one, the chart is cut between groups into columns of about equal
  height, drawn side by side: a layout for a wide page. A group is never
  split, so a palette with few groups gives fewer columns.

- link:

  Name of a palette whose linked entries are drawn in a last column, or
  `NULL` (default) for none.

- adjust:

  Optional list with `chroma` and/or `lightness`, applied to the colours
  drawn by
  [`energypal_adjust()`](https://optimal2050.github.io/energypal/reference/energypal_adjust.md).
  `NULL` (default) uses the `energypal.adjust` option;
  [`list()`](https://rdrr.io/r/base/list.html) shows the palette as
  published.

## Value

Invisibly, a named list with one data frame per palette: the cells
drawn, with columns `frame`, `name`, `label`, `color`, `from` and `to`
(first and last row).

## Details

With `link`, a last column shows the entries of another palette that
each entry is linked to: for `"processes"`, the carrier a process runs
on; for `"carriers"`, the processes that run on a carrier. The link is
the property one of the two palettes declares as naming entries of the
other. An entry with more linked entries than leaves is given the rows
they need.

With `order`, the ordering is applied within each level: leaves are
ordered within their carrier, carriers within their group, and each
group follows its highest-ranked member, so families stay together.

## See also

[`energypal_show()`](https://optimal2050.github.io/energypal/reference/energypal_show.md)
for flat views,
[`energypal_scale()`](https://optimal2050.github.io/energypal/reference/energypal_scale.md)
for the nested scale.

## Examples

``` r
energypal_show_nested("costs")

energypal_show_nested("carriers", order = "carbon_intensity")

energypal_show_nested("processes", ncol = 2)
```
