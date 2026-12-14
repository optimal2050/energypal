## Palette display
#
# Two views, chosen by how many palettes are asked for:
#   one palette   -> a vertical list, swatch + name + hex, so long identifiers
#                    like HydrogenDerivatives stay readable
#   many palettes -> aligned rows, one per palette, sharing a column per entry,
#                    so the same carrier can be compared down the page
# and a third on request (layout = "rows"): each palette on rows of its own,
# a swatch per entry with the palette's own label underneath.

#' Plot energy palettes
#'
#' Draws the colours of a palette. Given several palette names, it draws them
#' as aligned rows, one row per palette and one column per entry, which shows
#' how published colour schemes differ. With `layout = "rows"`, each discrete
#' palette is drawn on rows of its own instead: a swatch per entry, with the
#' label the palette gives it underneath.
#'
#' @param palette Palette name, or a character vector of names to compare.
#'   Defaults to the `energypal.palette` option, or `"carriers"`. Pass
#'   `energypal_info()$name` to draw every palette.
#' @param n Number of colours to show from each palette. `NULL` shows all.
#' @param file Path to a palette file, taking precedence over `palette`.
#'   Only meaningful for a single palette.
#' @param label_style How to label entries: `"default"`, `"id"`, `"short"` or
#'   `"long"`. See [energypal()].
#' @param include_groups,include_subtypes Passed to [energypal()]; both `FALSE`
#'   by default, matching the plotting palette.
#' @param show_hex Logical; show the hex code alongside the name in the
#'   single-palette view (default `TRUE`).
#' @param layout `"auto"` (default) draws a vertical list for one palette and
#'   aligned rows for several. `"rows"` draws each discrete palette on rows of
#'   its own, labelled in its own words.
#' @param adjust Optional list with `chroma` and/or `lightness`, applied to the
#'   colours drawn by [energypal_adjust()]. `NULL` (default) uses the
#'   `energypal.adjust` option; `list()` shows the palette as published.
#' @param ncol With `layout = "rows"`, the number of swatches in a row; a
#'   palette with more entries continues on further rows. `NULL` (default)
#'   takes as many as fit at a readable width.
#'
#' @return Invisibly, the palette(s) drawn: a named colour vector for a single
#'   palette, or a named list of them.
#' @examples
#' energypal_show("carriers")
#'
#' # Compare published schemes
#' energypal_show(c("carriers", "eia", "ipcc", "owid"))
#'
#' # Published schemes one by one, each in its own words
#' energypal_show(c("eia", "ipcc", "owid"), layout = "rows")
#'
#' # Everything the package ships
#' energypal_show(energypal_info()$name)
#' @seealso [energypal()] for the colours themselves, [energypal_info()] for
#'   the list of palettes.
#' @export
energypal_show <- function(palette = NULL,
                           n = NULL,
                           file = NULL,
                           label_style = c("default", "id", "short", "long"),
                           include_groups = FALSE,
                           include_subtypes = FALSE,
                           show_hex = TRUE,
                           layout = c("auto", "rows"),
                           ncol = NULL,
                           adjust = NULL) {
  label_style <- match.arg(label_style)
  layout <- match.arg(layout)
  adjust <- .resolve_adjust(adjust)
  if (is.null(palette) && is.null(file)) palette <- getOption("energypal.palette", "carriers")

  if (layout == "rows") {
    if (!is.null(ncol) && (length(ncol) != 1L || is.na(ncol) || ncol < 1 || ncol != round(ncol))) {
      stop("`ncol` must be a positive whole number", call. = FALSE)
    }
    shown <- if (!is.null(file)) basename(file) else palette
    pals <- lapply(seq_along(shown), function(i) {
      spec <- if (!is.null(file)) energypal_spec(file = file) else energypal_spec(palette = palette[i])
      if (.palette_type(spec) == "continuous") {
        stop("`layout = \"rows\"` draws discrete palettes; `", shown[i], "` is continuous",
             call. = FALSE)
      }
      energypal(palette = if (is.null(file)) palette[i], n = n, file = file,
                label_style = label_style, include_groups = include_groups,
                include_subtypes = include_subtypes, adjust = adjust)
    })
    names(pals) <- shown
    .show_rows(pals, ncol = ncol)
    return(invisible(if (length(pals) == 1L) pals[[1L]] else pals))
  }

  if (!is.null(file) || length(palette) == 1L) {
    spec <- energypal_spec(palette = palette, file = file)
    nm <- if (!is.null(file)) basename(file) else palette
    if (.palette_type(spec) == "continuous") {
      pal <- energypal(palette = palette, n = n, file = file, adjust = adjust)
      .show_ramp(pal, title = nm, breaks = as.numeric(unlist(spec$breaks)),
                 unit = .chr1(spec$meta$unit))
      return(invisible(pal))
    }
    pal <- energypal(palette = palette, n = n, file = file, label_style = label_style,
                     include_groups = include_groups, include_subtypes = include_subtypes,
                     adjust = adjust)
    .show_one(pal, title = nm, show_hex = show_hex)
    return(invisible(pal))
  }

  specs <- lapply(palette, function(p) energypal_spec(palette = p))
  continuous <- vapply(specs, function(s) .palette_type(s) == "continuous", logical(1))

  pals <- lapply(palette, function(p) {
    energypal(palette = p, n = n, label_style = "id",
              include_groups = include_groups, include_subtypes = include_subtypes,
              adjust = adjust)
  })
  names(pals) <- palette

  # Several ramps compare best stacked with their own break labels; there are no
  # shared entries to align on.
  if (all(continuous)) {
    .show_ramps(pals,
                breaks = lapply(specs, function(s) as.numeric(unlist(s$breaks))),
                units = vapply(specs, function(s) .chr1(s$meta$unit), character(1)))
    return(invisible(pals))
  }

  # The comparison view aligns entries in columns, so it must key on the
  # canonical id: each palette labels a carrier in its own source's words
  # ("Oil", "Petroleum"), and keying on the label would put the same carrier in
  # a different column for every palette. Labels are resolved separately, once,
  # from whichever palette first defines each id.
  .show_many(pals, labels = .common_labels(palette[!continuous], label_style),
             continuous = continuous)
  invisible(pals)
}

