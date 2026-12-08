
<!-- README.md is generated from README.Rmd. Please edit that file -->

# energypal <img src="man/figures/logo.png" align="right" height="139" alt="" />

<!-- badges: start -->

[![R-CMD-check](https://github.com/optimal2050/energypal/actions/workflows/R-CMD-check.yaml/badge.svg)](https://github.com/optimal2050/energypal/actions/workflows/R-CMD-check.yaml)
[![pkgdown](https://github.com/optimal2050/energypal/actions/workflows/pkgdown.yaml/badge.svg)](https://github.com/optimal2050/energypal/actions/workflows/pkgdown.yaml)
[![CRAN
status](https://www.r-pkg.org/badges/version/energypal)](https://CRAN.R-project.org/package=energypal)
[![Lifecycle:
experimental](https://img.shields.io/badge/lifecycle-experimental-orange.svg)](https://lifecycle.r-lib.org/articles/stages.html#experimental)
[![License: Apache
2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://www.apache.org/licenses/LICENSE-2.0)
<!-- badges: end -->

energypal provides colour palettes for energy data that follow the
conventions of published reports, together with a matcher that resolves
the source labels found in datasets to palette entries.

A palette is data, not code: a YAML file that holds colours, display
labels, aliases, orderings and provenance. A new palette is added as a
file, without changes to the R source.

## Installation

``` r
# install.packages("pak")
pak::pak("optimal2050/energypal")
```

``` r
library(energypal)
library(ggplot2)
library(dplyr)
```

## Palettes

The package ships fourteen palettes of two types.

``` r
info <- energypal_info()
info |> select(name, title, type, n, unit)
#>                name                                                title
#> 1          carriers                                      Energy carriers
#> 2             costs                                      Cost components
#> 3               eia            EIA Annual Energy Outlook (approximation)
#> 4    epa_generation               EPA Power Profiler generation fuel mix
#> 5           epa_ghg         EPA greenhouse gas inventory (approximation)
#> 6              ipcc         IPCC AR6 WGIII energy supply (approximation)
#> 7              owid         Our World in Data energy mix (approximation)
#> 8             pypsa                               PyPSA-Eur technologies
#> 9    solaratlas_ghi                               Global Solar Atlas GHI
#> 10 solaratlas_pvout                         Global Solar Atlas PV output
#> 11     technologies                      Energy technologies and sectors
#> 12  windatlas_speed    Global Wind Atlas mean wind speed (approximation)
#> 13  combined_shades Combined palette, children as shades of their parent
#>          type   n        unit
#> 1    discrete  93        <NA>
#> 2    discrete  24        <NA>
#> 3    discrete  12        <NA>
#> 4    discrete  13         MWh
#> 5    discrete  12 MMT CO2 eq.
#> 6    discrete  11        <NA>
#> 7    discrete  12        <NA>
#> 8    discrete  21        <NA>
#> 9  continuous  28   kWh/m2/yr
#> 10 continuous  24     kWh/kWp
#> 11   discrete  80        <NA>
#> 12 continuous  31         m/s
#> 13   discrete 184        <NA>
```

Discrete palettes name energy carriers, technologies and sectors, and in
one case cost components. Drawn together, the energy palettes align on
the canonical entry, which shows the entries each published source
colours and those it omits.

The `combined_shades` palette holds every entry of the other energy
palettes in one tree, with each fuel and technology nested beneath its
carrier. Its row therefore has no gaps.

``` r
discrete <- info |> filter(type == "discrete", name != "costs") |> pull(name)
discrete
#> [1] "carriers"        "eia"             "epa_generation"  "epa_ghg"        
#> [5] "ipcc"            "owid"            "pypsa"           "technologies"   
#> [9] "combined_shades"

energypal_show(discrete)
```

<img src="man/figures/README-gallery-1.png" alt="" width="100%" />

Continuous palettes are resource scales extracted from the poster maps
of the Global Solar Atlas and the Global Wind Atlas. Each declares its
break points and unit, so a binned scale requires no configuration.

``` r
continuous <- info |> filter(type == "continuous") |> pull(name)
continuous
#> [1] "solaratlas_ghi"   "solaratlas_pvout" "windatlas_speed"

energypal_show(continuous)
```

<img src="man/figures/README-ramps-1.png" alt="" width="100%" />

Every palette records the origin of its colours and the terms under
which they are used. A palette that approximates a published source
states this in its title.

## Label matching

Energy datasets differ in their naming. The same carrier appears as
`Natural Gas`, `nat gas` or `NG`, and plant-level data uses labels such
as `COAL1` and `CCGT_Pembroke`. energypal resolves the labels as they
appear in the data, in five stages, and stops at the first stage that
succeeds.

| stage | matches |
|----|----|
| `exact` | the label is an entry name |
| `canonical` | the label is an entry name once case, spacing, punctuation and digits are removed |
| `alias` | the label is a declared alias or a display label |
| `fuzzy` | the label is within a string distance of one of the above |
| `contains` | one of the above is at either end of the label, as in `Coal_Plant_2` |

`energypal_match()` reports the stage that resolved each label, which
helps to diagnose an unexpected colour.

``` r
energypal_match(c("Coal", "nat gas", "CCGT_Pembroke", "Flux Capacitor"))
#>         original    matched   color   method candidates
#> 1           Coal FossilCoal #2C2C2C    alias       <NA>
#> 2        nat gas  FossilGas #4682B4    alias       <NA>
#> 3  CCGT_Pembroke  FossilGas #4682B4 contains       <NA>
#> 4 Flux Capacitor       <NA>    <NA>     <NA>       <NA>
```

Aliases are declared in the palette file, not in package code, so a
custom palette can carry the vocabulary of a project. An unresolved
label receives a distinct fallback colour.

## Examples

### Discrete: a generation mix

`scale_fill_energy()` resolves the labels of the data, so neither
preprocessing nor a manual colour vector is required.

A palette holds more than colour. The `carriers` palette records an
indicative carbon intensity per fuel, which is used below to order the
countries by the carbon intensity of their mix.

``` r
latest <- owid_energy_mix |> filter(year == max(year))

carriers <- energypal_match(unique(latest$source), warn = FALSE) |>
  select(source = original, carrier = matched)

# One row per carrier with a value: a name can occur at two levels of the table.
intensity <- energypal_table("carriers") |>
  filter(!is.na(carbon_intensity)) |>
  distinct(carrier = name, carbon_intensity)

rank <- latest |>
  left_join(carriers, by = "source") |>
  left_join(intensity, by = "carrier") |>
  group_by(country) |>
  summarise(ci = weighted.mean(carbon_intensity, percentage, na.rm = TRUE)) |>
  arrange(desc(ci))

rank
#> # A tibble: 7 × 2
#>   country          ci
#>   <chr>         <dbl>
#> 1 India         640. 
#> 2 China         511. 
#> 3 Australia     482. 
#> 4 Germany       287. 
#> 5 United States 240. 
#> 6 Brazil         69.9
#> 7 France         34.9
```

``` r
d <- latest |>
  mutate(country = factor(country, levels = rank$country),
         source = energypal_sort(source, "carbon_intensity", direction = -1))

ggplot(d, aes(country, percentage, fill = source)) +
  geom_col() +
  scale_fill_energy() +
  labs(x = NULL, y = "% of generation") +
  theme_minimal() +
  theme(axis.text.x = element_text(angle = 45, hjust = 1))
```

<img src="man/figures/README-mix-1.png" alt="" width="100%" />

The share of coal declines from left to right. `energypal_sort()` orders
the sources by the same property and returns a factor, whose levels set
both the stack and the legend; with `direction = -1` the most
carbon-intensive source lies on the axis. The `order` argument of the
scale arranges the legend alone. Both are orderings, not emissions
estimates. The intensities are indicative medians intended for arranging
charts. Each carries a note to that effect, which `energypal_orders()`
returns and which is attached to the data as a column attribute.

Setting `palette = "owid"` or `palette = "epa_generation"` draws the
same chart in the colours of a published source. A source that does not
publish every series, such as `ipcc`, can be combined with
`backup_palette = "carriers"`, which colours the remaining series from
the default palette.

### Continuous: a resource map

The map shows the mean wind speed at 50 m over one month of
[MERRA-2](https://gmao.gsfc.nasa.gov/reanalysis/MERRA-2/) reanalysis on
the native 0.625° × 0.5° grid of 208,000 cells.

``` r
wind <- merra2sample::merra2_apr |>
  group_by(locid) |>
  summarise(wind = mean(W50M, na.rm = TRUE)) |>
  left_join(select(merra2ools::locid, locid, lon, lat), by = "locid")

ggplot(wind, aes(lon, lat, fill = wind)) +
  geom_raster() +
  scale_fill_energy_b(palette = "windatlas") +
  coord_quickmap(expand = FALSE) +
  labs(x = NULL, y = NULL, fill = "m/s") +
  theme_minimal(base_size = 10)
```

<img src="man/figures/README-resource-1.png" alt="" width="100%" />

`scale_fill_energy_b()` takes its breaks from the palette, which
declares 2.5 to 17 m/s in steps of half a metre per second. Speeds above
the highest break, as over the Southern Ocean, fall into the last bin.
`scale_fill_energy_c()` gives a smooth ramp over the same colour stops.

The data are from
[merra2sample](https://github.com/energyRt/merra2sample) and the grid
coordinates from [merra2ools](https://github.com/energyRt/merra2ools).
Neither package is required to use energypal.

## Shades within a carrier

Plant-level data repeats a carrier many times. With `gradient = TRUE`,
the units of one carrier receive distinct shades of its colour, so the
units are distinguishable and the fuel remains recognisable.

``` r
set.seed(42)
unit_group <- function(prefix, k, lo, hi) {
  data.frame(unit = sprintf("%s_%02d", prefix, seq_len(k)),
             mw = round(runif(k, lo, hi)))
}

fleet <- bind_rows(
  unit_group("Coal", 7, 400, 2000), unit_group("CCGT", 9, 300, 1400),
  unit_group("Hydro", 4, 100, 900), unit_group("Wind", 14, 50, 1300),
  unit_group("Solar", 8, 20, 400), unit_group("Nuclear", 3, 900, 3200)
)

# units of one fuel adjacent, largest first
fleet <- fleet |>
  left_join(energypal_match(fleet$unit, warn = FALSE) |>
              select(unit = original, carrier = matched),
            by = "unit") |>
  mutate(carrier = factor(carrier, levels = names(energypal()))) |>
  arrange(carrier, desc(mw)) |>
  mutate(unit = factor(unit, levels = unit))

# one axis label per fuel
clusters <- fleet |>
  group_by(carrier) |>
  summarise(at = unit[ceiling(n() / 2)], units = n(), .groups = "drop") |>
  left_join(energypal_table("carriers") |> distinct(carrier = name, label = label_short),
            by = "carrier")

ggplot(fleet, aes(unit, mw, fill = unit)) +
  geom_col() +
  scale_fill_energy(gradient = TRUE) +
  scale_x_discrete(breaks = clusters$at,
                   labels = sprintf("%s (%d)", clusters$label, clusters$units)) +
  labs(x = NULL, y = "MW") +
  theme_minimal(base_size = 10) +
  theme(panel.grid.major.x = element_blank(), legend.position = "none")
```

<img src="man/figures/README-variants-1.png" alt="" width="100%" />

The figure shows forty-five units of six fuels, each in a distinct
colour, with one axis label per fuel. The shades are computed in OKLAB
and spread symmetrically around the palette colour, so near-black coal
separates as clearly as bright yellow nuclear.

## Cost components

The `costs` palette colours the components of technology and system
costs: investment, fixed and variable operation and maintenance, fuel,
carbon, taxes and subsidies, trade, network and penalty terms. The
components of the cost of a plant share a family of blues, and fuel,
carbon and policy terms take hues of their own. The palette declares the
ordering `cost_structure`. Its aliases cover common wordings such as
capital cost, operating cost and carbon price; the variable names of a
particular model are declared as aliases in a palette of that model.

``` r
# illustrative levelised costs, USD/MWh
lcoe <- data.frame(
  technology = rep(c("Coal", "CCGT", "Onshore wind", "Solar PV"), each = 5),
  component = rep(c("Investment", "Fixed O&M", "Variable O&M", "Fuel", "Carbon"), 4),
  usd_mwh = c(40, 10, 4, 25, 30,  18, 5, 3, 40, 14,  35, 10, 0, 0, 0,  30, 7, 0, 0, 0)
)
lcoe$component <- energypal_sort(lcoe$component, "cost_structure", palette = "costs",
                                 direction = -1)

ggplot(lcoe, aes(technology, usd_mwh, fill = component)) +
  geom_col() +
  scale_fill_energy(palette = "costs", label_style = "short") +
  labs(x = NULL, y = "USD/MWh", fill = NULL) +
  theme_minimal()
```

<img src="man/figures/README-costs-1.png" alt="" width="100%" />

## Nested scale

`energypal_scale()` returns the hierarchy of a discrete palette, with
its aliases, as a `NestedScale` of the
[nestedscales](https://github.com/optimal2050/nestedscales) package. The
scale has three frames (group, carrier and fuel) and resolves labels at
any of them.

``` r
s <- energypal_scale("carriers")
nestedscales::scale_frames(s)
#> [1] "group"   "carrier" "fuel"
nestedscales::scale_members(s, "group")
#> [1] "FossilFuels" "Renewable"   "Nuclear"     "Electricity" "Heat"       
#> [6] "Synthetic"   "Storage"     "Other"
nestedscales::scale_match(s, c("nat gas", "Lignite", "PV"))
#>     label   frame    member method candidates
#> 1 nat gas carrier FossilGas  alias       <NA>
#> 2 Lignite    fuel   Lignite  exact       <NA>
#> 3      PV carrier     Solar  alias       <NA>
```

## Custom palettes

``` r
p <- energypal_create(c(Coal = "#4E4E4E", Gas = "#2E86AB"), name = "myproject")
f <- tempfile(fileext = ".yml")
energypal_write(p, f)
energypal_colors("Coal", file = f)
#>      Coal 
#> "#4E4E4E"
```

An entry starts as a bare colour and can be extended in the file with
labels and aliases, which the matcher then uses.

## Further reading

``` r
vignette("getting-started", package = "energypal")  # overview of the functions
vignette("palettes", package = "energypal")         # every palette, with sources
```

## Licence

The code is licensed under Apache 2.0.

Palettes are content, and each states its terms in `meta.license`. The
Global Wind Atlas and Global Solar Atlas scales and the Our World in
Data palette are CC BY and require a citation. The EIA and EPA palettes
follow US federal works in the public domain. The IPCC palette
approximates a published figure, which may be reproduced with
acknowledgement. The PyPSA-Eur colours are published under CC0. The
`carriers`, `technologies`, `costs` and `combined_shades` colours are
energypal’s own. `inst/NOTICE` summarises the terms, and
`vignette("palettes")` shows each palette with its provenance.

A palette named after a published source approximates the appearance of
that source for compatibility and is titled accordingly. energypal is
not affiliated with, sponsored by, or endorsed by any of the
organisations named.
