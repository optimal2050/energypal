# Give each process the colour of the carrier it runs on.
#
# Usage (from the package root):
#   Rscript tools/palettes/link_processes.R
#
# Rewrites the `_color` of every entry of processes.yml that names a
# `_carrier`: the colour of that entry of the carriers palette, or, where
# several processes of one sector share a carrier, lightness steps of it.
# The colour is what links a chart by process to a chart by carrier. Run
# after a colour changes in carriers.yml.

suppressMessages(pkgload::load_all(".", quiet = TRUE))
f <- file.path("inst", "extdata", "palettes", "processes.yml")
lines <- readLines(f, warn = FALSE)
carriers <- energypal_table("carriers", include_groups = TRUE)
colour_of <- stats::setNames(toupper(carriers$color), carriers$name)

steps_of <- function(color, n, step = 0.08) {
  if (n == 1L) return(color)
  lab <- farver::decode_colour(color, to = "oklab")
  width <- step * (n - 1)
  from <- min(max(lab[1, 1] - width / 2, 0.25), 0.85 - width)
  vapply(seq(from, from + width, length.out = n), function(l) {
    m <- lab
    m[1, 1] <- l
    toupper(farver::encode_colour(m, from = "oklab"))
  }, character(1))
}

# entries: a key at four spaces, its family the last key at two
key <- grepl("^    [A-Za-z][A-Za-z0-9_]*:\\s*$", lines)
fam <- grepl("^  [A-Za-z][A-Za-z0-9_]*:\\s*$", lines)
family <- cumsum(fam)
link <- regmatches(lines, regexpr("(?<=^      _carrier: )\\S+", lines, perl = TRUE))
at <- grep("^      _carrier: ", lines)
node <- vapply(at, function(i) max(which(key & seq_along(lines) < i)), integer(1))
unknown <- setdiff(link, names(colour_of))
if (length(unknown)) stop("no such carrier: ", paste(unknown, collapse = ", "))

n <- 0L
for (g in unique(paste(family[node], link))) {
  i <- which(paste(family[node], link) == g)
  cols <- steps_of(colour_of[[link[i[1]]]], length(i))
  for (k in seq_along(i)) {
    j <- node[i[k]] + 1L
    if (!grepl("^      _color: ", lines[j])) stop("no `_color` under ", lines[node[i[k]]])
    new <- sub('"#[0-9A-Fa-f]{6}"', paste0('"', cols[k], '"'), lines[j])
    n <- n + (new != lines[j])
    lines[j] <- new
  }
}
con <- file(f, open = "wb")
writeLines(lines, con, sep = "\n")
close(con)
energypal_validate(f, name = "processes")
cat(sprintf("%d linked processes, %d colours changed\n", length(at), n))
