# Order data labels by a palette ordering

Returns the labels of a dataset as a factor whose levels follow an
ordering of the palette. The labels are resolved with
[`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md),
so they may be written as in the data. A label that cannot be resolved,
or that the ordering does not reach, is placed last.

## Usage

``` r
energypal_sort(
  x,
  order,
  palette = NULL,
  file = NULL,
  direction = 1,
  backup_palette = NULL
)
```

## Arguments

- x:

  Character vector or factor of labels. For a factor, its levels are
  reordered and its values kept.

- order:

  A declared ordering such as `"carbon_intensity"`, a numeric property,
  a computed ordering, or a character vector of entry ids. See
  [`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md).

- palette:

  Name of a built-in or registered palette. Defaults to the
  `energypal.palette` option, or `"carriers"`.

- file:

  Path to a palette file, taking precedence over `palette`.

- direction:

  `1` (default) or `-1` to reverse the order.

- backup_palette:

  Optional character vector of palette names, for labels `palette`
  leaves without a colour (see
  [`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md)).
  Their labels follow those of `palette`, in the backup's ordering of
  the same name.

## Value

A factor of the same length as `x`, with one level per distinct label in
palette order.

## Details

ggplot2 stacks bars and areas in the order of the factor levels, and the
discrete scales keep that order when `order` is not given, so a factor
from this function arranges the stack and the legend alike. The `order`
argument of
[`scale_fill_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
arranges the legend only.

## Presentation only

Orderings arrange legends and chart series. They are not model inputs
and must not be used in calculations; see
[`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md).

## See also

[`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md),
[`scale_fill_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)

## Examples

``` r
energypal_sort(c("Wind", "Coal", "Natural Gas", "Solar", "Coal"),
               order = "carbon_intensity")
#> [1] Wind        Coal        Natural Gas Solar       Coal       
#> Levels: Coal Natural Gas Solar Wind

energypal_sort(c("Fuel", "Investment", "Fixed O&M"),
               order = "cost_structure", palette = "costs")
#> [1] Fuel       Investment Fixed O&M 
#> Levels: Investment Fixed O&M Fuel

# storage and trade are processes, stacked above the carriers
energypal_sort(c("Solar", "Imports", "Coal", "Battery"), "firmness",
               backup_palette = "processes", direction = -1)
#> [1] Solar   Imports Coal    Battery
#> Levels: Imports Battery Solar Coal
```
