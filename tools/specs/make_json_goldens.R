# =========================================================================== #
# make_json_goldens.R -- cross-language goldens for the Python port.
#
# Usage (from the package root):
#   Rscript tools/specs/make_json_goldens.R
#
# Loads energypal from SOURCE and writes specs/json/<topic>.json: each case is
# a call and its result, with every warning and error message. Palettes are
# the shipped ones plus specs/fixtures/*.yml, passed by relative path, so the
# Python replay runs from the repository root too.
# =========================================================================== #

suppressMessages(pkgload::load_all(".", quiet = TRUE, export_all = FALSE))
out_dir <- file.path("specs", "json")
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)
fx <- function(f) file.path("specs", "fixtures", paste0(f, ".yml"))
ns <- asNamespace("energypal")

vec <- function(x) I(as.character(x))
rows <- function(df) {
  df <- as.data.frame(df)
  if (nrow(df) == 0L) return(I(list()))
  lapply(seq_len(nrow(df)), function(i) {
    lapply(as.list(df[i, , drop = FALSE]), function(v) {
      if (is.factor(v)) as.character(v) else as.vector(v)
    })
  })
}
prov <- function(df) {
  out <- lapply(df, function(col) {
    a <- attributes(col)[c("note", "source", "url", "unit")]
    a <- a[!vapply(a, is.null, logical(1))]
    if (length(a)) a
  })
  out[!vapply(out, is.null, logical(1))]
}
encode <- function(v) {
  if (is.null(v)) return(list(kind = "null"))
  if (is.data.frame(v)) {
    return(list(kind = "table", value = rows(v), columns = vec(names(v)),
                prov = prov(v)))
  }
  if (is.character(v) && !is.null(names(v))) {
    return(list(kind = "named", value = vec(unname(v)), names = vec(names(v))))
  }
  if (is.character(v)) return(list(kind = "character", value = vec(v)))
  if (is.logical(v)) return(list(kind = "logical", value = I(v)))
  if (is.list(v)) return(list(kind = "list", value = unclass(v)))
  stop("cannot encode ", class(v)[1])
}
run <- function(expr) {
  w <- character()
  r <- withCallingHandlers(
    tryCatch(list(error = FALSE, value = expr),
             error = function(e) list(error = TRUE, message = conditionMessage(e))),
    warning = function(cnd) {
      w <<- c(w, conditionMessage(cnd))
      invokeRestart("muffleWarning")
    },
    message = function(cnd) invokeRestart("muffleMessage"))
  if (!r$error) r$value <- encode(r$value)
  c(r, list(warnings = vec(w)))
}
enc_arg <- function(a) {
  if (is.character(a) && !is.null(names(a))) {
    return(list(named = list(names = vec(names(a)), value = vec(unname(a)))))
  }
  if (is.character(a) && length(a) != 1L) return(vec(a))
  a
}
cases <- list()
# Dotted formals: R partial-matches named arguments against formals before `...`.
call <- function(.topic, .fn, ...) {
  a <- list(...)
  energypal:::.cache_clear()
  r <- run(do.call(get(.fn), a))
  cases[[.topic]][[length(cases[[.topic]]) + 1L]] <<- c(
    list(fn = .fn, args = lapply(a, enc_arg)), r)
}

# helpers replayed by name in Python
reg_call <- function(.regs, .fn, ...) {
  on.exit(rm(list = intersect(names(.regs), ls(ns$.energypal_registry)),
             envir = ns$.energypal_registry))
  for (nm in names(.regs)) energypal_register(nm, .regs[[nm]])
  do.call(get(.fn), list(...))
}
write_text <- function(pal, ...) {
  f <- tempfile(fileext = ".yml")
  on.exit(unlink(f))
  energypal_write(if (is.list(pal) && !is.null(pal$colors)) pal else pal, f)
  paste(readLines(f), collapse = "\n")
}
create_write <- function(x, ...) write_text(energypal_create(x, ...))
ramp <- function(colours, n) grDevices::colorRampPalette(colours)(n)
# the row sequence of a table, where only the order is under test
table_names <- function(...) energypal_table(...)$name
# the levels of a sorted factor
sort_levels <- function(...) levels(energypal_sort(...))

# ---- palette store, extends, validation --------------------------------------- #