#' Plot the hierarchy of energy palettes
#'
#' Draws a discrete palette as a nested, vertical chart of its tree: one
#' column per level, as deep as the palette goes, and one row per leaf, with
#' each entry spanning the rows of the leaves beneath it. An entry with
#' nothing beneath it spans the columns to its right, so a branch takes only
#' the columns it has. The columns are headed by the level names the palette
#' declares (group, carrier and type where it declares none). Each cell takes
#' the colour of its entry; an entry the palette does not colour is drawn
#' white. Given several palette names, the palettes are drawn side by side
#' with rows of equal height.
#'
#' With `link`, a last column shows the entries of another palette that each
#' entry is linked to: for `"processes"`, the carrier a process runs on;
#' for `"carriers"`, the processes that run on a carrier. The link is
#' the property one of the two palettes declares as naming entries of the
#' other. An entry with more linked entries than leaves is given the rows
#' they need.
#'
#' With `order`, the ordering is applied within each level: leaves are ordered
#' within their carrier, carriers within their group, and each group follows
#' its highest-ranked member, so families stay together.
#'
#' @param palette Palette name, or a character vector of names drawn side by
#'   side. Defaults to the `energypal.palette` option, or `"carriers"`.
#' @param order Optional ordering, as in [energypal_table()]. `NULL` keeps the
#'   order of the palette file.
#' @param direction `1` (default) or `-1` to reverse the order.
#' @param label_style How to label entries: `"default"`, `"id"`, `"short"` or
#'   `"long"`.
#' @param link Name of a palette whose linked entries are drawn in a last
#'   column, or `NULL` (default) for none.
#' @param ncol Number of columns each palette is drawn in (default `1`). With
#'   more than one, the chart is cut between groups into columns of about
#'   equal height, drawn side by side: a layout for a wide page. A group is
#'   never split, so a palette with few groups gives fewer columns.
#' @param adjust Optional list with `chroma` and/or `lightness`, applied to the
#'   colours drawn by [energypal_adjust()]. `NULL` (default) uses the
#'   `energypal.adjust` option; `list()` shows the palette as published.
#'
#' @return Invisibly, a named list with one data frame per palette: the cells
#'   drawn, with columns `frame`, `name`, `label`, `color`, `from` and `to`
#'   (first and last row).
#' @examples
#' energypal_show_nested("costs")
#' energypal_show_nested("carriers", order = "carbon_intensity")
#' energypal_show_nested("processes", ncol = 2)
#' @seealso [energypal_show()] for flat views, [energypal_scale()] for the
#'   nested scale.
#' @export
energypal_show_nested <- function(palette = NULL, order = NULL, direction = 1,
                                  label_style = c("default", "id", "short", "long"),
                                  ncol = 1, link = NULL, adjust = NULL) {
  label_style <- match.arg(label_style)
  adjust <- .resolve_adjust(adjust)
  ncol <- as.integer(ncol)
  if (length(ncol) != 1L || is.na(ncol) || ncol < 1L) {
    stop("`ncol` must be a positive whole number", call. = FALSE)
  }
  if (is.null(palette)) palette <- getOption("energypal.palette", "carriers")
  cells <- lapply(palette, .nested_cells, order = order, direction = direction,
                  label_style = label_style, link = link)
  names(cells) <- palette
  cells <- lapply(cells, function(x) {
    x$color <- .apply_adjust(x$color, adjust)
    x
  })
  .draw_nested(cells, ncol = ncol)
  invisible(cells)
}

