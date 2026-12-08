# Plotting functions are exercised for "does it run and return the right thing"
# rather than for appearance. Output goes to a throwaway device.

with_null_device <- function(code) {
  f <- tempfile(fileext = ".png")
  grDevices::png(f, width = 600, height = 600)
  on.exit({
    grDevices::dev.off()
    unlink(f)
  }, add = TRUE)
  force(code)
}

test_that("a single palette plots and returns exactly what it drew", {
  with_null_device({
    out <- energypal_show("carriers")
    # display defaults to readable labels, unlike energypal()'s canonical ids
    expect_identical(out, energypal("carriers", label_style = "default"))
    expect_identical(unname(out), unname(energypal("carriers")))
  })
})

test_that("several palettes plot and return a named list", {
  with_null_device({
    out <- energypal_show(c("carriers", "ipcc"))
    expect_type(out, "list")
    expect_named(out, c("carriers", "ipcc"))
    # the comparison view keys on canonical ids, not on each source's wording,
    # or the same carrier would land in a different column per palette
    expect_identical(out$ipcc, energypal("ipcc", label_style = "id"))
  })
})

test_that("several continuous palettes draw as stacked ramps", {
  with_null_device({
    cont <- energypal_info()
    cont <- cont$name[cont$builtin & cont$type == "continuous"]
    expect_gt(length(cont), 1)
    out <- energypal_show(cont)
    expect_named(out, cont)
    # ramps are unnamed stop vectors, not entry maps
    for (nm in cont) expect_null(names(out[[nm]]))
  })
})

test_that("a continuous palette drawn beside discrete ones spans its row", {
  # it used to contribute no entries and render as a blank line
  with_null_device({
    out <- energypal_show(c("carriers", "windatlas_speed"))
    expect_named(out, c("carriers", "windatlas_speed"))
    expect_length(out$windatlas_speed, length(energypal("windatlas_speed")))
  })
})

test_that("the comparison view aligns the same carrier across palettes", {
  with_null_device({
    out <- energypal_show(c("carriers", "eia", "owid"), label_style = "default")
    # EIA calls it Petroleum, OWID calls it Oil - same entry either way
    for (p in names(out)) expect_true("FossilOil" %in% names(out[[p]]), info = p)

    # ...and the axis labels come from the first palette that defines each id
    labs <- energypal:::.common_labels(c("carriers", "eia"), "default")
    expect_identical(unname(labs[["FossilOil"]]), "Oil")          # carriers wins
    # an entry only EPA has still gets a label, from EPA
    labs2 <- energypal:::.common_labels(c("carriers", "epa"), "default")
    expect_identical(unname(labs2[["Transportation"]]), "Transportation")
    expect_false("Transportation" %in% names(labs))
  })
})

test_that("every built-in palette can be drawn together", {
  with_null_device({
    out <- energypal_show(energypal_info()$name)
    expect_length(out, nrow(energypal_info()))
  })
})

test_that("display arguments are passed through to energypal", {
  with_null_device({
    expect_length(energypal_show("carriers", n = 5), 5)
    expect_true("Natural Gas" %in% names(energypal_show("carriers", label_style = "long")))
    expect_true("Anthracite" %in% names(energypal_show("carriers", include_subtypes = TRUE)))
  })
})

test_that("a user palette file can be drawn", {
  f <- tempfile(fileext = ".yml")
  energypal_write(energypal_create(c(Coal = "#2C2C2C", Solar = "#FFA500")), f)
  with_null_device({
    out <- energypal_show(file = f)
    expect_length(out, 2)
  })
})

test_that("graphics parameters are restored afterwards", {
  with_null_device({
    before <- graphics::par("mar")
    energypal_show("carriers")
    expect_equal(graphics::par("mar"), before)
  })
})

test_that("the nested view spans each carrier over its fuels", {
  skip_if_not_installed("nestedscales")
  grDevices::pdf(NULL)
  on.exit(grDevices::dev.off())
  x <- energypal_show_nested("costs")$costs
  inv <- x[x$frame == "carrier" & x$name == "Investment", ]
  expect_equal(c(inv$from, inv$to), c(1, 3))
  # a carrier without fuels spans the fuel column too
  expect_equal(x$span[x$frame == "carrier" & x$name == "FixedOM"], 2)

  # ordered within each level, so every group is one block
  y <- energypal_show_nested("carriers", order = "carbon_intensity")$carriers
  expect_identical(head(y$name[y$frame == "carrier"], 3),
                   c("FossilCoal", "FossilOil", "FossilGas"))
  expect_false(anyDuplicated(y$name[y$frame == "group"]) > 0)
  r <- energypal_show_nested("carriers", order = "carbon_intensity",
                             direction = -1)$carriers
  expect_identical(y$name[y$frame == "group"][1], "FossilFuels")
  expect_false(identical(r$name[r$frame == "group"][1], "FossilFuels"))

  # several palettes side by side
  z <- energypal_show_nested(c("combined_shades", "costs"))
  expect_named(z, c("combined_shades", "costs"))
  keep <- c("frame", "name", "from", "to")
  expect_identical(z[[2]][keep], x[keep])

  # columns: cut where a group starts, the cells returned unchanged
  w <- energypal_show_nested("combined_shades", ncol = 4)$combined_shades
  expect_identical(w[keep], z[[1]][keep])
  first <- .nested_breaks(w, 4)
  expect_length(first, 4)
  expect_true(all(first %in% w$from[w$frame == "group"]))
  # a palette with a single group is cut between the entries below it
  tech <- energypal_show_nested("technologies", ncol = 2)$technologies
  expect_length(.nested_breaks(tech, 2), 2)
  expect_identical(.nested_breaks(w, 1), 1L)
  expect_error(energypal_show_nested("costs", ncol = 0), "ncol")
})