for (p in c("carriers", "eia", "epa", "ipcc", "owid", "processes",
            "windatlas_speed", "solaratlas_ghi", "windatlas", "solaratlas")) {
  call("spec", "energypal_spec", p)
}
call("spec", "energypal_spec", file = fx("mine"))
call("spec", "energypal_spec", file = fx("flat"))
call("spec", "energypal_spec", file = fx("nope"))
call("spec", "energypal_spec", "nope")
call("spec", "energypal_spec", c("a", "b"))
call("spec", "reg_call", list(circ_a = fx("circ_a"), circ_b = fx("circ_b")),
     "energypal_spec", "circ_a")
call("spec", "reg_call", list(mine = fx("mine")), "energypal_spec", "mine")
call("spec", "reg_call", list(mine = fx("mine")), "energypal_info")
call("spec", "reg_call", list(flat = fx("bad")), "energypal_spec", "flat")
call("spec", "energypal_info")
call("spec", "energypal_info", family = "windatlas")
call("spec", "energypal_info", family = "nope")
call("spec", "energypal_validate_families")
for (f in c("bad", "flat", "mine", "props", "cont", "notype", "badcont")) {
  call("spec", "energypal_validate", fx(f))
  call("spec", "energypal_validate", fx(f), strict = FALSE)
}
call("spec", "energypal_validate", fx("flat"), name = "other", strict = FALSE)
call("spec", "energypal_validate", "not a palette")
call("spec", "energypal_create", c(Coal = "#000000", Gas = "#4682B4"), name = "x",
     title = "X palette", extends = "carriers")
call("spec", "energypal_create", c(Coal = "#000000", Gas = "blue"))
call("spec", "energypal_create", c("#000000"))
call("spec", "create_write", c(Coal = "#000000", `Natural Gas` = "#4682B4"),
     name = "x", title = "A title: with punctuation")
call("spec", "write_text", c(Coal = "#000000"))
call("spec", "write_text", energypal_spec(file = fx("flat")))

# ---- tables and colours -------------------------------------------------------- #

for (p in c("carriers", "eia", "epa", "ipcc", "owid", "processes",
            "windatlas_speed", "solaratlas_pvout")) {
  call("table", "energypal_table", p)
}
call("table", "energypal_table", "carriers", include_groups = FALSE)
call("table", "energypal_table", "windatlas", direction = -1)
call("table", "energypal_table", file = fx("props"))
call("table", "energypal_table", file = fx("cont"))
call("table", "energypal_table", file = fx("mine"))
call("table", "energypal_table", file = fx("notype"))
for (p in c("carriers", "eia", "owid", "processes")) {
  call("palette", "energypal", p)
}
call("palette", "energypal", "carriers", include_groups = TRUE,
     include_subtypes = TRUE)
call("palette", "energypal", "carriers", include_subtypes = TRUE,
     include_carriers = FALSE, label_style = "short")
call("palette", "energypal", "carriers", include_groups = TRUE, label_style = "long")
call("palette", "energypal", "carriers", include_groups = TRUE,
     label_style = "default", unique_names = FALSE)
call("palette", "energypal", "carriers", include_groups = TRUE, label_style = "def")
call("palette", "energypal", "carriers", label_style = "nope")
call("palette", "energypal", "carriers", n = 4)
call("palette", "energypal", "carriers", n = 400)
call("palette", "energypal", "carriers", n = 0)
call("palette", "energypal", "eia", drop_na_colors = FALSE, include_groups = TRUE)
call("palette", "energypal", "carriers", order = "carbon_intensity")
call("palette", "energypal", "carriers", order = "carbon_intensity", direction = -1)
for (n in c(1, 2, 7, 31, 64)) call("palette", "energypal", "windatlas", n = n)
call("palette", "energypal", "windatlas", direction = -1)
call("palette", "energypal", "solaratlas", n = 10, direction = -1)
call("palette", "energypal", file = fx("cont"), n = 9)
call("palette", "energypal", file = fx("flat"), label_style = "short")
call("palette", "energypal", "carriers", include_groups = TRUE, include_subtypes = TRUE,
     adjust = list(chroma = 1.25))
call("palette", "energypal", "processes", label_style = "long",
     adjust = list(chroma = 0.8, lightness = 0.05))
call("palette", "energypal", "windatlas", adjust = list(chroma = 1.25))
call("palette", "energypal", "solaratlas_pvout", n = 9, direction = -1,
     adjust = list(lightness = -0.05))
call("palette", "energypal", "carriers", adjust = list(chroma = "a lot"))
set.seed(7)
hexes <- sprintf("#%02X%02X%02X", sample(0:255, 60, TRUE), sample(0:255, 60, TRUE),
                 sample(0:255, 60, TRUE))