# The names of the first `depth` levels of a palette's tree: those it declares
# (`meta.levels`), else group, carrier and type, and "level k" beyond them.
.palette_levels <- function(palette, depth) {
  lev <- unlist(energypal_spec(palette = palette)$meta$levels) %||%
    c("group", "carrier", "type")
  if (depth > length(lev)) lev <- c(lev, paste("level", seq(length(lev) + 1L, depth)))
  lev[seq_len(depth)]
}

# `h` rows shared out among `k` cells, as evenly as whole rows allow.
.split_rows <- function(h, k) h %/% k + (seq_len(k) <= h %% k)

# The label of rows of a palette table in a label style; an entry with no
# label of that style shows its default one, in words.
.cell_labels <- function(tab, rows, label_style) {
  col <- switch(label_style, id = "name", default = "label_default",
                short = "label_short", long = "label_long")
  lab <- tab[[col]][rows]
  miss <- is.na(lab) | !nzchar(lab)
  lab[miss] <- if (label_style == "id") tab$name[rows][miss] else
    tab$label_default[rows][miss]
  lab
}

# The row of a palette table an entry name stands for: the entry itself where
# a group shares its name.
.entry_row <- function(tab, name) {
  i <- which(tab$name == name)
  if (!length(i)) return(NA_integer_)
  j <- i[tab$type[i] != "group"]
  if (length(j)) j[1L] else i[1L]
}

# The property of `palette` whose values name entries of `target`, as its
# declaration says (`_palette:`); NULL where it has none.
.link_property <- function(palette, target) {
  props <- energypal_spec(palette = palette)$properties
  for (nm in names(props)) {
    if (identical(.chr1(props[[nm]]$`_palette`), target)) return(nm)
  }
  NULL
}

# The entries of the palette `link` that the entries of `palette` are linked
# to: by a property of `palette` naming them, or by a property of `link`
# naming entries of `palette`. Returns the header of the link column and, per
# row of `tab`, the linked entries.
.nested_links <- function(palette, link, tab, label_style) {
  if (!is.character(link) || length(link) != 1L || is.na(link) || !nzchar(link)) {
    stop("`link` must be the name of one palette.", call. = FALSE)
  }
  other <- energypal_table(link, include_groups = TRUE)
  entries <- function(j) {
    data.frame(name = other$name[j], label = .cell_labels(other, j, label_style),
               color = other$color[j], stringsAsFactors = FALSE)
  }
  own <- .link_property(palette, link)
  back <- .link_property(link, palette)
  if (!is.null(own)) {
    has <- which(!is.na(tab[[own]]) & nzchar(tab[[own]]))
    to <- vapply(tab[[own]][has], function(nm) .entry_row(other, nm), integer(1))
    of <- stats::setNames(lapply(to[!is.na(to)], entries), has[!is.na(to)])
    frame <- own
  } else if (!is.null(back)) {
    named <- other[[back]]
    at <- vapply(named, function(nm) {
      if (is.na(nm) || !nzchar(nm)) NA_integer_ else .entry_row(tab, nm)
    }, integer(1))
    of <- lapply(split(which(!is.na(at)), at[!is.na(at)]), entries)
    frame <- link
  } else {
    stop("no link between '", palette, "' and '", link, "': neither declares a ",
         "property that names the other's entries (`_palette:`).", call. = FALSE)
  }
  list(frame = frame, of = of)
}

