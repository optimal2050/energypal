# Getting started with energypal

``` r

library(energypal)
library(ggplot2)
library(dplyr)
```

## Motivation

Energy datasets differ in their naming. The same carrier appears as
`Natural Gas`, `nat gas` or `NG`, and plant-level data uses labels such
as `COAL1` and `COAL2`. Published figures also colour carriers
inconsistently, which makes two charts of the same system difficult to
compare.

energypal keeps colours in YAML files together with their provenance,
and resolves the labels of a dataset to the entries of a palette.

``` r

d <- owid_energy_mix |> filter(year == max(year))
unique(d$source)
#> [1] "Bioenergy"   "Coal"        "Hydro"       "Natural Gas" "Nuclear"    
#> [6] "Oil"         "Solar"       "Wind"        "Other"

ggplot(d, aes(country, percentage, fill = source)) +
  geom_col() +
  scale_fill_energy() +
  theme_minimal() +
  theme(axis.text.x = element_text(angle = 45, hjust = 1))
```

![](energypal_files/figure-html/first-1.png)

The scale requires neither preprocessing nor a manual colour vector.

Seven mixes in arbitrary order are difficult to compare. A palette holds
more than colour: the `carriers` palette records an indicative carbon
intensity per fuel, which is used below to order the countries by the
carbon intensity of their mix.

``` r

carriers <- energypal_match(unique(d$source), warn = FALSE) |>
  select(source = original, carrier = matched)

# One row per carrier with a value: a name can occur at two levels of the table.
intensity <- energypal_table("carriers") |>
  filter(!is.na(carbon_intensity)) |>
  distinct(carrier = name, carbon_intensity)

rank <- d |>
  left_join(carriers, by = "source") |>
  left_join(intensity, by = "carrier") |>
  group_by(country) |>
  summarise(ci = weighted.mean(carbon_intensity, percentage, na.rm = TRUE)) |>
  arrange(desc(ci))

rank
#> # A tibble: 7 × 2
#>   country          ci
#>   <chr>         <dbl>
#> 1 India         636. 
#> 2 China         510. 
#> 3 Australia     483. 
#> 4 United States 347. 
#> 5 Germany       321. 
#> 6 Brazil         96.8
#> 7 France         50.5

d <- d |> mutate(country = factor(country, levels = rank$country))
```

Note that this is an ordering, not an emissions estimate. The
intensities are indicative lifecycle medians intended for arranging
charts (see the section on ordering). The remaining figures of this
article use the ordered `d`.

## Obtaining a palette

