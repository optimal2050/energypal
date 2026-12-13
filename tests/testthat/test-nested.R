skip_if_not_installed("nestedscales", "0.3.0")

discrete <- {
  i <- energypal_info()
  i$name[i$builtin & i$type == "discrete"]
}

test_that("every discrete palette builds a nested scale", {
  for (nm in discrete) {
    s <- energypal_scale(nm, frames = c("group", "carrier", "type"))
    expect_identical(nestedscales::scale_frames(s), c("group", "carrier", "type"),
                     info = nm)
  }
})

test_that("the members are the palette's own entries", {
  for (nm in discrete) {
    s <- energypal_scale(nm, frames = c("group", "carrier", "type"))
    tab <- energypal_table(nm)
    above <- sub(">[^>]*$", "", tab$path[grepl(">", tab$path, fixed = TRUE)])
    expect_setequal(nestedscales::scale_members(s, "type"),
                    tab$name[!tab$path %in% above])
    expect_setequal(nestedscales::scale_members(s, "group"),
                    tab$name[tab$type == "group"])
    expect_true(all(nestedscales::scale_members(s, "carrier") %in%
                      tab$name[tab$type == "carrier"]), info = nm)
  }
})

test_that("a carrier without subtypes is its own leaf", {
  s <- energypal_scale("carriers")
  tab <- energypal_table("carriers")
  expect_length(nestedscales::scale_members(s, "carrier"), sum(tab$type == "carrier"))
  # Electricity is a group and the only carrier inside it, with no subtypes
  expect_true("Electricity" %in% nestedscales::scale_members(s, "category"))
  expect_true("Electricity" %in% nestedscales::scale_members(s, "type"))
})

test_that("the palette's aliases resolve labels", {
  s <- energypal_scale("carriers")
  got <- nestedscales::scale_match(s, c("nat gas", "Lignite", "PV", "no such"))
  expect_identical(got$member, c("FossilGas", "Lignite", "Solar", NA))
  expect_identical(got$frame, c("carrier", "type", "carrier", NA))
  expect_identical(unique(nestedscales::scale_aliases(s)$source), "energypal")
})

test_that("frames can be renamed, and are checked", {
  s <- energypal_scale("carriers", frames = c("sector", "carrier", "product"))
  expect_identical(nestedscales::scale_frames(s), c("sector", "carrier", "product"))
  expect_error(energypal_scale("carriers", frames = c("a", "b")), "three distinct")
  expect_error(energypal_scale("carriers", frames = c("a", "a", "b")), "three distinct")
})

test_that("a flat palette has no group frame", {
  f <- tempfile(fileext = ".yml")
  energypal_write(energypal_create(c(Coal = "#2C2C2C", Wind = "#00BFFF"), name = "flat"), f)
  s <- energypal_scale(file = f)
  expect_identical(nestedscales::scale_frames(s), c("carrier", "type"))
  expect_setequal(nestedscales::scale_members(s), c("Coal", "Wind"))
})

test_that("a continuous palette is refused", {
  expect_error(energypal_scale("windatlas"), "discrete palette")
})

test_that("a deeper palette folds onto the carrier below the group", {
  f <- test_path("..", "..", "specs", "fixtures", "cased.yml")
  skip_if_not(file.exists(f))
  s <- energypal_scale(file = f)
  tab <- energypal_table(file = f)
  # Seasonal sits under hydro, which sits under Hydro
  expect_match(tab$path[tab$name == "Seasonal"], "Hydro>hydro>Seasonal", fixed = TRUE)
  expect_true("Seasonal" %in% nestedscales::scale_members(s, "type"))
  expect_true("Hydro" %in% nestedscales::scale_members(s, "carrier"))
  for (fr in nestedscales::scale_frames(s)) {
    expect_false("hydro" %in% nestedscales::scale_members(s, fr), info = fr)
  }
  expect_false("hydro" %in% nestedscales::scale_aliases(s)$member)
})

test_that("a palette names its own levels", {
  skip_if_not_installed("nestedscales")
  expect_identical(nestedscales::scale_frames(energypal_scale("processes")),
                   c("sector", "process", "variant"))
  # named by the caller, or group, carrier and type where the palette says nothing
  expect_identical(nestedscales::scale_frames(
    energypal_scale("processes", frames = c("a", "b", "c"))), c("a", "b", "c"))
  expect_identical(nestedscales::scale_frames(energypal_scale("carriers")),
                   c("category", "carrier", "type"))
  expect_identical(nestedscales::scale_frames(energypal_scale("costs")),
                   c("group", "carrier", "type"))
  # a palette that extends another has its levels
  expect_identical(nestedscales::scale_frames(energypal_scale("pypsa")),
                   c("category", "carrier", "type"))
})

test_that("a technology has the hue of the carrier it runs on", {
  tech <- energypal_table("processes")
  tech <- tech[!is.na(tech$carrier), ]
  base <- energypal_table("carriers", include_groups = TRUE)
  base <- base$color[match(tech$carrier, base$name)]
  a <- farver::decode_colour(tech$color, to = "oklab")
  b <- farver::decode_colour(base, to = "oklab")
  # lightness steps of the carrier colour: the same a and b, within rounding
  expect_lt(max(abs(a[, 2:3] - b[, 2:3])), 0.04)
  # alone on its carrier within a family, a technology has the colour itself
  expect_identical(tech$color[tech$name == "CoalFired"], base[tech$name == "CoalFired"])
})