# The cells of one palette's nested chart, rows in drawing order. The chart
# has a column per level of the tree, as deep as the palette goes: a group is
# in the first, the entries of a branch follow one level to a column, and an
# entry with nothing beneath it spans the columns to its right. With `link`,
# a last column holds the entries of that palette each entry is linked to.
.nested_cells <- function(palette, order, direction, label_style, link = NULL) {
  tab <- energypal_table(palette, include_groups = TRUE,
                         order = if (is.null(order)) "spec" else order,
                         direction = direction)
  above <- sub(">[^>]*$", "", tab$path[grepl(">", tab$path, fixed = TRUE)])
  leaf <- which(!tab$path %in% above)
  groups <- tab$name[tab$type == "group"]

  # Rows of `tab` on the way to each leaf, one column per level; names repeat
  # across levels, so by path. A branch that does not start at a group starts
  # in the second column.
  steps <- lapply(leaf, function(i) {
    p <- strsplit(tab$path[i], ">", fixed = TRUE)[[1]]
    rows <- match(vapply(seq_along(p), function(k) {
      paste(p[seq_len(k)], collapse = ">")
    }, character(1)), tab$path)
    if (p[1] %in% groups) rows else c(NA_integer_, rows)
  })
  depth <- max(lengths(steps))
  idx <- matrix(unlist(lapply(steps, function(s) {
    c(s, rep(s[length(s)], depth - length(s)))
  })), ncol = depth, byrow = TRUE)
  frames <- .palette_levels(palette, depth)
  # a palette without groups has no column for them
  used <- colSums(!is.na(idx)) > 0
  idx <- idx[, used, drop = FALSE]
  frames <- frames[used]

  # Ordering within each level: a member ranks by its first leaf.
  keys <- lapply(seq_len(ncol(idx)), function(j) {
    member <- apply(idx[, seq_len(j), drop = FALSE], 1, paste, collapse = ">")
    stats::ave(leaf, member, FUN = min)
  })
  idx <- idx[do.call(base::order, keys), , drop = FALSE]

  # Rows: one to a leaf, more where an entry has more linked entries than
  # leaves, so that each of them gets a row of its own.
  links <- if (is.null(link)) NULL else .nested_links(palette, link, tab, label_style)
  height <- rep(1L, nrow(idx))
  blocks <- NULL
  if (length(links$of)) {
    linked <- as.integer(names(links$of))
    # the linked entry a leaf belongs to: the deepest on its path
    owner <- apply(idx, 1, function(r) {
      hit <- r[r %in% linked]
      if (length(hit)) hit[length(hit)] else -1L
    })
    run <- rle(owner)
    last <- cumsum(run$lengths)
    blocks <- data.frame(entry = run$values, first = last - run$lengths + 1L,
                         last = last)[run$values > 0L, , drop = FALSE]
    for (b in seq_len(nrow(blocks))) {
      i <- blocks$first[b]:blocks$last[b]
      n_linked <- nrow(links$of[[as.character(blocks$entry[b])]])
      height[i] <- .split_rows(max(length(i), n_linked), length(i))
    }
  }
  bottom <- cumsum(height)
  top <- bottom - height + 1L

  out <- list()
  for (j in seq_along(frames)) {
    r <- idx[, j]
    # a cell that is also the entry of the next frame is drawn once, spanning both
    if (j > 1L) r[which(r == idx[, j - 1L])] <- NA
    run <- rle(ifelse(is.na(r), -1L, r))
    to <- cumsum(run$lengths)
    from <- to - run$lengths + 1L
    for (k in which(run$values > 0L)) {
      row <- run$values[k]
      span <- j
      while (span < length(frames) && identical(idx[from[k], span + 1L], row)) {
        span <- span + 1L
      }
      out[[length(out) + 1L]] <- data.frame(
        frame = frames[j], span = span - j + 1L, name = tab$name[row],
        label = .cell_labels(tab, row, label_style),
        color = tab$color[row], from = top[from[k]], to = bottom[to[k]],
        stringsAsFactors = FALSE)
    }
  }
  # the link column: the linked entries of a block share its rows
  for (b in seq_len(NROW(blocks))) {
    e <- links$of[[as.character(blocks$entry[b])]]
    first <- top[blocks$first[b]]
    size <- .split_rows(bottom[blocks$last[b]] - first + 1L, nrow(e))
    to <- first + cumsum(size) - 1L
    out[[length(out) + 1L]] <- data.frame(
      frame = links$frame, span = 1L, name = e$name, label = e$label,
      color = e$color, from = to - size + 1L, to = to, stringsAsFactors = FALSE)
  }
  out <- do.call(rbind, out)
  attr(out, "frames") <- c(frames, if (!is.null(links)) links$frame)
  attr(out, "rows") <- sum(height)
  out
}

