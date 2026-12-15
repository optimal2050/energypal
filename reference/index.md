# Package index

## Palettes

Getting colours out of a palette, and finding out what is available.

- [`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md)
  : Energy colour palette
- [`energypal_info()`](https://optimal2050.github.io/energypal/reference/energypal_info.md)
  : Available energy palettes
- [`energypal_show()`](https://optimal2050.github.io/energypal/reference/energypal_show.md)
  : Plot energy palettes
- [`energypal_show_nested()`](https://optimal2050.github.io/energypal/reference/energypal_show_nested.md)
  : Plot the hierarchy of energy palettes
- [`energypal_table()`](https://optimal2050.github.io/energypal/reference/energypal_table.md)
  : Flatten a palette into a table
- [`energypal_scale()`](https://optimal2050.github.io/energypal/reference/energypal_scale.md)
  : A palette's hierarchy as a nested scale

## Matching data labels

Resolving the source labels real datasets use onto palette entries.

- [`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
  [`energypal_colours()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
  : Colours for a vector of data labels
- [`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md)
  : Match data labels to palette entries

## Ordering

Sequencing legends and chart series. Presentation only - orderings are
not model inputs.

- [`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md)
  : Orderings available for a palette
- [`energypal_sort()`](https://optimal2050.github.io/energypal/reference/energypal_sort.md)
  : Order data labels by a palette ordering

## ggplot2 scales

- [`scale_fill_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  [`scale_colour_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  [`scale_color_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  [`scale_fill_energy_c()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  [`scale_colour_energy_c()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  [`scale_color_energy_c()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  [`scale_fill_energy_b()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  [`scale_colour_energy_b()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  [`scale_color_energy_b()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  : Energy colour scales for ggplot2

## Shades and adjustment

Distinguishing several series that resolve to the same carrier, and
making the resolved colours more vivid or muted.

- [`energypal_gradient()`](https://optimal2050.github.io/energypal/reference/energypal_gradient.md)
  : Shades of a single colour
- [`energypal_adjust()`](https://optimal2050.github.io/energypal/reference/energypal_adjust.md)
  : Adjust the chroma and lightness of colours

## Your own palettes

A named colour vector is a palette; save it, edit the YAML, load it
back.

- [`energypal_create()`](https://optimal2050.github.io/energypal/reference/energypal_create.md)
  : Build a palette from a named colour vector
- [`energypal_write()`](https://optimal2050.github.io/energypal/reference/energypal_write.md)
  : Write a palette to a YAML file
- [`energypal_register()`](https://optimal2050.github.io/energypal/reference/energypal_register.md)
  : Register a user palette for this session
- [`energypal_spec()`](https://optimal2050.github.io/energypal/reference/energypal_spec.md)
  : Load a palette specification
- [`energypal_validate()`](https://optimal2050.github.io/energypal/reference/energypal_validate.md)
  : Validate a palette specification
- [`energypal_validate_families()`](https://optimal2050.github.io/energypal/reference/energypal_validate_families.md)
  : Check the family structure of the built-in palettes

## Data

- [`owid_energy_mix`](https://optimal2050.github.io/energypal/reference/owid_energy_mix.md)
  : OWID Electricity Generation Mix (Curated Subset)
