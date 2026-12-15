
<!-- README.md is generated from README.Rmd. Please edit that file -->

# energypal <a href="https://optimal2050.github.io/energypal/"><img src="man/figures/logo.png" align="right" height="139" alt="energypal website" /></a>

<!-- badges: start -->

[![R-CMD-check](https://github.com/optimal2050/energypal/actions/workflows/R-CMD-check.yaml/badge.svg)](https://github.com/optimal2050/energypal/actions/workflows/R-CMD-check.yaml)
[![pkgdown](https://github.com/optimal2050/energypal/actions/workflows/pkgdown.yaml/badge.svg)](https://github.com/optimal2050/energypal/actions/workflows/pkgdown.yaml)
[![Lifecycle:
experimental](https://img.shields.io/badge/lifecycle-experimental-orange.svg)](https://lifecycle.r-lib.org/articles/stages.html#experimental)
[![License: Apache
2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://www.apache.org/licenses/LICENSE-2.0)
<!-- badges: end -->

Documentation: <https://optimal2050.github.io/energypal/>

energypal provides colour palettes for energy data, following the
conventions of published reports, and a matcher that resolves the labels
of a dataset to palette entries. Each palette is a YAML file with its
colours, labels, aliases, orderings and provenance.

## Installation

``` r
# install.packages("pak")
pak::pak("optimal2050/energypal")
```

## Palettes

A discrete palette is a tree. `carriers` holds the energy carriers by
category, each with its types.

``` r
library(energypal)
energypal_show_nested("carriers", ncol = 1)
```

<img src="man/figures/README-carriers-1.png" alt="" width="100%" />

`processes` holds power generation, transformation and transmission, and
the sectors of final demand. A process has the colour of the carrier it
runs on. The two palettes are the sides of an energy balance: `carriers`
its columns, `processes` its rows.

``` r
energypal_show_nested("processes", ncol = 2)
```

<img src="man/figures/README-processes-1.png" alt="" width="100%" />

The palettes of published sources hold the colours and the labels of
each source.

``` r
energypal_show(c("eia", "epa_generation", "epa_ghg", "ipcc", "owid", "pypsa"),
               layout = "rows")
```

<img src="man/figures/README-sources-1.png" alt="" width="100%" />

Resource scales of the Global Wind Atlas and the Global Solar Atlas,
with their break points and units.

``` r
energypal_show(c("windatlas_speed", "solaratlas_ghi", "solaratlas_pvout"))
```

<img src="man/figures/README-ramps-1.png" alt="" width="100%" />

The `costs` palette holds the components of technology and system costs.

``` r
energypal_show_nested("costs")
```

<img src="man/figures/README-costs-1.png" alt="" width="100%" />

## Any label, one colour

Labels are resolved as the data writes them.

``` r
energypal_colors(c("Coal", "nat gas", "Solar PV", "COAL2", "onshore wind"))
#>         Coal      nat gas     Solar PV        COAL2 onshore wind 
#>    "#4A5560"    "#4682B4"    "#FFD700"    "#4A5560"    "#87CEEB"
```

## In a plot

``` r
library(ggplot2)
germany <- subset(owid_energy_mix, country == "Germany")
germany$source <- energypal_sort(germany$source, "firmness", direction = -1)

ggplot(germany, aes(year, generation_twh, fill = source)) +
  geom_area() +
  scale_fill_energy() +
  labs(x = NULL, y = "TWh", fill = NULL) +
  theme_minimal()
```

<img src="man/figures/README-plot-1.png" alt="" width="100%" />

`scale_fill_energy()` colours the labels of the data, and
`energypal_sort()` orders the stack. `palette = "owid"` draws the same
chart in the colours of Our World in Data.

## Roadmap

- More palettes.
- The structure and colours of an energy balance.

## Further reading

- [Get
  started](https://optimal2050.github.io/energypal/articles/energypal.html):
  matching labels and plotting with palettes.
- [The
  palettes](https://optimal2050.github.io/energypal/articles/palettes.html):
  every palette with its sources.
- [Cheat
  sheets](https://optimal2050.github.io/energypal/articles/cheatsheet-energypal.html):
  the functions on one page, and the palettes on two more.
- A Python binding with the same functions and palette files is in
  [python/](https://github.com/optimal2050/energypal/tree/main/python).

## Licence

The code is licensed under Apache 2.0. Palettes are content, and each
states its terms in `meta.license`; `inst/NOTICE` summarises them. A
palette named after a published source approximates its appearance for
compatibility and says so in its title. energypal is not affiliated
with, sponsored by, or endorsed by any of the organisations named.
