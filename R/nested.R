#' A palette's hierarchy as a nested scale
#'
#' Returns the taxonomy of a discrete palette as a
#' [nestedscales::NestedScale]: groups, the carriers within them, and the
#' types (subtypes) within those. The palette's aliases travel with it, so
#' `nestedscales::scale_match()` recognises the same spellings
#' [energypal_match()] does, and data labelled at one level can be aggregated
#' to another.
#'
#' Every entry with nothing beneath it is a leaf. A carrier without subtypes
#' is its own leaf, and an entry outside any group has no code at the group
#' frame. A palette with no groups at all gives a scale without that frame.
#' Where a palette nests deeper than three levels, the carrier of a leaf is the
#' top entry of its branch below the group, and the entries in between are not
#' members of the scale.
#'
#' The \pkg{nestedscales} package is needed, and is not installed with
#' energypal.
#'
#' @inheritParams energypal_spec
#' @param frames Names for the three levels, coarsest first. `NULL` (default)
#'   takes the names the palette declares as `meta.levels` (`sector`,
#'   `process`, `variant` for the processes palette), and `group`,
#'   `carrier`, `type` where it declares none.
#' @return A `NestedScale` named after the palette, with the frames in
#'   `frames` and the last of them as its leaf.
#' @examplesIf requireNamespace("nestedscales", quietly = TRUE)
#' s <- energypal_scale("carriers")
#' nestedscales::scale_members(s, "carrier")
#'
#' # the palette's aliases resolve labels to members
#' nestedscales::scale_match(s, c("nat gas", "Lignite", "PV"))
#' @seealso [energypal_table()] for the same hierarchy as a data frame.
#' @export
energypal_scale <- function(palette = NULL, file = NULL,
                            frames = NULL) {
  if (!requireNamespace("nestedscales", quietly = TRUE)) {
    stop("energypal_scale() needs the nestedscales package: ",
         "install.packages(\"nestedscales\")", call. = FALSE)
  }
  if (is.null(frames)) {
    frames <- unlist(energypal_spec(palette = palette, file = file)$meta$levels) %||%
      c("group", "carrier", "type")
  }
  if (!is.character(frames) || length(frames) != 3L || anyNA(frames) ||
      any(!nzchar(frames)) || anyDuplicated(frames)) {
    stop("`frames` must be three distinct names, coarsest first.", call. = FALSE)
  }
  if (.palette_type(energypal_spec(palette = palette, file = file)) != "discrete") {
    stop("energypal_scale() needs a discrete palette; a continuous one has no hierarchy.",
         call. = FALSE)
  }
  tab <- energypal_table(palette = palette, file = file, include_groups = TRUE)

  # By path, not by name: a group and the carrier inside it may share a name.
  above <- sub(">[^>]*$", "", tab$path[grepl(">", tab$path, fixed = TRUE)])
  leaves <- tab[!tab$path %in% above, , drop = FALSE]
  dup <- unique(leaves$name[duplicated(leaves$name)])
  if (length(dup)) {
    stop("the palette repeats leaf name(s), which a nested scale cannot hold: ",
         paste(dup, collapse = ", "), call. = FALSE)
  }
  groups <- tab$name[tab$type == "group"]
  # The carrier of an entry is the top entry of its branch below the group.
  top <- function(rows) {
    vapply(strsplit(rows$path, ">", fixed = TRUE), function(p) {
      if (p[1] %in% groups) p[2] else p[1]
    }, character(1))
  }
  leaftable <- data.frame(
    ifelse(leaves$branch %in% groups, leaves$branch, NA_character_),
    top(leaves),
    leaves$name,
    stringsAsFactors = FALSE
  )
  names(leaftable) <- frames
  # A flat palette has no groups, and a frame cannot be empty.
  used <- frames[!vapply(leaftable, function(col) all(is.na(col)), logical(1))]
  leaftable <- leaftable[used]

  # An entry between a carrier and its leaves is a member of no frame.
  frame <- ifelse(tab$type == "group", frames[1],
                  ifelse(top(tab) == tab$name & tab$type != "subtype", frames[2],
                         ifelse(tab$path %in% above, NA_character_, frames[3])))
  has <- which(!is.na(tab$aliases) & nzchar(tab$aliases) & !is.na(frame))
  aliases <- do.call(rbind, lapply(has, function(i) {
    data.frame(frame = frame[i], member = tab$name[i],
               alias = trimws(strsplit(tab$aliases[i], ";", fixed = TRUE)[[1]]),
               source = "energypal", stringsAsFactors = FALSE)
  }))
  if (!is.null(aliases)) aliases <- unique(aliases[nzchar(aliases$alias), , drop = FALSE])
  if (!is.null(aliases) && !nrow(aliases)) aliases <- NULL

  nestedscales::scale_from_leaftable(
    leaftable, frames = used, leaf = frames[3],
    name = unique(tab$palette)[1], aliases = aliases
  )
}
