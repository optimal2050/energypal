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

test_that("palettes can be drawn on rows of their own, in their own words", {
  with_null_device({
    out <- energypal_show(c("eia", "pypsa"), layout = "rows")
    expect_named(out, c("eia", "pypsa"))
    # no shared columns to key on, so each palette keeps its labels
    expect_identical(out$eia, energypal("eia", label_style = "default"))
    expect_identical(out$pypsa, energypal("pypsa", label_style = "default"))
    one <- energypal_show("eia", layout = "rows", ncol = 4, label_style = "id")
    expect_identical(one, energypal("eia"))
    expect_error(energypal_show("windatlas_speed", layout = "rows"), "continuous")
    expect_error(energypal_show("eia", layout = "rows", ncol = 0), "ncol")
    expect_error(energypal_show("eia", layout = "columns"), "should be one of")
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
    expect_identical(unname(labs[["FossilOil"]]), "Oil and Oil Products")          # carriers wins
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

test_that("the nested view spans each carrier over its types", {
  skip_if_not_installed("nestedscales")
  grDevices::pdf(NULL)
  on.exit(grDevices::dev.off())
  x <- energypal_show_nested("costs")$costs
  inv <- x[x$frame == "carrier" & x$name == "Investment", ]
  expect_equal(c(inv$from, inv$to), c(1, 3))
  # a carrier without types spans the type column too
  expect_equal(x$span[x$frame == "carrier" & x$name == "FixedOM"], 2)

  # ordered within each level, so every group is one block
  y <- energypal_show_nested("carriers", order = "carbon_intensity")$carriers
  expect_identical(head(y$name[y$frame == "carrier"], 3),
                   c("FossilCoal", "FossilOil", "FossilGas"))
  expect_false(anyDuplicated(y$name[y$frame == "category"]) > 0)
  r <- energypal_show_nested("carriers", order = "carbon_intensity",
                             direction = -1)$carriers
  expect_identical(y$name[y$frame == "category"][1], "FossilFuels")
  expect_false(identical(r$name[r$frame == "category"][1], "FossilFuels"))

  # several palettes side by side
  z <- energypal_show_nested(c("carriers", "costs"))
  expect_named(z, c("carriers", "costs"))
  keep <- c("frame", "name", "from", "to")
  expect_identical(z[[2]][keep], x[keep])

  # columns: cut where a group starts, the cells returned unchanged
  w <- energypal_show_nested("carriers", ncol = 4)$carriers
  expect_identical(w[keep], energypal_show_nested("carriers")$carriers[keep])
  first <- .nested_breaks(w, 4)
  expect_gt(length(first), 1)
  expect_lte(length(first), 4)
  expect_identical(attr(w, "frames"), c("category", "carrier", "type"))
  expect_true(all(first %in% w$from[w$frame == "category"]))
  # no group is split between two columns
  grp <- w[w$frame == "category", ]
  last <- c(first[-1] - 1L, attr(w, "rows"))
  expect_true(all(vapply(seq_len(nrow(grp)), function(i)
    any(grp$from[i] >= first & grp$to[i] <= last), logical(1))))
  tech <- energypal_show_nested("processes", ncol = 3)$processes
  expect_true(all(.nested_breaks(tech, 3) %in%
                    tech$from[tech$frame == attr(tech, "frames")[1]]))
  expect_identical(.nested_breaks(w, 1), 1L)
  expect_error(energypal_show_nested("costs", ncol = 0), "ncol")
})

test_that("a nested chart ends in the entries of a linked palette", {
  # processes name their carrier: one carrier cell over the rows of each
  tech <- .nested_cells("processes", NULL, 1, "default", link = "carriers")
  expect_identical(attr(tech, "frames"),
                   c("sector", "process", "variant", "carrier"))
  coal <- tech[tech$frame == "process" & tech$name == "CoalFired", ]
  car <- tech[tech$frame == "carrier" & tech$from == coal$from, ]
  expect_identical(c(car$name, car$to), c("FossilCoal", as.character(coal$to)))
  expect_identical(car$color,
                   energypal_table("carriers")$color[
                     energypal_table("carriers")$name == "FossilCoal"])
  # a process that names no carrier has no cell in the last column
  stg <- tech[tech$frame == "process" & tech$name == "Storage", ]
  expect_false(any(tech$frame == "carrier" & tech$from >= stg$from &
                     tech$to <= stg$to))
  # the tree itself is as it is without the link
  plain <- .nested_cells("processes", NULL, 1, "default")
  keep <- c("frame", "span", "name", "from", "to")
  expect_equal(tech[tech$frame != "carrier", keep], plain[keep],
               ignore_attr = TRUE)

  # carriers are named by processes: the same link, read the other way
  car <- .nested_cells("carriers", NULL, 1, "default", link = "processes")
  expect_identical(attr(car, "frames"),
                   c("category", "carrier", "type", "processes"))
  tab <- energypal_table("processes")
  coal <- car[car$frame == "carrier" & car$name == "FossilCoal", ]
  linked <- car[car$frame == "processes" & car$from >= coal$from &
                  car$to <= coal$to, ]
  expect_identical(linked$name, tab$name[which(tab$carrier == "FossilCoal")])
  # together they fill the rows of the carrier, none overlapping
  expect_identical(linked$from[1], coal$from)
  expect_identical(linked$to[nrow(linked)], coal$to)
  expect_true(all(linked$from[-1] == linked$to[-nrow(linked)] + 1L))
  # one leaf, several processes: the carrier is given their rows
  heat <- car[car$frame == "carrier" & car$name == "Heat", ]
  n_heat <- sum(tab$carrier == "Heat", na.rm = TRUE)
  expect_gt(n_heat, 1)
  expect_equal(heat$to - heat$from + 1L, n_heat)
  expect_equal(attr(car, "rows"), max(car$to))

  expect_error(.nested_cells("costs", NULL, 1, "default", link = "carriers"),
               "no link between")
  expect_error(energypal_show_nested("carriers", link = c("a", "b")), "one palette")
})

test_that("a palette of groups and their entries has two columns", {
  f <- tempfile(fileext = ".yml")
  writeLines(c("meta:", "  name: two", "  levels: [group, sector]", "colors:",
               "  North:", '    _color: "#1B4F72"', '    Hill: "#2E86C1"',
               '    Lake: "#85C1E9"',
               "  South:", '    _color: "#7B241C"', '    Coast: "#CB4335"'), f)
  energypal_register("two", f)
  on.exit(rm("two", envir = .energypal_registry), add = TRUE)
  x <- .nested_cells("two", NULL, 1, "default")
  expect_identical(attr(x, "frames"), c("group", "sector"))
  expect_setequal(x$name, c("North", "Hill", "Lake", "South", "Coast"))
  expect_true(all(x$span == 1L))
})

test_that("a nested chart has a column for every level of a deeper palette", {
  f <- test_path("..", "..", "specs", "fixtures", "cased.yml")
  skip_if_not(file.exists(f))
  energypal_register("deep4", f)
  on.exit(rm("deep4", envir = .energypal_registry), add = TRUE)
  x <- .nested_cells("deep4", NULL, 1, "default")
  expect_identical(attr(x, "frames"), c("group", "carrier", "type", "level 4"))
  expect_identical(x$name, c("Water", "Hydro", "hydro", "Seasonal"))
  expect_true(all(x$span == 1L))
})