# The first row of each of `ncol` columns of a nested chart: the chart is cut
# only where a cell of the first frame begins, so a group stays in one
# column, at the cut nearest to an equal share of the rows.
.nested_breaks <- function(x, ncol) {
  rows <- attr(x, "rows")
  starts <- setdiff(sort(unique(x$from[x$frame == attr(x, "frames")[1]])), 1L)
  if (ncol < 2L || !length(starts)) return(1L)
  want <- rows * seq_len(ncol - 1L) / ncol + 1
  cut <- vapply(want, function(w) starts[which.min(abs(starts - w))], numeric(1))
  as.integer(sort(unique(c(1L, cut))))
}

.draw_nested <- function(cells, ncol = 1L) {
  # one panel per column of each palette
  panels <- list()
  for (p in names(cells)) {
    x <- cells[[p]]
    first <- .nested_breaks(x, ncol)
    last <- c(first[-1] - 1L, attr(x, "rows"))
    for (i in seq_along(first)) {
      part <- x[x$to >= first[i] & x$from <= last[i], , drop = FALSE]
      part$from <- pmax(part$from, first[i]) - first[i] + 1L
      part$to <- pmin(part$to, last[i]) - first[i] + 1L
      attr(part, "frames") <- attr(x, "frames")
      panels[[length(panels) + 1L]] <- list(
        cells = part, rows = last[i] - first[i] + 1L,
        title = if (i == 1L) p else "")
    }
  }
  rows <- max(vapply(panels, function(z) z$rows, numeric(1)))
  op <- graphics::par(mfrow = c(1L, length(panels)),
                      mar = c(0.3, 0.3, 3.2, 0.3))
  on.exit(graphics::par(op), add = TRUE)
  # mfrow shrinks text when it lays out three or more panels; keep full size
  graphics::par(cex = 1)

  for (panel in panels) {
    x <- panel$cells
    frames <- attr(x, "frames")
    k <- length(frames)
    edge <- seq(0, 1, length.out = k + 1L)
    graphics::plot.new()
    graphics::plot.window(xlim = c(0, 1), ylim = c(rows + 0.5, 0.5),
                          xaxs = "i", yaxs = "i")
    graphics::title(main = panel$title, line = 2, adj = 0)
    graphics::mtext(frames, side = 3, at = (edge[-1] + edge[-(k + 1L)]) / 2,
                    line = 0.4, cex = 0.75, col = "grey30")

    # the line height at the current point size; cin and csi follow the
    # device's initial point size, not par(ps =)
    row_in <- graphics::par("pin")[2] / rows
    cex <- min(0.8, 0.8 * row_in / (1.2 * graphics::par("ps") / 72))
    for (i in seq_len(nrow(x))) {
      j <- match(x$frame[i], frames)
      x0 <- edge[j]
      x1 <- edge[j + x$span[i]]
      fill <- x$color[i]
      coloured <- !is.na(fill) && nzchar(fill)
      graphics::rect(x0, x$from[i] - 0.5, x1, x$to[i] + 0.5,
                     col = if (coloured) fill else "white",
                     border = if (coloured) "white" else "grey80", lwd = 0.5)
      ink <- if (!coloured) "grey45" else if (.is_dark(fill)) "white" else "black"
      lab <- x$label[i]
      graphics::text(x0 + 0.04 * (x1 - x0), (x$from[i] + x$to[i]) / 2, lab,
                     adj = c(0, 0.5), cex = .fit_cex(lab, 0.92 * (x1 - x0), cex), col = ink)
    }
  }
}

