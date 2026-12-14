# Changelog

## energypal (development version)

- New
  [`energypal_adjust()`](https://optimal2050.github.io/energypal/reference/energypal_adjust.md)
  scales the chroma and shifts the lightness of colours, hue fixed,
  capped inside the sRGB gamut.
  [`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md),
  [`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md),
  all `scale_*_energy*()` scales,
  [`energypal_show()`](https://optimal2050.github.io/energypal/reference/energypal_show.md)
  and
  [`energypal_show_nested()`](https://optimal2050.github.io/energypal/reference/energypal_show_nested.md)
  take an `adjust` argument, and the `energypal.adjust` option sets one
  for a whole session, e.g.
  `options(energypal.adjust = list(chroma = 1.25))`. The palette files
  and
  [`energypal_table()`](https://optimal2050.github.io/energypal/reference/energypal_table.md)
  keep the original colours.
- [`energypal_gradient()`](https://optimal2050.github.io/energypal/reference/energypal_gradient.md):
  a shade outside the sRGB gamut has its chroma lowered to fit, at the
  same lightness and hue, instead of each channel clipped. Light shades
  of saturated colours keep their hue (pale blues drifted by up to 35
  degrees); about one shade in five changes.
- New `pypsa` palette: the PyPSA-Eur carrier colours (onwind,
  offwind-ac/dc/float, solar, solar-hsat, CCGT, …) reproduced from the
  workflow’s plotting configuration, with a `dispatch` stacking order;
  extends the `carriers` taxonomy.
- The `technologies` palette is renamed `processes`. It holds power
  generation, transformation and transmission, and the sectors of final
  demand with their branches. Each process names its carrier (`carrier`
  column) and has its colour.
- `carriers`: a resource is one entry, and plant and reactor types are
  in `processes` only. Storage and trade are no longer carriers.
  Hydrogen derivatives and synthetic fuels are one carrier.
- `carriers`: new hydrogen type, black hydrogen (from coal).
- `processes`: hydrogen production has six routes, from renewable
  electrolysis to coal gasification, each in the colour of the hydrogen
  type it yields in `carriers`.
- `processes`: hydro types are run-of-river and reservoir. Pumped
  storage is a storage type; pumped, battery and hydrogen storage have
  colours of their own.
- A palette names its own levels (`meta.levels`): category, carrier,
  type for `carriers` (it was group, carrier, fuel); sector, process,
  variant for `processes`.
  [`energypal_scale()`](https://optimal2050.github.io/energypal/reference/energypal_scale.md)
  uses them.
- A subtype can carry `_short`, `_long` and `_aliases` beside its
  colour.
- Colours changed in `carriers` and `processes`: coal is slate, solar
  yellow, nuclear orange, heat red, geothermal crimson; industry is
  brick red. Hydro is labelled “Hydro”.
- An entry without a label is shown with its identifier in words
  (`SolidBiomass` reads “Solid Biomass”).
- New `costs` palette for cost components (investment, fixed and
  variable O&M, fuel, carbon, taxes, subsidies, trade, network,
  penalty), with a `cost_structure` ordering.
- The `epa` palette is now the `epa` family: `epa_ghg` (the greenhouse
  gas inventory palette, formerly `epa`, and the family default, so
  `"epa"` still resolves to it) and the new `epa_generation`, the
  generation fuel mix of the EPA Power Profiler, with separate wind,
  solar and hydro.
- New `backup_palette` argument in
  [`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md),
  [`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
  and the discrete scales: labels the palette leaves without a colour
  are matched against the backup palettes in turn. The exact, canonical
  and alias stages run across the palette and its backups before the
  fuzzy and contains stages, so “Trade” finds the trade alias of
  `processes` rather than `Crude`.
- New
  [`energypal_show_nested()`](https://optimal2050.github.io/energypal/reference/energypal_show_nested.md)
  draws the tree of one or more discrete palettes: a column per level, a
  row per leaf. `ncol` cuts it between groups, and `link` adds the
  linked entries of another palette. An ordering applies within each
  level.
- [`energypal_show()`](https://optimal2050.github.io/energypal/reference/energypal_show.md)
  gains `layout = "rows"`: each discrete palette on rows of its own, a
  swatch per entry with the palette’s own label underneath; `ncol` sets
  the swatches in a row.
- The overview vignette is now
  [`vignette("energypal")`](https://optimal2050.github.io/energypal/articles/energypal.md),
  the site’s Get started page.
- `processes`: the Electric Power group has the colour of electricity.
- New
  [`energypal_sort()`](https://optimal2050.github.io/energypal/reference/energypal_sort.md)
  returns data labels as a factor in the order of a palette ordering,
  which sets the stack order of a chart as well as the legend. The
  `order` argument of the scales arranges the legend only. With
  `backup_palette`, labels found in a backup follow those of the
  palette, in the backup’s ordering of the same name.
- `processes` has a `firmness` ordering of power processes that ends
  with storage, then trade; “imports” and “exports” are trade aliases.
- [`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md):
  where entry names differ only in case, a label written exactly as one
  of them matches that one.
- New
  [`energypal_scale()`](https://optimal2050.github.io/energypal/reference/energypal_scale.md)
  returns a palette’s hierarchy, with its aliases, as a `NestedScale` of
  the nestedscales package (optional, in Suggests).
- [`energypal_validate()`](https://optimal2050.github.io/energypal/reference/energypal_validate.md)
  now checks continuous palettes: every stop must be a hex colour, and
  declared `breaks` must be numeric, strictly increasing and one fewer
  than the stops.
- [`energypal_table()`](https://optimal2050.github.io/energypal/reference/energypal_table.md)
  labels its `palette` column with the `energypal.palette` option when
  no palette is named.
- [`energypal_spec()`](https://optimal2050.github.io/energypal/reference/energypal_spec.md)
  prints its result on the first, uncached call.
- The citation reports the installed version.

## energypal 0.1.0

First release.

### Palettes are data

- Each palette is a YAML file under `inst/extdata/palettes/`, carrying
  its own colours, display labels, aliases, orderings and provenance.
  Adding a palette is a file, not a change to the R source.
- Nine palettes ship: the `carriers` taxonomy and a `technologies` one,
  four approximating published reports (`eia`, `epa`, `ipcc`, `owid`),
  and three continuous resource scales.
- **A palette shows only the colours its own source publishes.**
  `meta.extends` lets a palette inherit the taxonomy — names, labels,
  aliases, hierarchy, orderings — and state only its own colours. It
  never inherits colours. A carrier the source is silent about comes
  back unmapped rather than quietly borrowing the default, and
  [`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md)
  reports that as `unpublished` rather than as a failure to recognise
  the label.
- Overrides apply wherever the name occurs in the parent, at any depth.
  Aliases accumulate rather than replace, so a palette adding its
  source’s wording (“Petroleum”, “Nuclear Electric Power”) widens the
  vocabulary the matcher understands instead of narrowing it.
- [`energypal()`](https://optimal2050.github.io/energypal/reference/energypal.md)
  returns a named colour vector; `n` takes the first few, as
  [`RColorBrewer::brewer.pal()`](https://rdrr.io/pkg/RColorBrewer/man/ColorBrewer.html)
  does.
  [`energypal_info()`](https://optimal2050.github.io/energypal/reference/energypal_info.md)
  lists what is available and
  [`energypal_show()`](https://optimal2050.github.io/energypal/reference/energypal_show.md)
  draws it, or draws several palettes as an aligned comparison.

### Matching the labels real data uses

- [`energypal_colors()`](https://optimal2050.github.io/energypal/reference/energypal_colors.md)
  maps data labels to colours, and
  [`energypal_match()`](https://optimal2050.github.io/energypal/reference/energypal_match.md)
  reports which of five stages resolved each one — exact, canonicalised,
  declared alias, fuzzy, or containment.
- Aliases are declared in the palette file rather than in package code,
  so a user palette can teach the matcher its own vocabulary.
- Containment matches must sit at one end of the label. Canonicalising
  strips the separators, so a term found in the middle is usually an
  accident — “other” sits inside “ge**other**mal”, “oil” inside
  “b**oil**er” — while the real cases are all `<carrier><qualifier>` or
  `<qualifier><carrier>`.
- Unresolved labels come back in a visible fallback colour rather than
  silently taking a neighbour’s.

### Ordering

- Palettes declare named orderings — `carbon_intensity`,
  `dispatchability`, `merit_order`, `renewability`, `firmness` —
  alongside computed ones (`alpha`, `hue`, `lightness`, `chroma`).
  [`energypal_orders()`](https://optimal2050.github.io/energypal/reference/energypal_orders.md)
  lists them.
- An ordering declared at carrier level covers the subtypes beneath it:
  an entry the sequence does not name sorts with its nearest named
  ancestor, so each fuel’s family stays together.
- **Orderings, and the numeric properties behind them, are for
  presentation only.** They arrange legends and chart series; they are
  indicative values, not validated figures, and must not be used in
  calculations. Every declared ordering and property carries a note
  saying so,
  [`energypal_validate()`](https://optimal2050.github.io/energypal/reference/energypal_validate.md)
  refuses one that omits it, and the note travels with the data as a
  column attribute.

### ggplot2 scales

- [`scale_fill_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  and
  [`scale_colour_energy()`](https://optimal2050.github.io/energypal/reference/scale_energy.md)
  colour discrete data, resolving whatever labels it contains, with
  `order` and `label_style` arguments. A factor’s own level order is
  respected unless `order` is given.
- `scale_*_energy_c()` and `scale_*_energy_b()` handle continuous data,
  the binned form taking its breaks from the palette.
- Passing a continuous palette to a discrete scale, or the reverse, is
  an error rather than a silent half-result.

### Continuous palettes and families

- Continuous palettes are an ordered list of stops that may declare
  canonical break points and a unit. For them, `n` interpolates rather
  than truncating.
- An atlas publishes several quantities and styles each differently, so
  each is a separate palette named `family_measure` (`windatlas_speed`,
  `solaratlas_ghi`), grouped by `meta.family`. They are not
  interchangeable. One member of each family is its default, so the bare
  family name resolves to it.
- The solar scales are extracted from the Global Solar Atlas **poster
  maps**, which are downloadable Works under CC BY. The atlases’ terms
  forbid automated access to their applications, so a poster is the
  permitted route.
  - `solaratlas_ghi` (28 bins) and `solaratlas_pvout` (24 bins), CC BY
    4.0
  - `windatlas_speed` (31 bins), CC BY 4.0 IGO — an **approximation**,
    recovered from the `merra2ools` figure legend so those published
    maps stay reproducible. Reading the scale off the GWA poster
    directly was tried and gave neither the right colours nor the right
    range, so the palette says it approximates the atlas rather than
    claiming to be it. Worth recording: the GWA data downloads contain
    float rasters and no colour table at all, so a published map is the
    only source for a wind scale.

### Shades

- [`energypal_gradient()`](https://optimal2050.github.io/energypal/reference/energypal_gradient.md)
  produces distinct shades of one colour, and
  `energypal_colors(gradient = TRUE)` applies that to labels resolving
  to the same carrier, grouping by carrier rather than by colour.
- Shades are computed in OKLAB and spread symmetrically around the base,
  so a bright carrier separates as well as a dark one.

### Your own palettes

- [`energypal_create()`](https://optimal2050.github.io/energypal/reference/energypal_create.md)
  builds a palette from a named colour vector,
  [`energypal_write()`](https://optimal2050.github.io/energypal/reference/energypal_write.md)
  saves it as editable YAML, and
  [`energypal_register()`](https://optimal2050.github.io/energypal/reference/energypal_register.md)
  makes a file usable by name. Entries start as bare colours and can be
  expanded in place with labels and aliases.
- [`energypal_validate()`](https://optimal2050.github.io/energypal/reference/energypal_validate.md)
  and
  [`energypal_validate_families()`](https://optimal2050.github.io/energypal/reference/energypal_validate_families.md)
  check a palette and the relationships between palettes; both run over
  every built-in palette in the test suite, so a new file is checked
  automatically.
- Validation has a `strict` mode, on by default, that additionally
  requires provenance: a `meta.license` saying how the colours were
  obtained, and the citation a CC BY licence requires. It is *not*
  applied to palettes you register yourself — your own colours need no
  paperwork.

### Licensing and provenance

- The package is Apache 2.0. Palettes are content, so each states its
  own terms in `meta.license`, and `inst/NOTICE` summarises them.
- Palettes named after a published source approximate its appearance for
  compatibility. Titles say so — “IPCC AR6 WGIII energy supply
  (approximation)” — because the title is what gets read every time a
  palette is listed. energypal is not affiliated with, sponsored by, or
  endorsed by any organisation named.
- `carriers` and `technologies` cite their taxonomy source per branch,
  as `_taxonomy_source`, so an entry that is energypal’s own extension
  rather than a published classification is visibly so.
- Three palettes were dropped for not earning their place: `iea`
  differed from `carriers` in **zero** carrier-level entries, because
  `carriers` was seeded from it; `fossil` and `renewable` differed in
  one each and only restyled subtypes.

### Data

- `owid_energy_mix`: electricity generation mix for seven major
  economies over 25 years, curated from the Our World in Data energy
  dataset (CC-BY 4.0), with snapshot provenance attached as a `metadata`
  attribute.