for (n in c(1, 2, 3, 6, 11, 100, 257)) call("palette", "ramp", hexes[1:9], n)
call("palette", "ramp", c("red", "steelblue", "#00FF00"), 6)
call("palette", "ramp", "#123456", 4)

# ---- matching ------------------------------------------------------------------- #

labels <- c("Coal", "coal", "COAL1", "Coal_Plant_2", "Natural Gas", "nat gas", "NG",
            "Solar PV", "SOLAR_NY", "wind onshore", "Onshore Wind", "Hydro", "hydro",
            "Nuclear", "Other", "geothermal", "Geothermal", "boiler", "Biomass",
            "Bio gas", "biogas", "Oil", "Petroleum", "Lignite", "Anthracite",
            "Fossil Fuels", "Hydrogen", "Battery", "pumped hydro", "unknown thing",
            "", NA, "Coal", "WIND", "Wnd", "Sollar", "Gass", "The Solar Farm",
            "my coal plant", "Gas_peaker", "XGeothermalX")
for (p in c("carriers", "eia", "epa", "ipcc", "owid", "processes")) {
  call("match", "energypal_match", labels, p)
}
call("match", "energypal_match", labels, "carriers", method = c("exact", "alias"))
call("match", "energypal_match", labels, "carriers", method = "fuzzy",
     max_distance = 0.2)
call("match", "energypal_match", labels, "carriers", case_sensitive = TRUE)
call("match", "energypal_match", labels, "eia", warn = FALSE,
     include_full_palette = TRUE)
call("match", "energypal_match", labels, "carriers", method = "nope")
call("match", "energypal_match", character(), "carriers")
call("match", "energypal_match", c("Wind", "W", "onshore", "unk", "Unknown", "Gas"),
     file = fx("flat"))
call("match", "energypal_match", c("Coal", "Hard", "Fossil", "gas"),
     file = fx("props"))
call("match", "energypal_match", c("methane gas", "Hydrogen2", "Lignite", "coal"),
     file = fx("mine"))
# names that differ only in case
call("match", "energypal_match", c("Hydro", "hydro", "HYDRO"), file = fx("cased"))
call("match", "energypal_colors", labels, "carriers", warn = FALSE)
call("match", "energypal_colors", labels, "owid", unmapped_color = "#FF00FF",
     warn = FALSE)
call("match", "energypal_colors", c("COAL1", "COAL2", "COAL_OLD", "Gas", "gas 2",
                                    "Solar", "solar_b", "solar_c", "Nuclear",
                                    "Nuclear 2"), "carriers", gradient = TRUE)
call("match", "energypal_colors", c("COAL1", "COAL2", "COAL_OLD", "Solar", "solar_b",
                                    "solar_c", "Other", "Other2"), "carriers",
     gradient = TRUE, along = "chroma", spread = 0.2)
call("match", "energypal_colours", c("Wind", "Wind 2"), "carriers", gradient = TRUE,
     along = "nope")
# backup palettes
bk <- c("Coal", "Oil", "Natural Gas", "Bioenergy", "Solar", "Hydro", "Nuclear", "Wind",
        "Other", "Flux")
call("match", "energypal_match", bk, "ipcc", backup_palette = c("epa_generation", "carriers"))
call("match", "energypal_match", bk, "pypsa", backup_palette = "carriers",
     include_full_palette = TRUE)
call("match", "energypal_colors", c("Wind", "Wind 2", "Coal", "Flux"), "ipcc",
     backup_palette = "carriers", gradient = TRUE)
call("match", "energypal_colors", labels, "carriers", warn = FALSE,
     adjust = list(chroma = 1.25))
call("match", "energypal_colors", c("COAL1", "COAL2", "Gas", "Flux"), "carriers",
     gradient = TRUE, warn = FALSE, adjust = list(chroma = 1.4, lightness = -0.05))
call("match", "energypal_colors", c("Coal", "Wind"), adjust = list())
call("match", "energypal_colors", c("Coal", "Wind"), adjust = list(hue = 10))
# precise stages of the backups before loose stages of the palette
bal <- c("Coal", "Trade", "Crude", "Imports", "Battery", "Storage", "Flux")
call("match", "energypal_match", bal, "carriers", backup_palette = "processes")
call("match", "energypal_match", bal, "carriers", backup_palette = "processes",
     method = c("alias", "fuzzy"))