.is_dark <- function(col) farver::decode_colour(col, to = "lab")[, "l"] < 55

# id -> display label, taking the first palette that defines each id.
.common_labels <- function(palette, label_style) {
  if (identical(label_style, "id")) return(NULL)
  col <- switch(label_style, default = "label_default", short = "label_short",
                long = "label_long")
  out <- character()
  for (p in palette) {
    tab <- tryCatch(energypal_table(p, include_groups = TRUE),
                    error = function(e) NULL)
    if (is.null(tab) || is.null(tab[[col]])) next
    ok <- !is.na(tab[[col]]) & nzchar(tab[[col]]) & !(tab$name %in% names(out))
    if (any(ok)) out[tab$name[ok]] <- tab[[col]][ok]
  }
  out
}

# Half-height of a palette bar, in row units. Shared so that a stack of ramps and
# a grid of swatches draw the same weight - they sit next to each other on the
# gallery page and a mismatch reads as an accident.
.bar_half <- 0.42

# The size at which text fits a width. A device may round the size of small
# text, so text that has to shrink is measured again at each reduced size.
.fit_cex <- function(lab, room, cex, units = "user") {
  for (pass in seq_len(4L)) {
    w <- max(graphics::strwidth(lab, units = units, cex = cex))
    if (w <= room) break
    cex <- cex * room / w
  }
  cex
}

# Rows of swatches: each palette on rows of its own, a swatch per entry with
# its label underneath. A palette longer than a row continues on further rows
# of about equal length. A label is set on up to three lines and shrinks where
# a line is still too wide. The swatches share the height the labels leave.
.show_rows <- function(pals, ncol = NULL) {
  if (any(lengths(pals) == 0L)) stop("palette is empty", call. = FALSE)
  left <- max(graphics::strwidth(names(pals), units = "inches", cex = 0.85)) + 0.15
  op <- graphics::par(mai = c(0.05, left, 0.05, 0.05), xpd = NA)
  on.exit(graphics::par(op), add = TRUE)
  graphics::plot.new()
  pin <- graphics::par("pin")
  cex <- 0.8
  em <- cex * graphics::par("ps") / 72
  line <- 1.25 * em

  # a swatch needs about five ems of width for its label to stay readable
  cap <- if (is.null(ncol)) {
    min(max(lengths(pals)), max(1L, floor(pin[1] / (5 * em))))
  } else {
    as.integer(ncol)
  }
  rows <- list()
  for (p in seq_along(pals)) {
    size <- .split_rows(length(pals[[p]]), ceiling(length(pals[[p]]) / cap))
    first <- cumsum(c(1L, size))
    for (i in seq_along(size)) {
      rows[[length(rows) + 1L]] <- list(pal = p, idx = seq(first[i], length.out = size[i]),
                                        head = i == 1L)
    }
  }
  grid <- if (is.null(ncol)) max(vapply(rows, function(r) length(r$idx), integer(1))) else cap
  room <- 0.94 * pin[1] / grid

  width <- function(x) max(graphics::strwidth(x, units = "inches", cex = cex))
  wrap <- function(lab) {
    lines <- character()
    for (word in strsplit(lab, " ", fixed = TRUE)[[1]]) {
      k <- length(lines)
      if (k && width(paste(lines[k], word)) <= room) {
        lines[k] <- paste(lines[k], word)
      } else {
        lines <- c(lines, word)
      }
    }
    if (length(lines) > 3L) lines <- c(lines[1:2], paste(lines[-(1:2)], collapse = " "))
    lines
  }
  labs <- lapply(rows, function(r) lapply(names(pals[[r$pal]])[r$idx], wrap))
  under <- vapply(labs, function(l) max(lengths(l)), integer(1)) * line + 0.3 * line
  gap <- 0.45 * line
  swatch <- max(0.6 * line, (pin[2] - sum(under) - length(rows) * gap) / length(rows))

  # rows are laid out in inches from the top
  graphics::plot.window(xlim = c(0, grid), ylim = c(pin[2], 0), xaxs = "i", yaxs = "i")
  y <- 0
  for (r in seq_along(rows)) {
    pal <- pals[[rows[[r]]$pal]]
    idx <- rows[[r]]$idx
    k <- seq_along(idx)
    y0 <- y + gap
    y1 <- y0 + swatch
    graphics::rect(k - 1, y0, k, y1, col = pal[idx], border = "white", lwd = 0.6)
    for (j in k) {
      lines <- labs[[r]][[j]]
      graphics::text(j - 0.5, y1 + 0.2 * line, paste(lines, collapse = "\n"),
                     adj = c(0.5, 1), cex = .fit_cex(lines, room, cex, units = "inches"))
    }
    if (rows[[r]]$head) {
      graphics::mtext(names(pals)[rows[[r]]$pal], side = 2, at = (y0 + y1) / 2,
                      las = 1, line = 0.3, cex = 0.85)
    } else {
      # a palette longer than a row: mark its further rows as its own
      graphics::mtext("(cont.)", side = 2, at = (y0 + y1) / 2,
                      las = 1, line = 0.3, cex = 0.75, col = "grey45")
    }
    y <- y1 + under[r]
  }
  invisible(NULL)
}

