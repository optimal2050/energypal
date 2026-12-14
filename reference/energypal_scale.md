# A palette's hierarchy as a nested scale

Returns the taxonomy of a discrete palette as a
[nestedscales::NestedScale](https://optimal2050.github.io/nestedscales/r/reference/NestedScale.html):
groups, the carriers within them, and the types (subtypes) within those.
The palette's aliases travel with it, so
[`nestedscales::scale_match()`](https://optimal2050.github.io/nestedscales/r/reference/scale_match.html)
recognises the same spellings
[`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md)
does, and data labelled at one level can be aggregated to another.

## Usage

``` r
energypal_scale(palette = NULL, file = NULL, frames = NULL)
```

## Arguments

- palette:

  Name of a built-in or registered palette. Defaults to the
  `energypal.palette` option, or `"carriers"`.

- file:

  Path to a palette file, taking precedence over `palette`.

- frames:

  Names for the three levels, coarsest first. `NULL` (default) takes the
  names the palette declares as `meta.levels` (`sector`, `process`,
  `variant` for the processes palette), and `group`, `carrier`, `type`
  where it declares none.

## Value

A `NestedScale` named after the palette, with the frames in `frames` and
the last of them as its leaf.

## Details

Every entry with nothing beneath it is a leaf. A carrier without
subtypes is its own leaf, and an entry outside any group has no code at
the group frame. A palette with no groups at all gives a scale without
that frame. Where a palette nests deeper than three levels, the carrier
of a leaf is the top entry of its branch below the group, and the
entries in between are not members of the scale.

The nestedscales package is needed, and is not installed with energypal.

## See also

[`energypal_table()`](https://optimal2050.github.io/energypal/reference/energypal_table.md)
for the same hierarchy as a data frame.

## Examples

``` r
s <- energypal_scale("carriers")
nestedscales::scale_members(s, "carrier")
#>  [1] "FossilCoal"         "FossilOil"          "FossilGas"         
#>  [4] "Bioenergy"          "Hydro"              "Wind"              
#>  [7] "Solar"              "Geothermal"         "Ocean"             
#> [10] "OtherRenewables"    "Nuclear"            "Electricity"       
#> [13] "Heat"               "Hydrogen"           "HydrogenBasedFuels"
#> [16] "Other"             

# the palette's aliases resolve labels to members
nestedscales::scale_match(s, c("nat gas", "Lignite", "PV"))
#>     label   frame    member method candidates
#> 1 nat gas carrier FossilGas  alias       <NA>
#> 2 Lignite    type   Lignite  exact       <NA>
#> 3      PV carrier     Solar  alias       <NA>
```