[`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md)
returns a named colour vector. By default it returns the main level of
the palette, which for `carriers` is the carriers themselves.

``` r

energypal()
#>         FossilCoal          FossilOil          FossilGas          Bioenergy 
#>          "#4A5560"          "#8B4513"          "#4682B4"          "#228B22" 
#>              Hydro               Wind              Solar         Geothermal 
#>          "#0080FF"          "#87CEEB"          "#FFD700"          "#A4243B" 
#>              Ocean    OtherRenewables            Nuclear        Electricity 
#>          "#006D8F"          "#32CD32"          "#FFA500"          "#1F4BA8" 
#>               Heat           Hydrogen HydrogenBasedFuels              Other 
#>          "#D62828"          "#00B5E2"          "#E0707F"          "#C0C0C0"
```

The argument `n` selects the first `n` colours, as in
[`RColorBrewer::brewer.pal()`](https://rdrr.io/pkg/RColorBrewer/man/ColorBrewer.html).

``` r

energypal("eia", n = 5)
#> FossilCoal  FossilOil  FossilGas  Bioenergy      Hydro 
#>  "#3C3C3C"  "#8B4513"  "#6495ED"  "#90EE90"  "#00CED1"
```

The aggregate groups above the carriers and the fuel subtypes below them
are excluded by default, because a plotting palette requires distinct
colours and adjacent subtypes are similar by design.

``` r

length(energypal("carriers"))
#> [1] 16
length(energypal("carriers", include_groups = TRUE, include_subtypes = TRUE))
#> [1] 66
```

The names of the vector are canonical identifiers or display labels.

``` r

energypal("carriers", n = 4, label_style = "long")
#> Coal and Coal Products   Oil and Oil Products            Natural Gas 
#>              "#4A5560"              "#8B4513"              "#4682B4" 
#>              Bioenergy 
#>              "#228B22"
```

## Available palettes

``` r

energypal_info() |> select(name, title, type, n)
#>                name                                             title
#> 1          carriers                                   Energy carriers
#> 2             costs                                   Cost components
#> 3               eia         EIA Annual Energy Outlook (approximation)
#> 4    epa_generation            EPA Power Profiler generation fuel mix
#> 5           epa_ghg      EPA greenhouse gas inventory (approximation)
#> 6              ipcc      IPCC AR6 WGIII energy supply (approximation)
#> 7              owid      Our World in Data energy mix (approximation)
#> 8         processes                                  Energy processes
#> 9             pypsa                            PyPSA-Eur technologies
#> 10   solaratlas_ghi                            Global Solar Atlas GHI
#> 11 solaratlas_pvout                      Global Solar Atlas PV output
#> 12  windatlas_speed Global Wind Atlas mean wind speed (approximation)
#>          type   n
#> 1    discrete  66
#> 2    discrete  24
#> 3    discrete  12
#> 4    discrete  13
#> 5    discrete  12
#> 6    discrete  11
#> 7    discrete  12
#> 8    discrete 115
#> 9    discrete  21
#> 10 continuous  28
#> 11 continuous  24
#> 12 continuous  31
```

[`energypal_show()`](https://optimal2050.github.io/energypal/reference/energypal_show.md)
draws a palette. Given several names, it draws an aligned comparison,
which shows how published colour schemes differ.

``` r

energypal_show(c("carriers", "eia", "ipcc", "owid"))
```

![](energypal_files/figure-html/show-1.png)

## Label matching

[`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
maps labels to colours.
[`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md)
reports how each label was resolved, which helps to diagnose an
unexpected colour.

``` r

energypal_match(c("Coal", "natural gas", "Solar PV", "COAL1", "Flux Capacitor"))
#>         original    matched   color method candidates
#> 1           Coal FossilCoal #4A5560  alias       <NA>
#> 2    natural gas  FossilGas #4682B4  alias       <NA>
#> 3       Solar PV      Solar #FFD700  alias       <NA>
#> 4          COAL1 FossilCoal #4A5560  alias       <NA>
#> 5 Flux Capacitor       <NA>    <NA>   <NA>       <NA>
```

The `method` column names the stage that resolved each label. The stages
are tried in turn, and the first that succeeds resolves the label.

| stage | matches |
|----|----|
| `exact` | the label is an entry name |
| `canonical` | the label is an entry name once case, spacing, punctuation and digits are removed |
| `alias` | the label is a declared alias or a display label |
| `fuzzy` | the label is within a string distance of one of the above |
| `contains` | one of the above is at either end of the label, as in `Coal_Plant_2` |

An unresolved label receives a grey fallback colour.

A palette of a published source colours only the series that source
publishes. The IPCC figure, for example, has no separate wind or solar
series. `backup_palette` names palettes to consult, in turn, for the
labels the first one leaves without a colour, and the `palette` column
reports where each colour came from.

``` r

energypal_match(c("Coal", "Wind", "Solar"), palette = "ipcc",
                backup_palette = "carriers")
#>   original    matched   color method candidates  palette
#> 1     Coal FossilCoal #2E2E2E  alias       <NA>     ipcc
#> 2     Wind       Wind #87CEEB  exact       <NA> carriers
#> 3    Solar      Solar #FFD700  exact       <NA> carriers
```

Aliases are declared in the palette file, not in package code, so a
custom palette can carry the vocabulary of a project (see the section on
custom palettes).

## Ordering

The order of a legend and of a stack conveys information in energy
charts. A palette declares orderings by name.

``` r

energypal_orders("carriers") |> select(order, kind, n)
#>               order     kind  n
#> 1  carbon_intensity declared  9
#> 2   dispatchability declared  9
#> 3       merit_order declared  8
#> 4      renewability declared 10
#> 5          firmness declared  9
#> 6              spec computed 66
#> 7             alpha computed 66
#> 8               hue computed 66
#> 9         lightness computed 66
#> 10           chroma computed 66
```

[`energypal_sort()`](https://optimal2050.github.io/energypal/reference/energypal_sort.md)
returns the labels as a factor whose levels follow an ordering. ggplot2
stacks the series in the order of the levels, and the scale keeps that
order in the legend.

``` r

for (o in c("carbon_intensity", "merit_order")) {
  print(
    ggplot(mutate(d, source = energypal_sort(source, o)),
           aes(country, percentage, fill = source)) +
      geom_col() +
      scale_fill_energy() +
      labs(title = o) +
      theme_minimal() +
      theme(axis.text.x = element_text(angle = 45, hjust = 1))
  )
}
```

![](energypal_files/figure-html/ordered-1.png)![](energypal_files/figure-html/ordered-2.png)

The sequence changes, and the colour of each carrier does not.

Orderings are for presentation only. They arrange legends and chart
series, are indicative, and must not be used in calculations. Every
declared ordering carries a note to that effect, which
[`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md)
returns.

``` r

cat(energypal_orders("carriers")$note[1])
#> Presentation only. Orders chart series and legends; NOT a model input and not to be used in calculations. Lifecycle medians vary widely with fuel quality, plant vintage, capacity factor and system boundary.
```

The `order` argument of
[`scale_fill_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
accepts the same orderings but arranges the legend only, not the stack.

## Continuous and binned scales

A resource map requires a colour ramp, not a set of categories. Such
palettes have `type = "continuous"` and declare their break points.

``` r

grid <- expand.grid(x = 1:60, y = 1:24)
grid$wind <- 2 + 15 * (sin(grid$x / 9) + cos(grid$y / 5) + 2) / 4

ggplot(grid, aes(x, y, fill = wind)) +
  geom_raster() +
  scale_fill_energy_b(palette = "windatlas") +
  labs(fill = "m/s") +
  theme_minimal()
```

![](energypal_files/figure-html/continuous-1.png)

[`scale_fill_energy_b()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
takes the bins from the palette, and
[`scale_fill_energy_c()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
gives a smooth gradient. Passing a continuous palette to the discrete
scale, or a discrete palette to a continuous scale, is an error.

## Shades within a carrier

Plant-level data repeats a carrier: a fleet has several coal units, gas
turbines and wind farms, and colouring by carrier alone draws the units
of one carrier identically. With `gradient = TRUE`, the units of one
carrier receive distinct shades of its colour, so the units are
distinguishable and the fuel remains recognisable.

``` r

energypal_colors(c("Coal_Ratcliffe", "Coal_Drax", "Coal_Cottam",
                   "CCGT_Pembroke", "CCGT_Staythorpe", "Wind_Whitelee"),
                 gradient = TRUE, warn = FALSE)
#>  Coal_Ratcliffe       Coal_Drax     Coal_Cottam   CCGT_Pembroke CCGT_Staythorpe 
#>       "#303A45"       "#4A5560"       "#66717D"       "#276494"       "#64A1D5" 
#>   Wind_Whitelee 
#>       "#87CEEB"
```

Labels are grouped by the carrier they resolve to, not by colour, so two
carriers with the same hex code receive separate gradients. A carrier
with a single unit keeps the palette colour.

The scale accepts the same argument. Placing the units of each fuel next
to one another makes the groups legible, and
[`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md)
gives the carrier to sort on. The example below is a fleet of forty-five
units of six fuels.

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
  labs(title = "A generation fleet, shaded within each fuel",
       x = NULL, y = "MW") +
  theme_minimal(base_size = 10) +
  theme(panel.grid.major.x = element_blank(), legend.position = "none")
```

![](energypal_files/figure-html/gradient-plot-1.png)

Each unit has a colour of its own, as the count of distinct colours per
carrier confirms.

``` r

fleet |>
  mutate(color = energypal_colors(as.character(unit), gradient = TRUE, warn = FALSE)) |>
  group_by(carrier) |>
  summarise(units = n(), colours = n_distinct(color))
#> # A tibble: 6 × 3
#>   carrier    units colours
#>   <fct>      <int>   <int>
#> 1 FossilCoal     7       7
#> 2 FossilGas      9       9
#> 3 Hydro          4       4
#> 4 Wind          14      14
#> 5 Solar          8       8
#> 6 Nuclear        3       3
```

The shades are computed in OKLAB, a perceptually uniform colour space,
so a step appears equal for near-black coal and for bright yellow
nuclear.
[`energypal_gradient()`](https://optimal2050.github.io/energypal/reference/energypal_gradient.md)
computes the shades of a single colour.

``` r

energypal_gradient("#FFA500", n = 5)     # Solar
#> [1] "#DD8500" "#EE9500" "#FFA500" "#FFB52C" "#FFC644"
energypal_gradient("#2C2C2C", n = 5)     # Coal
#> [1] "#141414" "#202020" "#2C2C2C" "#393939" "#464646"
```

## Cost components

The `costs` palette colours the components of technology and system
costs: investment, fixed and variable operation and maintenance, fuel,
carbon, taxes and subsidies, trade, network and penalty terms. The
components of the cost of a plant share a family of blues, and fuel,
carbon and policy terms take hues of their own. Its aliases cover common
wordings such as capital cost, operating cost and carbon price, and its
ordering `cost_structure` runs from capital to operating, policy and
trade costs.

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

![](energypal_files/figure-html/costs-1.png)

The variable names of a particular model are best declared as aliases in
a palette of that model (see the next section).

## Nested scale

[`energypal_scale()`](https://optimal2050.github.io/energypal/reference/energypal_scale.md)
returns the hierarchy of a discrete palette, with its aliases, as a
`NestedScale` of the
[nestedscales](https://github.com/optimal2050/nestedscales) package. The
scale has three frames (category, carrier and type) and resolves labels
at any of them.
[`energypal_show_nested()`](https://optimal2050.github.io/energypal/reference/energypal_show_nested.md)
draws the same tree.

``` r

s <- energypal_scale("carriers")
nestedscales::scale_frames(s)
#> [1] "category" "carrier"  "type"
nestedscales::scale_members(s, "category")
#> [1] "FossilFuels" "Renewable"   "Nuclear"     "Electricity" "Heat"       
#> [6] "Synthetic"   "Other"
nestedscales::scale_match(s, c("nat gas", "Lignite", "PV"))
#>     label   frame    member method candidates
#> 1 nat gas carrier FossilGas  alias       <NA>
#> 2 Lignite    type   Lignite  exact       <NA>
#> 3      PV carrier     Solar  alias       <NA>
```

## Custom palettes

A named vector of colours defines a palette, which can be written to a
file, edited and read back.

``` r

p <- energypal_create(c(Coal = "#4E4E4E", Gas = "#2E86AB", Solar = "#F6AE2D"),
                      name = "myproject")
f <- tempfile(fileext = ".yml")
energypal_write(p, f)
cat(readLines(f), sep = "\n")
#> # energypal palette
#> #
#> # Each entry may be a bare colour, or a map with _color, _short, _long and
#> # _aliases. Add detail to individual entries as needed; the rest can stay simple.
#> 
#> meta:
#>   name: myproject
#>   title: myproject
#>   version: 0.1.0
#> 
#> colors:
#>   Coal: "#4E4E4E"
#>   Gas: "#2E86AB"
#>   Solar: "#F6AE2D"
```

An entry starts as a bare colour and can be extended with labels and
aliases without restructuring the file.

``` r

writeLines(c(
  "meta:",
  "  name: myproject",
  "colors:",
  '  Coal: "#4E4E4E"',
  "  Gas:",
  '    _color: "#2E86AB"',
  "    _long: Natural Gas",
  "    _aliases: [nat gas, NG, methane]"
), f)

energypal_colors(c("Coal", "nat gas", "METHANE"), file = f)
#>      Coal   nat gas   METHANE 
#> "#4E4E4E" "#2E86AB" "#2E86AB"
```

[`energypal_register()`](https://optimal2050.github.io/energypal/reference/energypal_register.md)
makes a file available by name for the rest of the session, wherever the
name of a built-in palette is accepted.

``` r

energypal_register("myproject", f)
energypal("myproject")
#>      Coal       Gas 
#> "#4E4E4E" "#2E86AB"
```

## Further reading

- [`vignette("palettes", package = "energypal")`](https://optimal2050.github.io/energypal/articles/palettes.md)
  shows every palette with its sources.
- [`energypal_info()`](https://optimal2050.github.io/energypal/reference/energypal_info.md)
  lists the installed palettes, including registered ones.
- [`energypal_scale()`](https://optimal2050.github.io/energypal/reference/energypal_scale.md)
  returns the hierarchy of a palette as a nested scale.
- The cheat sheets summarise the functions on one page and the palettes
  on two more.
