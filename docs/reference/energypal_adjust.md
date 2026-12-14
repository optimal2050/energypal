# Adjust the chroma and lightness of colours

Scales the chroma (colourfulness) of colours and shifts their lightness,
with hue held fixed. The palette files are untouched: the adjustment is
applied to the colours themselves, which is how
[`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
and
[`scale_fill_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
apply their `adjust` argument.

## Usage

``` r
energypal_adjust(color, chroma = 1, lightness = 0)
```

## Arguments

- color:

  A character vector of colours, as hex or any name
  [`grDevices::col2rgb()`](https://rdrr.io/r/grDevices/col2rgb.html)
  accepts. `NA` and `""` (an entry without a colour) are returned as
  they are, and an alpha channel is kept.

- chroma:

  Factor applied to the chroma (default `1`). Values above `1` make
  colours more vivid; below `1`, more muted; `0` gives greys.

- lightness:

  Shift in OKLAB lightness, on its 0 to 1 scale (default `0`). Small
  values such as `-0.05` or `0.05` are usually enough.

## Value

A character vector of hex colours, the same length as `color`, with its
names.

## Details

The work is done in OKLCh, the polar form of OKLAB, so the same factor
looks like the same step on any hue. Every colour receives the same
factor, so the lightness steps within a family keep their proportions,
and greys stay grey. A target chroma outside the sRGB gamut is reduced
to just inside it, at the same lightness and hue, rather than clipped,
which would rotate the hue. Colours already at the gamut edge therefore
change little.

## See also

[`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
and
[`scale_fill_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md),
whose `adjust` argument applies this to the colours they resolve.

## Examples

``` r
energypal_adjust(c(gas = "#4682B4", wind = "#87CEEB"), chroma = 1.25)
#> Error in energypal_adjust(c(gas = "#4682B4", wind = "#87CEEB"), chroma = 1.25): could not find function "energypal_adjust"

# a colour at the gamut edge has little room to gain
energypal_adjust("#FFD700", chroma = 1.25)
#> Error in energypal_adjust("#FFD700", chroma = 1.25): could not find function "energypal_adjust"

# darker and more muted
energypal_adjust("#4682B4", chroma = 0.8, lightness = -0.05)
#> Error in energypal_adjust("#4682B4", chroma = 0.8, lightness = -0.05): could not find function "energypal_adjust"
```
