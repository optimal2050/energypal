# The palettes

``` r

library(energypal)
library(ggplot2)
library(dplyr)
```

Every palette is a YAML file under `inst/extdata/palettes/` that holds
colours, labels, aliases and provenance. This article presents all of
them.

The sections below are generated from
[`energypal_info()`](https://optimal2050.github.io/energypal/reference/energypal_info.md),
so a palette added to the directory appears here without changes to this
file.

## Installed palettes

``` r

info <- energypal_info()

info |>
  select(name, title, type, n, unit) |>
  knitr::kable()
```

| name | title | type | n | unit |
|:---|:---|:---|---:|:---|
| carriers | Energy carriers | discrete | 66 | NA |
| costs | Cost components | discrete | 24 | NA |
| eia | EIA Annual Energy Outlook (approximation) | discrete | 12 | NA |
| epa_generation | EPA Power Profiler generation fuel mix | discrete | 13 | MWh |
| epa_ghg | EPA greenhouse gas inventory (approximation) | discrete | 12 | MMT CO2 eq. |
| ipcc | IPCC AR6 WGIII energy supply (approximation) | discrete | 11 | NA |
| owid | Our World in Data energy mix (approximation) | discrete | 12 | NA |
| processes | Energy processes | discrete | 115 | NA |
| pypsa | PyPSA-Eur technologies | discrete | 21 | NA |
| solaratlas_ghi | Global Solar Atlas GHI | continuous | 28 | kWh/m2/yr |
| solaratlas_pvout | Global Solar Atlas PV output | continuous | 24 | kWh/kWp |
| windatlas_speed | Global Wind Atlas mean wind speed (approximation) | continuous | 31 | m/s |

The two types are treated differently throughout the package.

``` r

discrete <- info |> filter(type == "discrete") |> pull(name)
continuous <- info |> filter(type == "continuous") |> pull(name)

discrete
#> [1] "carriers"       "costs"          "eia"            "epa_generation"
#> [5] "epa_ghg"        "ipcc"           "owid"           "processes"     
#> [9] "pypsa"
continuous
#> [1] "solaratlas_ghi"   "solaratlas_pvout" "windatlas_speed"
```

## Overview

The discrete palettes are shown in the sections below: each published
source on rows of its own, with its entries and labels, and `costs`,
`carriers` and `processes` as trees.

Several continuous palettes are drawn stacked, each with its range and
unit.

``` r

energypal_show(continuous)
```

![](palettes_files/figure-html/overview-continuous-1.png)

## Discrete palettes

A palette holds only the colours its source publishes. A palette of a
published report declares `extends: carriers`, which gives it the
taxonomy of `carriers` (names, labels, aliases, hierarchy and orderings)
but not its colours. A carrier that the source does not colour is
therefore reported as unpublished and does not take the default colour.

``` r

setdiff(names(energypal("carriers")), names(energypal("owid")))
#> [1] "Geothermal"         "Ocean"              "Electricity"       
#> [4] "Heat"               "Hydrogen"           "HydrogenBasedFuels"

# the source publishes no geothermal series
energypal_match("Geothermal", palette = "owid", warn = FALSE)
#>     original    matched color      method candidates
#> 1 Geothermal Geothermal  <NA> unpublished       <NA>

# the inherited aliases still resolve
energypal_colors("nat gas", palette = "owid", warn = FALSE)
#>   nat gas 
#> "#3399FF"
```

Each of these palettes is thus the set of its source, not a variant of
the default. With `layout = "rows"`,
[`energypal_show()`](https://optimal2050.github.io/energypal/reference/energypal_show.md)
draws each palette on rows of its own: a swatch per entry, with the
label the source uses underneath.

``` r

own <- c("carriers", "processes", "costs")
sources <- setdiff(discrete, own)
```

``` r

energypal_show(sources, layout = "rows")
```

![](palettes_files/figure-html/sources-rows-1.png)

``` r

# the title, source and licence of a palette, as a section
describe <- function(nm) {
  m <- energypal_spec(nm)$meta
  cat("\n### ", if (is.null(m$title)) nm else m$title, "  \n", sep = "")
  cat("`", nm, "`\n\n", sep = "")
  if (!is.null(m$source)) cat("**Source** ", m$source, "  \n", sep = "")
  if (!is.null(m$url))    cat("**URL** <", m$url, ">  \n", sep = "")
  if (!is.null(m$extends)) cat("**Extends** `", m$extends, "`  \n", sep = "")
  if (!is.null(m$license)) cat("\n> **Licence** ", m$license, "\n", sep = "")
  if (!is.null(m$attribution)) {
    cat("\n> **Attribution** ", m$attribution, "\n", sep = "")
  }
  cat("\n")
}
for (nm in sources) describe(nm)
```

### EIA Annual Energy Outlook (approximation)

`eia`

**Source** EIA Annual Energy Outlook 2023, Fig. ES-1 “Energy consumption
by source”  
**URL** <https://www.eia.gov/outlooks/aeo/>  
**Extends** `carriers`

> **Licence** Public domain. A work of the U.S. federal government, not
> subject to copyright protection in the United States (17 U.S.C. 105).
> Colours approximated by eye from published figures; the EIA and EPA
> publish no colour specification.

### EPA Power Profiler generation fuel mix

`epa_generation`

**Source** EPA Power Profiler, fuel mix chart (eGRID generation resource
mix)  
**URL** <https://www.epa.gov/egrid/power-profiler>  
**Extends** `carriers`

> **Licence** Public domain. A work of the U.S. federal government, not
> subject to copyright protection in the United States (17 U.S.C. 105).
> Colours taken from the colour scale of the Power Profiler fuel mix
> chart.

### EPA greenhouse gas inventory (approximation)

`epa_ghg`

**Source** EPA Inventory of U.S. Greenhouse Gas Emissions and Sinks, Ch.
2 “Trends in Greenhouse Gas Emissions”  
**URL**
<https://www.epa.gov/ghgemissions/inventory-us-greenhouse-gas-emissions-and-sinks-1990-2021>  
**Extends** `carriers`

> **Licence** Public domain. A work of the U.S. federal government, not
> subject to copyright protection in the United States (17 U.S.C. 105).
> Colours approximated by eye from published figures; the EPA publishes
> no colour specification.

### IPCC AR6 WGIII energy supply (approximation)

`ipcc`

**Source** IPCC AR6 WGIII, Chapter 3, Fig. 3.8 “Energy Supply in
Illustrative Pathways”  
**URL**
<https://www.ipcc.ch/report/ar6/wg3/downloads/report/IPCC_AR6_WGIII_Chapter03.pdf>  
**Extends** `carriers`

> **Licence** IPCC material may be reproduced with acknowledgement of
> the source. Colours approximated by eye from a published figure; the
> IPCC publishes no colour specification for energy carriers.

> **Attribution** Colours after IPCC, 2022: Climate Change 2022 -
> Mitigation of Climate Change. Contribution of Working Group III to the
> Sixth Assessment Report of the Intergovernmental Panel on Climate
> Change, Chapter 3, Figure 3.8. Approximated from the published figure;
> not an IPCC colour specification.

### Our World in Data energy mix (approximation)

`owid`

**Source** Our World in Data, “Energy Mix” interactive charts  
**URL** <https://ourworldindata.org/energy-mix>  
**Extends** `carriers`

> **Licence** CC BY 4.0
> (<https://creativecommons.org/licenses/by/4.0/>). Colours approximated
> by eye from published charts; OWID publishes no colour specification.

> **Attribution** Colours after Our World in Data, “Energy Mix”
> (<https://ourworldindata.org/energy-mix>), licensed CC BY 4.0.
> Approximated from published charts; not an official OWID
> specification.

### PyPSA-Eur technologies

`pypsa`

**Source** PyPSA-Eur `plotting.default.yaml` `tech_colors`  
**URL** <https://github.com/PyPSA/pypsa-eur>  
**Extends** `carriers`

> **Licence** Colours reproduced from PyPSA-Eur’s plotting configuration
> (config/plotting.default.yaml, published under CC0 1.0). The taxonomy
> is the PyPSA-Eur electricity-sector carrier vocabulary, extending the
> `carriers` taxonomy so generic labels stay recognised.

### Cost components

`costs`

**Source** energypal

> **Licence** Colours are energypal’s own. They are not reproduced from
> any published figure. The components follow the usual breakdown of
> levelised and total system costs.

``` r

energypal_show_nested("costs")
```

![](palettes_files/figure-html/costs-tree-1.png)

## Carriers and processes

Two palettes describe an energy system from its two sides: `carriers`
(fuels and energy carriers, by category) and `processes` (power
generation, transformation and transmission, and the sectors of final
demand, each with its processes). Colour is what links them. Each
process names the carrier it runs on and has its colour, so a chart by
fuel and a chart by process read the same hues. Together they are the
two sides of an energy balance: `carriers` its columns, `processes` its
rows.

``` r

energypal_table("processes") |>
  filter(!is.na(carrier), parent == "EnergyTransformation") |>
  select(name, carrier, color) |>
  head(8)
#>                  name    carrier   color
#> 1         OilRefining  FossilOil #7E3A01
#> 2 PetrochemicalPlants  FossilOil #985121
#> 3           CokeOvens FossilCoal #2B353F
#> 4       BlastFurnaces FossilCoal #3F4A55
#> 5    PatentFuelPlants FossilCoal #55606B
#> 6        Liquefaction FossilCoal #6B7783
#> 7            GasWorks  FossilGas #2E6A9B
#> 8       GasProcessing  FossilGas #4682B4
```

[`energypal_show_nested()`](https://optimal2050.github.io/energypal/reference/energypal_show_nested.md)
draws the tree of a discrete palette, one column per level; `ncol` cuts
it into columns between groups, and `link` adds a last column with the
linked entries of another palette.

### Energy carriers

`carriers`

**Source** IPCC 2006 Guidelines, IEA World Energy Balances, EIA fuel
categories  
**URL** <https://www.ipcc-nggip.iges.or.jp/public/2006gl/>

> **Licence** Colours are energypal’s own, following IEA World Energy
> Outlook conventions (dark grey coal, blue gas, orange solar, pale blue
> wind). They are not reproduced from any single published figure. The
> taxonomy follows the classifications cited per branch as
> `_taxonomy_source`.

``` r

energypal_show_nested("carriers", ncol = 2)
```

![](palettes_files/figure-html/carriers-tree-1.png)

### Energy processes

`processes`

**Source** IEA Energy Technology Perspectives, IPCC 2006 Guidelines
(Vol.2 Energy)  
**URL** <https://www.ipcc-nggip.iges.or.jp/public/2006gl/>

> **Licence** Colours are energypal’s own, derived from the `carriers`
> palette so that a process and the carrier it runs on read as the same
> family. They are not reproduced from any published figure. The
> transformation processes follow the rows of the IEA energy balances.

``` r

energypal_show_nested("processes", ncol = 2)
```

![](palettes_files/figure-html/processes-tree-1.png)

## Nested scale

[`energypal_scale()`](https://optimal2050.github.io/energypal/reference/energypal_scale.md)
returns the hierarchy of a discrete palette, with its aliases, as a
`NestedScale` of the nestedscales package. The scale has three frames,
named by the palette: category, carrier and type for `carriers`; sector,
process and variant for `processes`. In a palette with more than three
levels, the carrier of a leaf is the highest entry of its branch below
the group.

``` r

s <- energypal_scale("carriers")
nestedscales::scale_frames(s)
#> [1] "category" "carrier"  "type"
nestedscales::scale_members(s, "carrier")
#>  [1] "FossilCoal"         "FossilOil"          "FossilGas"         
#>  [4] "Bioenergy"          "Hydro"              "Wind"              
#>  [7] "Solar"              "Geothermal"         "Ocean"             
#> [10] "OtherRenewables"    "Nuclear"            "Electricity"       
#> [13] "Heat"               "Hydrogen"           "HydrogenBasedFuels"
#> [16] "Other"
nestedscales::scale_match(s, c("hydropower", "nat gas", "lignite"))
#>        label   frame    member method candidates
#> 1 hydropower carrier     Hydro  alias       <NA>
#> 2    nat gas carrier FossilGas  alias       <NA>
#> 3    lignite    type   Lignite  exact       <NA>
```

## Continuous palettes

A resource map requires a colour ramp, not a set of categories. A
continuous palette is an ordered list of colour stops that declares its
break points and unit, so a binned scale requires no configuration.

``` r

for (nm in continuous) {
  spec <- energypal_spec(nm)
  m <- spec$meta
  brk <- as.numeric(unlist(spec$breaks))

  cat("\n### ", if (is.null(m$title)) nm else m$title, "  \n", sep = "")
  cat("`", nm, "`: family `", m$family, "`, measure `", m$measure,
      "`, unit `", m$unit, "`  \n", sep = "")
  cat(length(energypal(nm)), " stops, ", length(brk), " breaks from ",
      min(brk), " to ", max(brk), "  \n", sep = "")
  if (!is.null(m$source)) cat("**Source** ", m$source, "  \n", sep = "")
  if (!is.null(m$license)) cat("\n> **Licence** ", m$license, "\n", sep = "")
  if (!is.null(m$attribution)) {
    cat("\n> **Attribution** ", m$attribution, "\n", sep = "")
  }
  cat("\n")

  energypal_show(nm)
  cat("\n\n")
}
```

### Global Solar Atlas GHI

`solaratlas_ghi`: family `solaratlas`, measure `ghi`, unit `kWh/m2/yr`  
28 stops, 27 breaks from 803 to 2702  
**Source** Global Solar Atlas 2.0 world GHI poster map
(World_GHI_poster-map_1500x800mm-300dpi)

> **Licence** CC BY 4.0
> (<https://creativecommons.org/licenses/by/4.0/>), with the mandatory
> WIPO/UNCITRAL dispute-resolution addition in the GSA terms of use

> **Attribution** \[Data/information/map\] obtained from the Global
> Solar Atlas 2.0, a free, web-based application developed and operated
> by the company Solargis s.r.o. on behalf of the World Bank Group,
> utilizing Solargis data, with funding provided by the Energy Sector
> Management Assistance Program (ESMAP). For additional information:
> <https://globalsolaratlas.info>

![](palettes_files/figure-html/continuous-1.png)

### Global Solar Atlas PV output

`solaratlas_pvout`: family `solaratlas`, measure `pvout`, unit
`kWh/kWp`  
24 stops, 23 breaks from 600 to 2400  
**Source** Global Solar Atlas 2.0 world PVOUT poster map
(World_PVOUT_poster-map_1500x800mm-300dpi)

> **Licence** CC BY 4.0
> (<https://creativecommons.org/licenses/by/4.0/>), with the mandatory
> WIPO/UNCITRAL dispute-resolution addition in the GSA terms of use

> **Attribution** \[Data/information/map\] obtained from the Global
> Solar Atlas 2.0, a free, web-based application developed and operated
> by the company Solargis s.r.o. on behalf of the World Bank Group,
> utilizing Solargis data, with funding provided by the Energy Sector
> Management Assistance Program (ESMAP). For additional information:
> <https://globalsolaratlas.info>

![](palettes_files/figure-html/continuous-2.png)

### Global Wind Atlas mean wind speed (approximation)

`windatlas_speed`: family `windatlas`, measure `speed`, unit `m/s`  
31 stops, 30 breaks from 2.5 to 17  
**Source** Approximation. Derived from an earlier version of the Global
Wind Atlas for the merra2ools package (c. 2020); values recovered by
sampling that package’s figure legend, the defining object
(palette.windatlas) having been lost. Atlas version unconfirmed and not
verified against GWA 3 or 4.

> **Licence** CC BY 4.0 IGO. Creative Commons ported the IGO variant at
> 3.0 only, so the operative deed text is CC BY 4.0
> (<https://creativecommons.org/licenses/by/4.0/>); the IGO qualifier
> and the mandatory, binding attribution addition are in the GWA terms
> of use at the url above

> **Attribution** \[Data/information/map\] obtained from the Global Wind
> Atlas, a free, web-based application developed, owned and operated by
> the Technical University of Denmark (DTU). The Global Wind Atlas
> versions 3 and 4 are released in partnership with the World Bank
> Group, utilizing data provided by Vortex, using funding provided by
> the Energy Sector Management Assistance Program (ESMAP). Cite The
> World Bank as the data provider and reference ESMAP as the source of
> funding.

![](palettes_files/figure-html/continuous-3.png)

An atlas publishes several quantities, each with its own colour scheme,
so each is a separate palette named `family_measure`. The palettes of a
family are not interchangeable. One member of each family is its
default, and the family name alone resolves to it.

``` r

identical(energypal("windatlas"), energypal("windatlas_speed"))
#> [1] TRUE
energypal_info(family = "windatlas") |> select(name, measure, default, unit)
#>              name measure default unit
#> 1 windatlas_speed   speed    TRUE  m/s
```

Several measures published by the atlases are not included: wind power
density, IEC capacity-factor classes, and solar DNI, DIF and GTI. No
verified colour source was available for them, and an approximation
would not meet the provenance requirement described below.

## Orderings

Order conveys information in energy charts, so a palette declares its
orderings explicitly.

``` r

energypal_orders("carriers") |>
  select(order, kind, n, source) |>
  knitr::kable()
```

| order | kind | n | source |
|:---|:---|---:|:---|
| carbon_intensity | declared | 9 | IPCC AR5 WGIII, Annex III, Table A.III.2 (lifecycle medians) |
| dispatchability | declared | 9 | IEA World Energy Outlook generation-stack conventions |
| merit_order | declared | 8 | Conventional dispatch-stack ordering; indicative only |
| renewability | declared | 10 | IEA / IRENA energy-mix chart conventions |
| firmness | declared | 9 | Conventional baseload / dispatchable / variable grouping; indicative only |
| spec | computed | 66 | NA |
| alpha | computed | 66 | NA |
| hue | computed | 66 | NA |
| lightness | computed | 66 | NA |
| chroma | computed | 66 | NA |

The figures below show the same data under three orderings, applied with
[`energypal_sort()`](https://optimal2050.github.io/energypal/reference/energypal_sort.md),
which sets the order of both the stack and the legend. The sequence
changes, and the colour of each carrier does not.

``` r

# countries by the carbon intensity of their mix, most intensive first:
# a presentation ordering, not an emissions estimate
latest <- owid_energy_mix |> filter(year == max(year))

# one row per carrier with a value: a name can occur at two levels of the table
intensity <- energypal_table("carriers") |>
  filter(!is.na(carbon_intensity)) |>
  distinct(carrier = name, carbon_intensity)

rank <- latest |>
  left_join(energypal_match(unique(latest$source), warn = FALSE) |>
              select(source = original, carrier = matched), by = "source") |>
  left_join(intensity, by = "carrier") |>
  group_by(country) |>
  summarise(ci = weighted.mean(carbon_intensity, percentage, na.rm = TRUE)) |>
  arrange(desc(ci))

d <- latest |> mutate(country = factor(country, levels = rank$country))
for (o in c("carbon_intensity", "merit_order", "renewability")) {
  print(
    ggplot(mutate(d, source = energypal_sort(source, o)),
           aes(country, percentage, fill = source)) +
      geom_col() +
      scale_fill_energy() +
      labs(title = o, x = NULL, y = "%") +
      theme_minimal() +
      theme(axis.text.x = element_text(angle = 45, hjust = 1))
  )
}
```

![](palettes_files/figure-html/ordering-demo-1.png)![](palettes_files/figure-html/ordering-demo-2.png)![](palettes_files/figure-html/ordering-demo-3.png)

An ordering declared for carriers also covers the subtypes beneath them.
An entry that the sequence does not name is placed with its nearest
named ancestor, so the entries of one fuel remain adjacent.

``` r

energypal_table("carriers", order = "carbon_intensity") |>
  select(name, type) |>
  head(10)
#>               name    type
#> 1       FossilCoal carrier
#> 2       Anthracite subtype
#> 3       Bituminous subtype
#> 4    SubBituminous subtype
#> 5          Lignite subtype
#> 6             Coke subtype
#> 7             Peat subtype
#> 8  OtherFossilCoal subtype
#> 9        FossilOil carrier
#> 10           Crude subtype
```

Orderings and the values behind them are for presentation only. They
arrange legends and chart series, are indicative, and must not be used
in calculations. Every declared ordering and numeric property carries a
note to that effect, which is attached to the data as an attribute.

``` r

tab <- energypal_table("carriers")
attr(tab$carbon_intensity, "note")
#> [1] "Presentation only - for ordering and shading. NOT a model input. These are indicative lifecycle medians across a wide reported range; use figures from your own scenario or inventory for any calculation.\n"
attr(tab$carbon_intensity, "source")
#> [1] "IPCC AR5 WGIII, Annex III, Table A.III.2 (lifecycle medians)"
```

## Shades within a carrier

Plant-level data repeats a carrier many times: a fleet has several coal
units and many wind farms.
[`energypal_gradient()`](https://optimal2050.github.io/energypal/reference/energypal_gradient.md)
spreads one palette colour into distinct shades, so the units are
distinguishable and the fuel remains recognisable.

``` r

base <- energypal("carriers", n = 10)
n_sh <- 5

op <- par(mai = c(0.2, 1.15, 0.4, 0.2))
plot.new()
plot.window(xlim = c(0.5, n_sh + 0.5), ylim = c(length(base) + 0.5, 0.5))
for (i in seq_along(base)) {
  sh <- energypal_gradient(base[[i]], n = n_sh)
  for (j in seq_len(n_sh)) {
    rect(j - 0.5, i - 0.42, j + 0.5, i + 0.42, col = sh[j], border = "white", lwd = 0.6)
  }
  mtext(names(base)[i], side = 2, at = i, las = 1, line = 0.3, cex = 0.75)
}
title(main = sprintf("%d shades of each carrier", n_sh), cex.main = 0.95)
```

![](palettes_files/figure-html/shades-1.png)

``` r

par(op)
```

The middle column is the palette colour. The gradient spreads
symmetrically around it in OKLAB, in both the darker and the lighter
direction, so a bright colour such as that of Solar still yields
distinct shades.

`energypal_colors(gradient = TRUE)` applies the gradient to data and
groups the labels by the carrier each resolves to.

``` r

energypal_colors(c("Coal_1", "Coal_2", "Coal_3", "Wind_N", "Wind_S", "Solar_1"),
                 gradient = TRUE, warn = FALSE)
#>    Coal_1    Coal_2    Coal_3    Wind_N    Wind_S   Solar_1 
#> "#303A45" "#4A5560" "#66717D" "#67AECA" "#A7EFFF" "#FFD700"
```

Grouping by the resolved carrier, not by colour, matters where two
entries have the same hex code. `FossilCoal` and `OtherFossilCoal` are
both `#2C2C2C`, and grouping by colour would merge them into one
gradient.

## One chart in four palettes

``` r

for (p in c("carriers", "eia", "ipcc", "owid")) {
  print(
    ggplot(d, aes(country, percentage, fill = source)) +
      geom_col() +
      scale_fill_energy(palette = p) +
      labs(title = p, x = NULL, y = "%") +
      theme_minimal() +
      theme(axis.text.x = element_text(angle = 45, hjust = 1))
  )
}
```

![](palettes_files/figure-html/comparison-1.png)![](palettes_files/figure-html/comparison-2.png)![](palettes_files/figure-html/comparison-3.png)![](palettes_files/figure-html/comparison-4.png)

## Adding a palette

A palette is one YAML file, placed in `inst/extdata/palettes/` or
anywhere on disk and passed as `file =`. No change to the code, to a
list of palettes or to the tests is required: the validation tests
iterate over the directory, so a new file is checked automatically.

``` yaml
meta:
  name: myreport
  title: "Colours for the 2026 report"
  source: "Figure 4.2"
  license: "Our own colours"   # required: how they were obtained
  extends: carriers            # optional: inherit labels and aliases
colors:
  FossilCoal: "#3A3A3A"        # only what this palette publishes
  FossilGas: "#5599CC"
```

`extends` applies each entry wherever its name occurs in the parent
palette, at any depth, and keeps the labels and aliases of that entry.
Only the two entries declared above receive a colour. A standalone
palette omits `extends`.

``` r

f <- tempfile(fileext = ".yml")
writeLines(c("meta:", "  name: myreport", "  license: Our own colours",
             "  extends: carriers",
             "colors:", '  FossilCoal: "#3A3A3A"'), f)

energypal_validate(energypal_spec(file = f))
energypal_colors(c("Coal", "coal power"), file = f)   # aliases inherited
#>       Coal coal power 
#>  "#3A3A3A"  "#3A3A3A"
energypal_colors("Solar", file = f, warn = FALSE)     # not declared here
#>     Solar 
#> "#999999"
```

### Provenance is required

[`energypal_validate()`](https://optimal2050.github.io/energypal/reference/energypal_validate.md)
rejects a palette that does not state the origin of its colours, and one
that declares a CC BY licence without the citation the licence requires.
The requirement ensures that every colour in the package can be traced
to its source.

Colours enter a palette in one of two ways, and `meta.license` states
which. They are either reproduced from a downloadable work published
under a licence that permits reproduction, as with the atlas poster
maps, or approximated by eye from a published figure where the source
publishes no colour specification. The second case is the more common,
and such palettes carry *(approximation)* in their title.

The requirement does not apply to custom palettes.
[`energypal_register()`](https://optimal2050.github.io/energypal/reference/energypal_register.md)
validates without it, and `energypal_validate(..., strict = FALSE)`
checks the structure alone.

``` r

mine <- energypal_create(c(Coal = "#FF0000", Solar = "#00FF00"), name = "mine")
energypal_validate(mine, strict = FALSE)
```
