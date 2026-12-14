oklch <- function(x) farver::decode_colour(x, to = "oklch")

test_that("chroma is scaled at fixed lightness and hue", {
  got <- energypal_adjust("#4682B4", chroma = 1.25)
  a <- oklch("#4682B4")
  b <- oklch(got)
  expect_equal(unname(b[, "c"] / a[, "c"]), 1.25, tolerance = 0.02)
  expect_equal(unname(b[, "l"]), unname(a[, "l"]), tolerance = 0.005)
  expect_equal(unname(b[, "h"]), unname(a[, "h"]), tolerance = 1)
})

test_that("a target outside the gamut is capped, not clipped, and never muted", {
  cols <- unique(energypal("carriers", include_groups = TRUE, include_subtypes = TRUE))
  got <- energypal_adjust(cols, chroma = 1.5)
  a <- oklch(cols)
  b <- oklch(got)
  chromatic <- a[, "c"] > 0.04
  expect_true(all(b[, "c"] >= a[, "c"] - 0.002))
  dh <- abs(((b[chromatic, "h"] - a[chromatic, "h"]) + 180) %% 360 - 180)
  expect_lt(max(dh), 3)
  expect_identical(energypal_adjust("#FFD700", chroma = 2), "#FFD700")  # at the edge
})

test_that("greys stay grey; chroma 0 gives greys", {
  expect_identical(energypal_adjust(c("#808080", "#000000"), chroma = 1.5),
                   c("#808080", "#000000"))
  g <- energypal_adjust("#4682B4", chroma = 0)
  expect_lt(oklch(g)[, "c"], 0.005)
})

test_that("lightness shifts in OKLAB units", {
  got <- energypal_adjust("#4682B4", lightness = -0.05)
  expect_equal(unname(oklch(got)[, "l"] - oklch("#4682B4")[, "l"]), -0.05, tolerance = 0.01)
})

test_that("names, NA and alpha are kept; identity normalises to hex", {
  got <- energypal_adjust(c(gas = "#4682B480", none = NA, wind = "skyblue"),
                          chroma = 1.25)
  expect_named(got, c("gas", "none", "wind"))
  expect_true(is.na(got[["none"]]))
  expect_identical(substr(got[["gas"]], 8, 9), "80")
  expect_identical(unname(energypal_adjust(c("steelblue", NA))), c("#4682B4", NA))
})

test_that("bad arguments are refused", {
  expect_error(energypal_adjust("#4682B4", chroma = -1), "non-negative")
  expect_error(energypal_adjust("#4682B4", lightness = 2), "between -1 and 1")
  expect_error(energypal_colors("Coal", adjust = list(hue = 10)), "`adjust` must")
  expect_error(energypal_colors("Coal", adjust = 1.2), "`adjust` must")
})

test_that("energypal_colors applies adjust after gradients, not to unmapped", {
  src <- c("COAL1", "COAL2", "Natural Gas", "Flux Capacitor")
  base <- energypal_colors(src, gradient = TRUE, warn = FALSE)
  got <- energypal_colors(src, gradient = TRUE, warn = FALSE,
                          adjust = list(chroma = 1.25))
  expect_identical(got, stats::setNames(
    c(energypal_adjust(unname(base[1:3]), chroma = 1.25), "#999999"), src))
  # the palette itself is untouched
  expect_identical(energypal_colors("Natural Gas"), base["Natural Gas"])
})

test_that("the energypal.adjust option applies, and list() turns it off", {
  base <- energypal_colors(c("Natural Gas", "Wind"))
  boosted <- energypal_colors(c("Natural Gas", "Wind"), adjust = list(chroma = 1.25))
  op <- options(energypal.adjust = list(chroma = 1.25))
  on.exit(options(op), add = TRUE)
  expect_identical(energypal_colors(c("Natural Gas", "Wind")), boosted)
  expect_identical(energypal_colors(c("Natural Gas", "Wind"), adjust = list()), base)
})

test_that("the discrete scales take adjust, and fix the option when made", {
  skip_if_not_installed("ggplot2")
  d <- data.frame(x = 1:2, y = 1, s = c("Natural Gas", "Wind"))
  fills <- function(sc) {
    p <- ggplot2::ggplot(d, ggplot2::aes(x, y, fill = s)) + ggplot2::geom_col() + sc
    unique(ggplot2::layer_data(p)$fill)
  }
  boosted <- unname(energypal_colors(d$s, adjust = list(chroma = 1.25)))
  expect_identical(fills(scale_fill_energy(adjust = list(chroma = 1.25))), boosted)

  op <- options(energypal.adjust = list(chroma = 1.25))
  sc <- scale_fill_energy()
  options(op)
  expect_identical(fills(sc), boosted)
})

test_that("energypal() adjusts discrete colours and continuous stops", {
  base <- energypal("carriers")
  expect_identical(energypal("carriers", adjust = list(chroma = 1.25)),
                   energypal_adjust(base, chroma = 1.25))
  stops <- energypal("windatlas")
  expect_identical(energypal("windatlas", adjust = list(chroma = 1.25)),
                   energypal_adjust(stops, chroma = 1.25))
  expect_identical(energypal("windatlas", n = 7, adjust = list(lightness = -0.05)),
                   energypal_adjust(energypal("windatlas", n = 7), lightness = -0.05))
  # the table keeps the original colours whatever the option
  op <- options(energypal.adjust = list(chroma = 1.25))
  on.exit(options(op), add = TRUE)
  expect_identical(energypal("carriers"), energypal_adjust(base, chroma = 1.25))
  expect_identical(energypal("carriers", adjust = list()), base)
  tab <- energypal_table("carriers", include_groups = FALSE)
  expect_identical(tab$color[match(names(base), tab$name)], unname(base))
})

test_that("the continuous and binned scales take adjust", {
  skip_if_not_installed("ggplot2")
  d <- data.frame(x = 1:3, y = 1, v = c(2, 8, 30))
  fills <- function(sc) {
    p <- ggplot2::ggplot(d, ggplot2::aes(x, y, fill = v)) + ggplot2::geom_tile() + sc
    ggplot2::layer_data(p)$fill
  }
  want <- energypal_adjust(fills(scale_fill_energy_b()), chroma = 1.25)
  expect_identical(fills(scale_fill_energy_b(adjust = list(chroma = 1.25))), want)

  op <- options(energypal.adjust = list(chroma = 1.25))
  sc_b <- scale_fill_energy_b()
  sc_c <- scale_fill_energy_c()
  options(op)
  expect_identical(fills(sc_b), want)
  expect_false(identical(fills(sc_c), fills(scale_fill_energy_c())))
  expect_identical(fills(sc_c), fills(scale_fill_energy_c(adjust = list(chroma = 1.25))))
})

test_that("the displays draw adjusted colours", {
  f <- tempfile(fileext = ".pdf")
  grDevices::pdf(f)
  on.exit({ grDevices::dev.off(); unlink(f) }, add = TRUE)
  shown <- energypal_show("carriers", adjust = list(chroma = 1.25))
  expect_identical(shown, energypal("carriers", label_style = "default",
                                    adjust = list(chroma = 1.25)))
  cells <- energypal_show_nested("carriers", adjust = list(chroma = 1.25))$carriers
  plain <- energypal_show_nested("carriers")$carriers
  expect_identical(cells$color, energypal_adjust(plain$color, chroma = 1.25))
})
