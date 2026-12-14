# Contributing to energypal

> Stack-wide conventions (naming, style, git policy, API principles, and
> the terms on which AI assistance is used) are unified in [optimal2050
> CONVENTIONS.md](https://github.com/optimal2050/.github/blob/main/CONVENTIONS.md);
> this file covers the workflow of this repo.

Thanks for your interest! `energypal` supplies the colour palettes for
the optimal2050 modeling stack — the carrier and technology taxonomies
that keep figures consistent across packages.

> The repository is public and contributions are welcome — issues,
> ideas, and pull requests alike. The package is pre-1.0, so APIs may
> still move; open an issue first for larger changes.

**Before writing code, read
[`.claude/CLAUDE.md`](https://optimal2050.github.io/energypal/.claude/CLAUDE.md)**
for the repo’s layout, its enforced rules and the traps that have
already bitten. The palette file format itself is documented in
[`.claude/rules/palette-files.md`](https://optimal2050.github.io/energypal/.claude/rules/palette-files.md).

## Palettes are data, not code

A palette is a YAML file under `inst/extdata/palettes/`, carrying its
own metadata. Adding or changing a palette means editing data, not
writing functions — see the rules file above for the required keys and
the `meta.extends` semantics.

The governing constraint: **a palette shows only the colours its own
source publishes.** Do not invent a shade to fill a gap.

## Development workflow

``` r

# from the repo root
devtools::document()        # after any roxygen change
devtools::load_all()
devtools::test()
devtools::check()
devtools::build_readme()    # after any change a README figure depends on
pkgdown::build_site(lazy = FALSE)
```

`R CMD check --as-cran` should stay at **1 NOTE** (“New submission”),
which a first submission cannot avoid. Anything else is a regression.

## Tests

Tests iterate over
[`energypal_info()`](https://optimal2050.github.io/energypal/reference/energypal_info.md)
rather than hard-coding palette names, so a new palette file is covered
automatically. Where a test does name a palette, it is because the
assertion is about that palette specifically — keep it that way.

## Figures and dark mode

pkgdown figures are built on a solid background and the dark theme must
not invert them; the shared `pkgdown/extra.scss` pattern originated
here. pkgdown also caches article figures, so config-only changes leave
stale images behind — use `build_site(lazy = FALSE)`. Both are
documented stack-wide in CONVENTIONS.md.

## Commit & PR conventions

- Open PRs against `main`. CI must pass.
- Conventional Commits style is encouraged but not enforced (`feat:`,
  `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
- User-facing changes get a bullet in `NEWS.md` under the development
  version, filed beneath one of
  `## Breaking changes / New features / Deprecations / Bug fixes / Documentation`,
  describing the final state in a line or two.

## License

By contributing you agree that your contributions are licensed under the
Apache License, Version 2.0. See
[LICENSE.md](https://optimal2050.github.io/energypal/LICENSE.md). Note
that other packages in the stack are MIT or AGPL-3 — do not copy code or
data across that boundary without an explicit maintainer decision.
