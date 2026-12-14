# =========================================================================== #
# python_data.R -- export data for the Python package.
#
# Usage (from the package root):
#   Rscript tools/python_data.R
#
# Writes python/src/energypal/data/:
#   owid_energy_mix.json  -- data/owid_energy_mix.rda, column-wise, NA as null;
#   r_colours.json        -- R's named colours, which farver and grDevices
#                            accept wherever a hex code is expected.
# The palettes themselves are read from inst/extdata/palettes/.
# =========================================================================== #

out_dir <- file.path("python", "src", "energypal", "data")
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)
write <- function(x, name) {
  jsonlite::write_json(x, file.path(out_dir, paste0(name, ".json")),
                       auto_unbox = TRUE, digits = NA, null = "null",
                       na = "null", pretty = FALSE)
  cat("wrote", file.path(out_dir, paste0(name, ".json")), "\n")
}

load(file.path("data", "owid_energy_mix.rda"))
m <- attr(owid_energy_mix, "metadata")
write(list(
  columns = lapply(as.data.frame(owid_energy_mix), I),
  types = lapply(as.data.frame(owid_energy_mix), function(c) class(c)[1]),
  metadata = list(snapshot_date = format(m$snapshot_date),
                  source_url = m$source_url, countries = I(m$countries),
                  years = I(m$years), license = m$license)
), "owid_energy_mix")

cols <- grDevices::colors()
rgb <- grDevices::col2rgb(cols)
write(stats::setNames(lapply(seq_along(cols), function(i) I(unname(rgb[, i]))),
                      cols), "r_colours")
