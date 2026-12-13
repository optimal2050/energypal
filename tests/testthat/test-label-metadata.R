test_that("energypal_table exposes label columns and defaults", {
  tab <- energypal_table("carriers", include_groups = FALSE)
  expect_true(all(c("label_short","label_long","label_default") %in% names(tab)))
  # At least one long label different from name
  expect_true(any(!is.na(tab$label_long) & nzchar(tab$label_long) & tab$label_long != tab$name))
  # label_default picks long when available else short else the name in words
  for (i in seq_len(nrow(tab))) {
    ld <- tab$label_default[i]; ln <- tab$label_long[i]; ls <- tab$label_short[i]; nm <- tab$name[i]
    expected <- if (!is.na(ln) && nzchar(ln)) ln else if (!is.na(ls) && nzchar(ls)) ls else .id_words(nm)
    expect_identical(ld, expected)
  }
})

# Two further tests lived here, covering scale_fill_energy(label_style = ) and
# alias resolution via get_default_energy_palette(). Both functions were removed
# in the move to the YAML hierarchy, so the tests errored rather than skipped.
# They are kept verbatim in drafts/v0-deprecated/test-label-metadata.R and are
# reinstated against the new API when the scales return.

test_that("an identifier without a label is shown in words", {
  expect_identical(
    .id_words(c("SolarThermal", "LNGImportTerminal", "FT_Liquids", "eMethane",
                "IGCC", "offwind-ac", "Sub Bituminous")),
    c("Solar Thermal", "LNG Import Terminal", "FT Liquids", "e-Methane",
      "IGCC", "offwind-ac", "Sub Bituminous"))
  tab <- energypal_table("carriers")
  expect_identical(tab$label_default[tab$name == "SolidBiomass"], "Solid Biomass")
})

test_that("a subtype may carry a short and a long label", {
  tab <- energypal_table("carriers")
  d <- tab[tab$name == "Diesel", ]
  expect_identical(d$type, "subtype")
  expect_identical(c(d$label_short, d$label_long), c("Diesel", "Gas/Diesel Oil"))
  expect_identical(tab$label_long[tab$name == "FossilOil"], "Oil and Oil Products")
  expect_identical(tab$label_short[tab$name == "FossilOil"], "Oil")
  # the long label resolves to the entry, as its name does
  m <- energypal_match(c("Gas/Diesel Oil", "diesel", "Residual Fuel Oil"),
                       palette = "carriers", warn = FALSE)
  expect_identical(m$matched, c("Diesel", "Diesel", "ResidualFuelOil"))
})