# Vertical list: swatch, name, hex.
.show_one <- function(pal, title, show_hex = TRUE) {
  if (!length(pal)) stop("palette is empty", call. = FALSE)
  k <- length(pal)
  op <- graphics::par(mar = c(0.5, 0.5, 2.5, 0.5))
  on.exit(graphics::par(op), add = TRUE)

  graphics::plot.new()
  graphics::plot.window(xlim = c(0, 1), ylim = c(k + 0.5, 0.5))
  graphics::title(main = title)

  for (i in seq_len(k)) {
    graphics::rect(0.02, i - 0.4, 0.22, i + 0.4, col = pal[i], border = "grey40", lwd = 0.5)
    lab <- names(pal)[i]
    if (show_hex) lab <- paste0(lab, "   ", pal[i])
    graphics::text(0.26, i, lab, adj = c(0, 0.5), cex = 0.8)
  }
  invisible(NULL)
}

# Continuous palettes: a horizontal ramp with break labels beneath. Bins are
# drawn as-is rather than smoothed, because a declared-breaks palette is meant
# to be read as bins.
.show_ramp <- function(pal, title, breaks = numeric(), unit = NA_character_) {
  k <- length(pal)
  if (!k) stop("palette is empty", call. = FALSE)
  bottom <- if (length(breaks)) 0.6 else 0.25
  op <- graphics::par(mai = c(bottom, 0.4, 0.45, 0.25))
  on.exit(graphics::par(op), add = TRUE)

  graphics::plot.new()
  graphics::plot.window(xlim = c(0.5, k + 0.5), ylim = c(0, 1))
  graphics::title(main = if (is.na(unit)) title else paste0(title, "  (", unit, ")"))

  for (i in seq_len(k)) {
    graphics::rect(i - 0.5, 0.35, i + 0.5, 0.85, col = pal[i], border = NA)
  }
  graphics::rect(0.5, 0.35, k + 0.5, 0.85, border = "grey40", lwd = 0.5)

  if (length(breaks)) {
    # breaks sit between bins, so break j is at the boundary after colour j
    at <- seq_along(breaks) + 0.5
    show <- if (length(breaks) > 12) {
      unique(round(seq(1, length(breaks), length.out = 10)))
    } else {
      seq_along(breaks)
    }
    graphics::segments(at[show], 0.30, at[show], 0.35, col = "grey40", lwd = 0.6)
    graphics::text(at[show], 0.24, format(breaks[show], trim = TRUE),
                   adj = c(0.5, 1), cex = 0.7, srt = 90)
  }
  invisible(NULL)
}

