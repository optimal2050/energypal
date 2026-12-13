# Give every "Other..." entry the lightest shade of its family.
#
# Usage (from the package root):
#   Rscript tools/palettes/shade_other.R
#
# In carriers.yml and processes.yml, an entry whose name begins with "Other"
# and that is written on one line with its colour - a subtype, or a branch
# directly beneath its sector - takes its parent's hue, paler and a clear step
# lighter than the lightest of its siblings, so the remainder of a family
# reads as its palest member and not as the family itself.

suppressMessages(pkgload::load_all(".", quiet = TRUE))
hex <- '"#[0-9A-Fa-f]{6}"'
colour_at <- function(line) toupper(gsub('"', "", regmatches(line, regexpr(hex, line))))
lighter <- function(parent, siblings, step = 0.13, fade = 0.6) {
  lab <- farver::decode_colour(parent, to = "oklab")
  top <- max(farver::decode_colour(c(parent, siblings), to = "oklab")[, 1])
  lab[1, 1] <- min(0.96, top + step)
  # paler as well as lighter: a bright family has little lightness left
  lab[1, 2:3] <- lab[1, 2:3] * fade
  toupper(farver::encode_colour(lab, from = "oklab"))
}
n <- 0L
for (nm in c("carriers", "processes")) {
  f <- file.path("inst", "extdata", "palettes", paste0(nm, ".yml"))
  lines <- readLines(f, warn = FALSE)
  blank <- !nzchar(trimws(lines))
  indent <- nchar(sub("^( *).*$", "\\1", lines))
  coloured <- grepl(paste0("^ +[A-Za-z][A-Za-z0-9_]*: *(\\{.*)?", hex), lines)
  for (k in which(coloured & grepl("^ +Other[A-Za-z]*:", lines))) {
    d <- indent[k]
    # the lines that open and close the block of siblings
    up <- k - 1L
    while (up > 0L && (blank[up] || indent[up] >= d)) up <- up - 1L
    down <- k + 1L
    while (down <= length(lines) && (blank[down] || indent[down] >= d)) down <- down + 1L
    if (up < 1L) next
    block <- seq(up + 1L, down - 1L)
    siblings <- block[coloured[block] & indent[block] == d & block != k &
                        !grepl("^ +Other[A-Za-z]*:", lines[block])]
    # the parent's colour: beside `subtypes:`, or at the head of the block
    own <- grepl("^ +_color:", lines)
    at <- if (grepl("^ +subtypes:\\s*$", lines[up])) {
      max(which(own & seq_along(lines) < up & indent == indent[up]))
    } else {
      block[own[block] & indent[block] == d][1L]
    }
    if (!length(at) || is.na(at) || !is.finite(at)) next
    new <- lighter(colour_at(lines[at]),
                   vapply(siblings, function(i) colour_at(lines[i]), character(1)))
    was <- lines[k]
    lines[k] <- sub(hex, paste0('"', new, '"'), lines[k])
    n <- n + (was != lines[k])
  }
  con <- file(f, open = "wb")
  writeLines(lines, con, sep = "\n")
  close(con)
  energypal_validate(f, name = nm)
}
cat(n, "entries reshaded\n")
