# Match data labels to palette entries

Resolves the source labels found in datasets to the canonical entries of
a palette, and reports how each was resolved. The function serves to
inspect or audit the mapping;
[`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
returns the colours alone.

## Usage

``` r
energypal_match(
  sources,
  palette = NULL,
  file = NULL,
  method = "auto",
  case_sensitive = FALSE,
  max_distance = 0.4,
  warn = TRUE,
  include_full_palette = FALSE,
  backup_palette = NULL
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

- include_full_palette:

  Logical; append palette entries that nothing in `sources` matched
  (default `FALSE`).

- backup_palette:

  Optional character vector of palette names. A label that `palette`
  leaves without a colour, because it does not publish the entry or does
  not resolve the label, is matched against each of these in turn, and
  the first colour found is used. The exact, canonical and alias stages
  run across `palette` and every backup before the fuzzy and contains
  stages, so an alias in a backup wins over a near spelling in
  `palette`.

## Value

A data frame with one row per distinct source and columns `original`,
`matched` (entry name, or `NA`), `color`, `method` (which stage resolved
it) and `candidates` (`;`-separated, when the match was ambiguous). With
`backup_palette`, a further column `palette` names the palette that
resolved each label.

## Details

Matching proceeds in stages and stops at the first that succeeds for a
given label: exact, canonicalised (case, spacing, punctuation and digits
removed), declared alias, fuzzy (string distance), and finally
containment, which resolves labels such as `"Coal_Plant_2"`.

Aliases are declared in the palette file, so a custom palette can carry
the vocabulary of a project without any code.

## See also

[`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
for colours directly,
[`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md)
for the palette.

## Examples

``` r
energypal_match(c("Coal", "natural gas", "Solar PV", "COAL1"))
#>      original    matched   color method candidates
#> 1        Coal FossilCoal #4A5560  alias       <NA>
#> 2 natural gas  FossilGas #4682B4  alias       <NA>
#> 3    Solar PV      Solar #FFD700  alias       <NA>
#> 4       COAL1 FossilCoal #4A5560  alias       <NA>

# every label the bundled dataset uses resolves
energypal_match(unique(owid_energy_mix$source))
#>      original    matched   color method candidates
#> 1   Bioenergy  Bioenergy #228B22  exact       <NA>
#> 2        Coal FossilCoal #4A5560  alias       <NA>
#> 3       Hydro      Hydro #0080FF  exact       <NA>
#> 4 Natural Gas  FossilGas #4682B4  alias       <NA>
#> 5     Nuclear    Nuclear #FFA500  exact       <NA>
#> 6         Oil  FossilOil #8B4513  alias       <NA>
#> 7       Solar      Solar #FFD700  exact       <NA>
#> 8        Wind       Wind #87CEEB  exact       <NA>
#> 9       Other      Other #C0C0C0  exact       <NA>

# restrict to strict matching only
energypal_match(c("Coal", "nat gas"), method = c("exact", "canonical"))
#>   original matched color method candidates
#> 1     Coal    <NA>  <NA>   <NA>       <NA>
#> 2  nat gas    <NA>  <NA>   <NA>       <NA>

# colours the first palette does not publish, taken from a second
energypal_match(c("Coal", "Wind", "Solar"), palette = "ipcc",
                backup_palette = "carriers")
#>   original    matched   color method candidates  palette
#> 1     Coal FossilCoal #2E2E2E  alias       <NA>     ipcc
#> 2     Wind       Wind #87CEEB  exact       <NA> carriers
#> 3    Solar      Solar #FFD700  exact       <NA> carriers
```
