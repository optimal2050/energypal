# Energy colour palette

Returns a named vector of colours from a palette, in the style of
[`RColorBrewer::brewer.pal()`](https://rdrr.io/pkg/RColorBrewer/man/ColorBrewer.html).
The first argument selects the palette by name;
[`energypal_info()`](https://optimal2050.github.io/energypal/reference/energypal_info.md)
lists what is available.

## Usage

``` r
energypal(
  palette = NULL,
  n = NULL,
  file = NULL,
  order = NULL,
  direction = 1,
  include_groups = FALSE,
  include_carriers = TRUE,
  include_subtypes = FALSE,
  label_style = c("id", "short", "long", "default"),
  drop_na_colors = TRUE,
  unique_names = TRUE,
  adjust = NULL
)
```

## Arguments

- palette:

  Name of a built-in or registered palette. Defaults to the
  `energypal.palette` option, or `"carriers"`.

- n:

  Number of colours to return. `NULL` (default) returns all of them;
  otherwise the first `n`, and it is an error to ask for more than the
  palette holds.

- file:

  Path to a palette file, taking precedence over `palette`.

- order:

  How to sequence the colours. `NULL` or `"spec"` keeps file order;
  otherwise the name of an ordering declared in the palette
  (`"carbon_intensity"`, `"dispatchability"`, `"merit_order"`,
  `"renewability"`, `"firmness"`), the name of a numeric property
  (sorted descending), one of the computed orderings `"alpha"`, `"hue"`,
  `"lightness"`, `"chroma"`, or an explicit character vector of entry
  names. See
  [`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md).

  **Presentation only.** Orderings, and the numeric properties behind
  them, exist to arrange legends and chart series. They are indicative
  values, not validated figures, and must not be used in calculations.

- direction:

  `1` (default) or `-1` to reverse the chosen order.

- include_groups:

  Logical; include aggregate group entries such as `FossilFuels`
  (default `FALSE`).

- include_carriers:

  Logical; include carrier or technology entries, the main level of the
  palette (default `TRUE`).

- include_subtypes:

  Logical; include subtype entries such as `Anthracite` (default
  `FALSE`).

- label_style:

  How to name the returned vector: `"id"` (canonical identifier, the
  default), `"short"`, `"long"`, or `"default"` (long if present, else
  short, else id).

- drop_na_colors:

  Logical; drop entries with no colour (default `TRUE`).

- unique_names:

  Logical; make the returned names unique by appending a numeric suffix
  to duplicates (default `TRUE`).

- adjust:

  Optional list with `chroma` and/or `lightness`, applied to the
  returned colours by
  [`energypal_adjust()`](https://optimal2050.github.io/energypal/reference/energypal_adjust.md).
  `NULL` (default) uses the `energypal.adjust` option;
  [`list()`](https://rdrr.io/r/base/list.html) turns it off. The palette
  file and
  [`energypal_table()`](https://optimal2050.github.io/energypal/reference/energypal_table.md)
  keep the original colours.

## Value

A named character vector of hex colours.

## Details

By default the result holds the main level of the palette only: the
carriers or processes, 16 of them for `"carriers"`. The aggregate groups
above them (`FossilFuels`, `Renewable`) and the subtypes below
(`Anthracite`, `Lignite`) are available through `include_groups` and
`include_subtypes`. They are excluded by default because a plotting
palette requires distinct colours, and adjacent subtypes are similar by
design.

Palettes are plain YAML files, so a project can supply its own via
`file =` or
[`energypal_register()`](https://optimal2050.github.io/energypal/reference/energypal_register.md)
and use it everywhere a built-in name works.

## See also

[`energypal_info()`](https://optimal2050.github.io/energypal/reference/energypal_info.md)
to list the available palettes,
[`energypal_table()`](https://optimal2050.github.io/energypal/reference/energypal_table.md)
for the underlying table, and
[`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
to map data labels to colours.

## Examples

``` r
# The default carrier palette: 18 colours, one per carrier
energypal()
#>         FossilCoal          FossilOil          FossilGas          Bioenergy 
#>          "#4A5560"          "#8B4513"          "#4682B4"          "#228B22" 
#>              Hydro               Wind              Solar         Geothermal 
#>          "#0080FF"          "#87CEEB"          "#FFD700"          "#A4243B" 
#>              Ocean    OtherRenewables            Nuclear        Electricity 
#>          "#006D8F"          "#32CD32"          "#FFA500"          "#1F4BA8" 
#>               Heat           Hydrogen HydrogenBasedFuels              Other 
#>          "#D62828"          "#00B5E2"          "#E0707F"          "#C0C0C0" 

# A published report's colours, same identifiers
energypal("ipcc")
#>           FossilCoal            FossilOil            FossilGas 
#>            "#2E2E2E"            "#8B4000"            "#1E90FF" 
#>            Bioenergy              Nuclear        FossilCoalCCS 
#>            "#006400"            "#FFD700"            "#4D4D4D" 
#>         FossilOilCCS         FossilGasCCS         BioenergyCCS 
#>            "#A05A2C"            "#4682B4"            "#228B22" 
#> NonBiomassRenewables 
#>            "#98FB98" 

# the first five colours
energypal("eia", n = 5)
#> FossilCoal  FossilOil  FossilGas  Bioenergy      Hydro 
#>  "#3C3C3C"  "#8B4513"  "#6495ED"  "#90EE90"  "#00CED1" 

# Readable names for legends
energypal("carriers", label_style = "long")
#> Coal and Coal Products   Oil and Oil Products            Natural Gas 
#>              "#4A5560"              "#8B4513"              "#4682B4" 
#>              Bioenergy                  Hydro                   Wind 
#>              "#228B22"              "#0080FF"              "#87CEEB" 
#>                  Solar             Geothermal           Ocean Energy 
#>              "#FFD700"              "#A4243B"              "#006D8F" 
#>       Other Renewables                Nuclear            Electricity 
#>              "#32CD32"              "#FFA500"              "#1F4BA8" 
#>                   Heat               Hydrogen   Hydrogen-based Fuels 
#>              "#D62828"              "#00B5E2"              "#E0707F" 
#>                  Other 
#>              "#C0C0C0" 

# The full hierarchy, groups and fuel subtypes included
length(energypal("carriers", include_groups = TRUE, include_subtypes = TRUE))
#> [1] 66

# More vivid, the palette itself unchanged
energypal("carriers", n = 4, adjust = list(chroma = 1.25))
#> Error in energypal("carriers", n = 4, adjust = list(chroma = 1.25)): unused argument (adjust = list(chroma = 1.25))

# What is available
energypal_info()$name
#>  [1] "carriers"         "costs"            "eia"              "epa_generation"  
#>  [5] "epa_ghg"          "ipcc"             "owid"             "processes"       
#>  [9] "pypsa"            "solaratlas_ghi"   "solaratlas_pvout" "windatlas_speed" 
```
