---
paths:
  - "inst/extdata/palettes/**"
  - "data-raw/**"
---

# Palette file format

Split out of `.claude/CLAUDE.md` to keep it under the 200-line guidance.
Loads when you touch a palette YAML or the data-raw scripts that build them.


A palette is a `meta:` block plus a `colors:` block. Nesting lives *inside* a file; there is
deliberately no second lookup dimension (no `section`, no `variant`) — one name, one palette.
`family` and `measure` are discovery metadata that shape the *name*, not a second key to look up by.

```yaml
meta:
  name: ipcc              # must match the filename
  title: "..."            # says "(approximation)" when the colours are not official
  source: "..."           # where the colours came from
  url: "..."
  license: "..."          # REQUIRED: how the colours were obtained; CC BY needs an https:// deed link
  attribution: "..."      # REQUIRED if the licence is CC BY: the citation it demands
  extends: carriers       # optional: inherit the TAXONOMY, never the colours
colors:
  FossilFuels:
    FossilCoal:
      _color: "#2E2E2E"
      _short: Coal
      _long: Coal
      _aliases: [coal, hard coal]
      subtypes: {Anthracite: "#1E1E1E"}
```

Reserved keys are `_color`, `_short`, `_long`, `_aliases` and `subtypes`. **Any other `_`-prefixed
key is a property** and becomes a column in `energypal_table()`. Numeric properties are orderable;
text ones (`_taxonomy_source`) are provenance and are deliberately *not* offered as orderings.

An entry is either a bare colour (`Coal: "#2C2C2C"`) or a map. Flat and nested palettes use the same
grammar, so a user's named vector round-trips through `energypal_create()` →
`energypal_write()` → hand-edit → `energypal(file =)` without restructuring.

### extends

Overrides are written flat but applied wherever the name occurs in the parent, **at any depth**,
including inside `subtypes`. A bare colour over a full node changes the colour and keeps the labels
and aliases. `orders:` and `properties:` are inherited too — if they were not, a child would inherit
property *values* while losing the note that qualifies them.

**`_aliases` accumulate rather than replace.** A palette adding its source's wording ("Petroleum",
"Nuclear Electric Power") is widening the vocabulary the matcher understands; overwriting would
quietly drop "natural gas" from a palette that happens to call gas "Gas".

### Families

An atlas publishes several quantities and styles each differently. Those are separate palettes named
`family_measure`, grouped by `meta.family` and distinguished by `meta.measure`. They are **not
interchangeable**. One member carries `meta.default: true`, which makes the bare family name resolve
to it (`energypal("windatlas")` → `windatlas_speed`).

### Continuous palettes

`meta.type: continuous` (or an unnamed `colors:` sequence). Stops are ordered low to high and may
declare `breaks:`, with the convention `n_colors == n_breaks + 1` — the two extra bins are the
open-ended ones below the first break and above the last. For a continuous palette `n`
**interpolates** rather than truncating, and the result is unnamed, as with `viridis(n)`.
