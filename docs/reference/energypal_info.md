# Available energy palettes

Lists the palettes that can be passed to
[`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md),
`palette =` arguments and the scale functions: the ones shipped with the
package plus any registered in this session with
[`energypal_register()`](https://optimal2050.github.io/energypal/reference/energypal_register.md).

## Usage

``` r
energypal_info(family = NULL)
```

## Arguments

- family:

  Optional family name; return only that family's members.

## Value

A data frame with one row per palette and columns `name`, `title`,
`source`, `family`, `measure`, `default`, `type` (`"discrete"` or
`"continuous"`), `n` (number of colours), `nested` (whether the palette
has a hierarchy), `breaks`, `unit` and `builtin`.

Every colour `n` counts is one the palette file declares itself. A
palette that `extends` another inherits its taxonomy (names, labels,
aliases, hierarchy and orderings) but never its colours.

## Details

This is a function rather than a stored data frame (unlike
[`RColorBrewer::brewer.pal.info`](https://rdrr.io/pkg/RColorBrewer/man/ColorBrewer.html))
so that registered palettes appear in it and so it cannot fall out of
step with the files on disk.

## Families

An atlas publishes several quantities and styles each differently, so
its scales ship as separate palettes grouped by `family` and
distinguished by `measure`, for example `windatlas_speed`. They are not
interchangeable. One member of each family is its default, so the family
name alone (`"windatlas"`) resolves to that member.

## See also

[`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md)
to retrieve a palette,
[`energypal_register()`](https://optimal2050.github.io/energypal/reference/energypal_register.md)
to add one.

## Examples

``` r
energypal_info()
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
#>                                                                                                                                                                                                                                                                                               source
#> 1                                                                                                                                                                                                                               IPCC 2006 Guidelines, IEA World Energy Balances, EIA fuel categories
#> 2                                                                                                                                                                                                                                                                                          energypal
#> 3                                                                                                                                                                                                                           EIA Annual Energy Outlook 2023, Fig. ES-1 "Energy consumption by source"
#> 4                                                                                                                                                                                                                                 EPA Power Profiler, fuel mix chart (eGRID generation resource mix)
#> 5                                                                                                                                                                                               EPA Inventory of U.S. Greenhouse Gas Emissions and Sinks, Ch. 2 "Trends in Greenhouse Gas Emissions"
#> 6                                                                                                                                                                                                                       IPCC AR6 WGIII, Chapter 3, Fig. 3.8 "Energy Supply in Illustrative Pathways"
#> 7                                                                                                                                                                                                                                                 Our World in Data, "Energy Mix" interactive charts
#> 8                                                                                                                                                                                                                            IEA Energy Technology Perspectives, IPCC 2006 Guidelines (Vol.2 Energy)
#> 9                                                                                                                                                                                                                                                    PyPSA-Eur `plotting.default.yaml` `tech_colors`
#> 10                                                                                                                                                                                                              Global Solar Atlas 2.0 world GHI poster map (World_GHI_poster-map_1500x800mm-300dpi)
#> 11                                                                                                                                                                                                          Global Solar Atlas 2.0 world PVOUT poster map (World_PVOUT_poster-map_1500x800mm-300dpi)
#> 12 Approximation. Derived from an earlier version of the Global Wind Atlas for the merra2ools package (c. 2020); values recovered by sampling that package's figure legend, the defining object (palette.windatlas) having been lost. Atlas version unconfirmed and not verified against GWA 3 or 4.
#>        family    measure default       type   n nested breaks        unit
#> 1        <NA>       <NA>   FALSE   discrete  66   TRUE      0        <NA>
#> 2        <NA>       <NA>   FALSE   discrete  24   TRUE      0        <NA>
#> 3        <NA>       <NA>   FALSE   discrete  12   TRUE      0        <NA>
#> 4         epa generation   FALSE   discrete  13   TRUE      0         MWh
#> 5         epa        ghg    TRUE   discrete  12   TRUE      0 MMT CO2 eq.
#> 6        <NA>       <NA>   FALSE   discrete  11   TRUE      0        <NA>
#> 7        <NA>       <NA>   FALSE   discrete  12   TRUE      0        <NA>
#> 8        <NA>       <NA>   FALSE   discrete 115   TRUE      0        <NA>
#> 9        <NA>       <NA>   FALSE   discrete  21   TRUE      0        <NA>
#> 10 solaratlas        ghi    TRUE continuous  28  FALSE     27   kWh/m2/yr
#> 11 solaratlas      pvout   FALSE continuous  24  FALSE     23     kWh/kWp
#> 12  windatlas      speed    TRUE continuous  31  FALSE     30         m/s
#>    builtin
#> 1     TRUE
#> 2     TRUE
#> 3     TRUE
#> 4     TRUE
#> 5     TRUE
#> 6     TRUE
#> 7     TRUE
#> 8     TRUE
#> 9     TRUE
#> 10    TRUE
#> 11    TRUE
#> 12    TRUE

# what a family offers
energypal_info(family = "windatlas")
#>              name                                             title
#> 1 windatlas_speed Global Wind Atlas mean wind speed (approximation)
#>                                                                                                                                                                                                                                                                                              source
#> 1 Approximation. Derived from an earlier version of the Global Wind Atlas for the merra2ools package (c. 2020); values recovered by sampling that package's figure legend, the defining object (palette.windatlas) having been lost. Atlas version unconfirmed and not verified against GWA 3 or 4.
#>      family measure default       type  n nested breaks unit builtin
#> 1 windatlas   speed    TRUE continuous 31  FALSE     30  m/s    TRUE

# the continuous palettes
i <- energypal_info()
i[i$type == "continuous", c("name", "measure", "unit")]
#>                name measure      unit
#> 10   solaratlas_ghi     ghi kWh/m2/yr
#> 11 solaratlas_pvout   pvout   kWh/kWp
#> 12  windatlas_speed   speed       m/s
```