# ---- orderings and gradients ---------------------------------------------------- #

for (o in c("carbon_intensity", "dispatchability", "merit_order", "renewability",
            "spec", "alpha", "hue", "lightness", "chroma")) {
  call("order", "table_names", "carriers", order = o)
}
call("order", "table_names", "carriers", order = c("Wind", "Solar", "FossilCoal"))
call("order", "table_names", "carriers", order = "Nuclear")
call("order", "table_names", "processes", order = "hue", direction = -1)
call("order", "table_names", "eia", order = "carbon_intensity",
     include_groups = FALSE)
call("order", "table_names", file = fx("props"), order = "intensity")
call("order", "table_names", file = fx("props"), order = "origin")
call("order", "table_names", file = fx("props"), order = "bare")
call("order", "table_names", file = fx("props"), order = "curated")
call("order", "table_names", file = fx("props"), order = "name")
for (p in c("carriers", "eia", "processes")) call("order", "energypal_orders", p)
call("order", "energypal_orders", file = fx("props"))
srt <- c("Wind", "Coal", "Natural Gas", "Solar", "Coal", "Flux", "Other", "nat gas")
call("order", "sort_levels", srt, "carbon_intensity")
call("order", "sort_levels", srt, "merit_order", direction = -1)
call("order", "sort_levels", srt, "alpha")
call("order", "sort_levels", "Solar", c("Wind", "Solar"))
call("order", "sort_levels", c("Fuel", "Investment", "Fixed O&M", "CO2", "annuity"),
     "cost_structure", palette = "costs")
call("order", "sort_levels", c(srt, "Battery", "Storage", "Imports", "Trade"),
     "firmness", backup_palette = "processes", direction = -1)
call("order", "sort_levels", c(srt, "Battery", "Imports"), "alpha",
     backup_palette = "processes")
grads <- c("#FFA500", "#FFD700", "#FFFFFF", "#000000", "#808080", "#2C2C2C",
           "#4682B4", "#00FF00", "steelblue", hexes[1:12])
for (g in grads) {
  for (n in c(2, 3, 5, 9)) {
    call("gradient", "energypal_gradient", g, n = n)
    call("gradient", "energypal_gradient", g, n = n, along = "chroma")
  }
}
call("gradient", "energypal_gradient", "#FFA500", n = 1)
call("gradient", "energypal_gradient", "#FFA500", n = 4, spread = 0.3)
call("gradient", "energypal_gradient", "#FFA500", n = 40, spread = 0.02,
     along = "chroma")
call("gradient", "energypal_gradient", c("#FFA500", "#000000"))
call("gradient", "energypal_gradient", "#FFA500", n = 0)
call("gradient", "energypal_gradient", "#FFA500", along = "hue")

# chroma and lightness adjustment
pal_cols <- unique(c(energypal("carriers", include_groups = TRUE, include_subtypes = TRUE),
                     energypal("processes", include_groups = TRUE, include_subtypes = TRUE)))
for (f in c(0, 0.7, 1.25, 1.5, 3)) {
  call("gradient", "energypal_adjust", unname(pal_cols), chroma = f)
}
for (l in c(-0.1, 0.05)) {
  call("gradient", "energypal_adjust", unname(pal_cols), lightness = l)
  call("gradient", "energypal_adjust", unname(pal_cols), chroma = 1.25, lightness = l)
}
call("gradient", "energypal_adjust", c(grads, hexes), chroma = 1.25)
call("gradient", "energypal_adjust", c(gas = "#4682B480", none = NA, wind = "skyblue"),
     chroma = 1.25)
call("gradient", "energypal_adjust", c("steelblue", NA, "#4682B4FF"))
call("gradient", "energypal_adjust", "#FFFFFF", lightness = 0.1)
call("gradient", "energypal_adjust", "#4682B4", chroma = -1)
call("gradient", "energypal_adjust", "#4682B4", lightness = 2)

for (topic in names(cases)) {
  jsonlite::write_json(
    list(generated_by = paste("energypal", packageVersion("energypal"), "+ farver",
                              packageVersion("farver"), "+", R.version.string),
         cases = cases[[topic]]),
    file.path(out_dir, paste0(topic, ".json")),
    auto_unbox = TRUE, digits = NA, null = "null", na = "null", pretty = FALSE)
  cat("wrote", file.path(out_dir, paste0(topic, ".json")), length(cases[[topic]]),
      "cases\n")
}
