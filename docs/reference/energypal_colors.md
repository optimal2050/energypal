# Colours for a vector of data labels

Maps the source labels of a dataset to colours, resolving them against a
palette with
[`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md).
Labels that cannot be resolved receive `unmapped_color`.

## Usage

``` r
energypal_colors(
  sources,
  palette = NULL,
  file = NULL,
  method = "auto",
  unmapped_color = "#999999",
  case_sensitive = FALSE,
  max_distance = 0.4,
  warn = TRUE,
  gradient = FALSE,
  spread = 0.1,
  along = c("lightness", "chroma"),
  backup_palette = NULL,
  adjust = NULL
)

energypal_colours(
  sources,
  palette = NULL,
  file = NULL,
  method = "auto",
  unmapped_color = "#999999",
  case_sensitive = FALSE,
  max_distance = 0.4,
  warn = TRUE,
  gradient = FALSE,
  spread = 0.1,
  along = c("lightness", "chroma"),
  backup_palette = NULL,
  adjust = NULL
)
```

## Arguments

- sources:

  Character vector of labels from the data. Repeats are allowed; the
  result has one row per distinct label.

- palette:

  Name of a built-in or registered palette. Defaults to the
  `energypal.palette` option, or `"carriers"`.

- file:

  Path to a palette file, taking precedence over `palette`.

- method:

  Stages to apply, in order. `"auto"` (default) uses all of them;
  otherwise any of `"exact"`, `"canonical"`, `"alias"`, `"fuzzy"`,
  `"contains"`.

- unmapped_color:

  Colour for labels that no stage could resolve (default `"#999999"`).

- case_sensitive:

  Logical; if `TRUE` the exact stage respects case (default `FALSE`).
  Later stages are case-insensitive by construction. Where entry names
  differ only in case, a label written exactly as one of them matches
  that one either way.

- max_distance:

  Maximum normalised edit distance for the fuzzy stage, between 0 and 1
  (default `0.4`).

- warn:

  Logical; warn when a label matches entries of differing colours
  (default `TRUE`).

- gradient:

  Logical; when several labels resolve to the *same* carrier, spread
  them into distinct shades of that carrier's colour instead of drawing
  them identically (default `FALSE`). Grouping is by resolved carrier,
  not by colour, so two carriers with the same hex code stay separate.

- spread, along:

  Passed to
  [`energypal_gradient()`](https://optimal2050.github.io/energypal/reference/energypal_gradient.md)
  when `gradient = TRUE`.

- backup_palette:

  Optional character vector of palette names. A label that `palette`
  leaves without a colour, because it does not publish the entry or does
  not resolve the label, is matched against each of these in turn, and
  the first colour found is used. The exact, canonical and alias stages
  run across `palette` and every backup before the fuzzy and contains
  stages, so an alias in a backup wins over a near spelling in
  `palette`.

- adjust:

  Optional list with `chroma` and/or `lightness`, passed to
  [`energypal_adjust()`](https://optimal2050.github.io/energypal/reference/energypal_adjust.md)
  for the resolved colours, after any gradient. `unmapped_color` is left
  as given. `NULL` (default) uses the `energypal.adjust` option, so
  `options(energypal.adjust = list(chroma = 1.25))` applies one
  adjustment to every chart of a session;
  [`list()`](https://rdrr.io/r/base/list.html) turns it off for one
  call. The palette files are not changed.

## Value

A character vector of colours, the same length and order as `sources`,
named by the input labels.

## See also

[`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md)
to see how each label was resolved,
[`energypal_gradient()`](https://optimal2050.github.io/energypal/reference/energypal_gradient.md)
for the shading itself,
[`energypal_adjust()`](https://optimal2050.github.io/energypal/reference/energypal_adjust.md)
for chroma and lightness,
[`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md)
for the palette.

## Examples

``` r
energypal_colors(c("Coal", "Natural Gas", "Solar", "Wind"))
#>        Coal Natural Gas       Solar        Wind 
#>   "#4A5560"   "#4682B4"   "#FFD700"   "#87CEEB" 

# labels in other spellings resolve as well
energypal_colors(c("coal power", "nat gas", "solar pv", "COAL1"))
#> coal power    nat gas   solar pv      COAL1 
#>  "#4A5560"  "#4682B4"  "#FFD700"  "#4A5560" 

# a different published palette, same labels
energypal_colors(c("Coal", "Natural Gas"), palette = "ipcc")
#>        Coal Natural Gas 
#>   "#2E2E2E"   "#1E90FF" 

# several series per carrier: three coal shades, one solar
energypal_colors(c("COAL1", "COAL2", "COAL3", "SOLAR_NY"), gradient = TRUE)
#>     COAL1     COAL2     COAL3  SOLAR_NY 
#> "#303A45" "#4A5560" "#66717D" "#FFD700" 

# an unresolved label receives the fallback grey
energypal_colors(c("Coal", "Flux Capacitor"))
#>           Coal Flux Capacitor 
#>      "#4A5560"      "#999999" 

# wind and solar from the default palette, where the first publishes none
energypal_colors(c("Coal", "Wind", "Solar"), palette = "ipcc",
                 backup_palette = "carriers")
#>      Coal      Wind     Solar 
#> "#2E2E2E" "#87CEEB" "#FFD700" 

# more vivid colours, the palette itself unchanged
energypal_colors(c("Coal", "Natural Gas", "Wind"), adjust = list(chroma = 1.25))
#> Error in energypal_colors(c("Coal", "Natural Gas", "Wind"), adjust = list(chroma = 1.25)): unused argument (adjust = list(chroma = 1.25))
```