# Several ramps, one per row, each drawn in its own bins with its own end
# labels. Continuous palettes measure different quantities in different units,
# so there is nothing to align on and a shared axis would be a lie; each row
# carries its own range instead.
.show_ramps <- function(pals, breaks = list(), units = character()) {
  np <- length(pals)
  labs <- names(pals)
  ends <- vapply(seq_len(np), function(i) {
    b <- breaks[[i]]
    u <- if (length(units) >= i && !is.na(units[i])) units[i] else ""
    if (!length(b)) return("")
    sprintf("%s - %s %s", format(min(b), trim = TRUE), format(max(b), trim = TRUE), u)
  }, character(1))

  left <- max(graphics::strwidth(labs, units = "inches", cex = 0.85)) + 0.15
  right <- max(graphics::strwidth(ends, units = "inches", cex = 0.7)) + 0.2
  op <- graphics::par(mai = c(0.2, left, 0.35, right))
  on.exit(graphics::par(op), add = TRUE)

  graphics::plot.new()
  graphics::plot.window(xlim = c(0, 1), ylim = c(np + 0.5, 0.5), xaxs = "i")

  for (r in seq_len(np)) {
    pal <- pals[[r]]
    k <- length(pal)
    at <- seq(0, 1, length.out = k + 1L)
    for (j in seq_len(k)) {
      graphics::rect(at[j], r - .bar_half, at[j + 1L], r + .bar_half,
                     col = pal[j], border = NA)
    }
    graphics::rect(0, r - .bar_half, 1, r + .bar_half, border = "grey40", lwd = 0.5)
    graphics::mtext(labs[r], side = 2, at = r, las = 1, line = 0.3, cex = 0.85)
    if (nzchar(ends[r])) {
      graphics::mtext(ends[r], side = 4, at = r, las = 1, line = 0.3, cex = 0.7)
    }
  }
  invisible(NULL)
}

# Aligned rows, one per palette, one column per entry (union across palettes,
# in first-seen order). Entries a palette does not define are left blank.
.show_many <- function(pals, labels = NULL, continuous = rep(FALSE, length(pals))) {
  entries <- unique(unlist(lapply(pals[!continuous], names), use.names = FALSE))
  np <- length(pals)
  ne <- length(entries)
  if (!ne) stop("palettes are empty", call. = FALSE)

  axis_labs <- entries
  if (!is.null(labels)) {
    hit <- labels[entries]
    axis_labs[!is.na(hit)] <- hit[!is.na(hit)]
  }

  # Leave room on the left for palette names and at the bottom for entry names
  left <- max(graphics::strwidth(names(pals), units = "inches", cex = 0.85)) + 0.15
  bottom <- max(graphics::strwidth(axis_labs, units = "inches", cex = 0.7)) + 0.2
  op <- graphics::par(mai = c(bottom, left, 0.35, 0.15))
  on.exit(graphics::par(op), add = TRUE)

  graphics::plot.new()
  graphics::plot.window(xlim = c(0.5, ne + 0.5), ylim = c(np + 0.5, 0.5))

  for (r in seq_len(np)) {
    pal <- pals[[r]]
    # A continuous palette has no entries to align on, so it spans the row as a
    # ramp rather than leaving a blank line among the discrete ones.
    if (continuous[r]) {
      ramp <- grDevices::colorRampPalette(pal)(ne)
      for (cix in seq_len(ne)) {
        graphics::rect(cix - 0.5, r - .bar_half, cix + 0.5, r + .bar_half,
                       col = ramp[cix], border = NA)
      }
      graphics::rect(0.5, r - .bar_half, ne + 0.5, r + .bar_half, border = "grey40", lwd = 0.5)
      graphics::mtext(names(pals)[r], side = 2, at = r, las = 1, line = 0.3, cex = 0.85)
      next
    }
    for (cix in seq_len(ne)) {
      col <- pal[entries[cix]]
      if (is.na(col)) next
      graphics::rect(cix - 0.5, r - .bar_half, cix + 0.5, r + .bar_half,
                     col = col, border = "white", lwd = 0.6)
    }
    graphics::mtext(names(pals)[r], side = 2, at = r, las = 1, line = 0.3, cex = 0.85)
  }
  graphics::mtext(axis_labs, side = 1, at = seq_len(ne), las = 2, line = 0.3, cex = 0.7)
  invisible(NULL)
}
