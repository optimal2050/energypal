## Matching data labels to palette entries
#
# Real datasets do not use canonical identifiers. They say "Natural Gas",
# "nat gas", "COAL1" or "Solar PV" where the palette says FossilGas, FossilCoal,
# SolarPV. This file resolves the former to the latter through a sequence of
# increasingly permissive strategies, stopping at the first that succeeds for a
# given label and reporting which one it was.
#
#   exact      the label is an entry name
#   canonical  it is, once case, spacing, punctuation and digits are stripped
#   alias      it is a declared `_aliases:` entry, or a _short/_long label
#   fuzzy      it is within `max_distance` of one of the above
#   contains   one of the above appears inside it ("Coal_Plant_2")
#
# Aliases come from the palette YAML, not from code. An earlier version carried
# a hard-coded block of regular expressions here, which meant the spec was in
# two places and the two disagreed.

.match_methods <- c("exact", "canonical", "alias", "fuzzy", "contains")

# The first three establish that a label really does denote an entry; the last
# two are informed guesses. The distinction decides what an entry with no colour
# outranks - see `unpublished` in energypal_match().
.precise_methods <- c("exact", "canonical", "alias")

# Shortest term allowed to match as a substring in the `contains` stage.
.min_contains <- 4L

# lower, then strip everything that is not a letter
.canonicalize <- function(x) {
  x <- tolower(as.character(x))
  gsub("[^a-z]+", "", x)
}

.norm_dist <- function(a, b) {
  stringdist::stringdist(a, b, method = "lv") / pmax(nchar(a), nchar(b), 1)
}

# Every string that may stand for an entry: its name, its labels, its aliases.
# Returns one row per (string, entry) pair, canonicalised.
.lookup_table <- function(tab) {
  add <- function(strings, kind) {
    ok <- !is.na(strings) & nzchar(strings)
    if (!any(ok)) return(NULL)
    data.frame(term = strings[ok], name = tab$name[ok], color = tab$color[ok],
               type = tab$type[ok], kind = kind, stringsAsFactors = FALSE)
  }

  parts <- list(
    add(tab$name, "name"),
    add(tab$label_short, "label"),
    add(tab$label_long, "label")
  )

  # aliases are stored ';'-separated, one row per entry
  has_alias <- !is.na(tab$aliases) & nzchar(tab$aliases)
  if (any(has_alias)) {
    idx <- which(has_alias)
    split_alias <- strsplit(tab$aliases[idx], ";", fixed = TRUE)
    reps <- lengths(split_alias)
    parts[[length(parts) + 1L]] <- data.frame(
      term = trimws(unlist(split_alias, use.names = FALSE)),
      name = rep(tab$name[idx], reps),
      color = rep(tab$color[idx], reps),
      type = rep(tab$type[idx], reps),
      kind = "alias",
      stringsAsFactors = FALSE
    )
  }

  out <- do.call(rbind, parts[!vapply(parts, is.null, logical(1))])
  # Colourless rows are kept, flagged. They are what lets the matcher tell "this
  # palette publishes nothing for geothermal" apart from "no idea what that is".
  out$has_color <- !is.na(out$color) & nzchar(out$color)
  out$canon <- .canonicalize(out$term)
  out <- out[nzchar(out$canon), , drop = FALSE]
  rownames(out) <- NULL
  out
}

# Substring matching, for labels like "Coal_Plant_2" or "SOLAR_NY".
#
# Canonicalising strips the separators, so a term found in the middle of a label
# has no boundary to be checked against and is very often an accident: "other"
# sits inside "geothermal", "oil" inside "boiler". Requiring the match to be
# anchored at one end removes those without losing the real cases, which are all
# of the form <carrier><qualifier> or <qualifier><carrier>.
#
# The length floor stays for the other failure mode: short aliases are fine as
# whole labels ("RE", "PV", "NG") and disastrous inside one.
.contains_hits <- function(lut, cs) {
  ok <- nchar(lut$canon) >= .min_contains & nchar(lut$canon) < nchar(cs)
  if (!any(ok)) return(NULL)
  anchored <- ok & (startsWith(cs, lut$canon) | endsWith(cs, lut$canon))
  if (!any(anchored)) return(NULL)
  cand <- lut[anchored, , drop = FALSE]
  # longest match wins: "biogas" should not be taken for "gas"
  cand[nchar(cand$canon) == max(nchar(cand$canon)), , drop = FALSE]
}

# Resolve candidate rows to a single answer.
#
# Two kinds of collision are not user-facing ambiguity and must not warn:
#   - several entries sharing one colour (Nuclear is both a group and the
#     carrier inside it, both #FFA500)
#   - the same *name* at different levels (Other the group vs Other the carrier,
#     which do differ in colour). Here the specific entry is what the data means,
#     so prefer carrier, then subtype, then group.
# Only genuinely different entries are reported as ambiguous.
.type_rank <- c(carrier = 1L, subtype = 2L, group = 3L)

.settle <- function(cands, original, method, warn) {
  if (length(unique(cands$color)) == 1L) {
    return(list(name = cands$name[1], color = cands$color[1], method = method,
                candidates = NA_character_))
  }

  if (length(unique(cands$name)) == 1L) {
    rank <- .type_rank[cands$type]
    rank[is.na(rank)] <- 99L
    pick <- cands[order(rank), , drop = FALSE][1, ]
    return(list(name = pick$name, color = pick$color, method = method,
                candidates = NA_character_))
  }

  choice <- cands[1, ]
  if (warn) {
    warning(sprintf("Ambiguous energy source '%s' could be %s; using '%s'",
                    original, paste(unique(cands$name), collapse = ", "), choice$name),
            call. = FALSE)
  }
  list(name = choice$name, color = choice$color,
       method = paste0(method, "_ambiguous"),
       candidates = paste(unique(cands$name), collapse = ";"))
}

#' Match data labels to palette entries
#'
#' Resolves the source labels found in datasets to the canonical entries of a
#' palette, and reports how each was resolved. The function serves to inspect
#' or audit the mapping; [energypal_colors()] returns the colours alone.
#'
#' Matching proceeds in stages and stops at the first that succeeds for a given
#' label: exact, canonicalised (case, spacing, punctuation and digits removed),
#' declared alias, fuzzy (string distance), and finally containment, which
#' resolves labels such as `"Coal_Plant_2"`.
#'
#' Aliases are declared in the palette file, so a custom palette can carry the
#' vocabulary of a project without any code.
#'
#' @param sources Character vector of labels from the data. Repeats are allowed;
#'   the result has one row per distinct label.
#' @param palette Name of a built-in or registered palette. Defaults to the
#'   `energypal.palette` option, or `"carriers"`.
#' @param file Path to a palette file, taking precedence over `palette`.
#' @param method Stages to apply, in order. `"auto"` (default) uses all of them;
#'   otherwise any of `"exact"`, `"canonical"`, `"alias"`, `"fuzzy"`,
#'   `"contains"`.
#' @param case_sensitive Logical; if `TRUE` the exact stage respects case
#'   (default `FALSE`). Later stages are case-insensitive by construction.
#'   Where entry names differ only in case, a label written exactly as one of
#'   them matches that one either way.
#' @param max_distance Maximum normalised edit distance for the fuzzy stage,
#'   between 0 and 1 (default `0.4`).
#' @param warn Logical; warn when a label matches entries of differing colours
#'   (default `TRUE`).
#' @param include_full_palette Logical; append palette entries that nothing in
#'   `sources` matched (default `FALSE`).
#' @param backup_palette Optional character vector of palette names. A label
#'   that `palette` leaves without a colour, because it does not publish the
#'   entry or does not resolve the label, is matched against each of these in
#'   turn, and the first colour found is used. The exact, canonical and alias
#'   stages run across `palette` and every backup before the fuzzy and
#'   contains stages, so an alias in a backup wins over a near spelling in
#'   `palette`.
#'
#' @return A data frame with one row per distinct source and columns `original`,
#'   `matched` (entry name, or `NA`), `color`, `method` (which stage resolved it)
#'   and `candidates` (`;`-separated, when the match was ambiguous). With
#'   `backup_palette`, a further column `palette` names the palette that
#'   resolved each label.
#' @examples
#' energypal_match(c("Coal", "natural gas", "Solar PV", "COAL1"))
#'
#' # every label the bundled dataset uses resolves
#' energypal_match(unique(owid_energy_mix$source))
#'
#' # restrict to strict matching only
#' energypal_match(c("Coal", "nat gas"), method = c("exact", "canonical"))
#'
#' # colours the first palette does not publish, taken from a second
#' energypal_match(c("Coal", "Wind", "Solar"), palette = "ipcc",
#'                 backup_palette = "carriers")
#' @seealso [energypal_colors()] for colours directly, [energypal()] for the palette.
#' @export
energypal_match <- function(sources,
                            palette = NULL,
                            file = NULL,
                            method = "auto",
                            case_sensitive = FALSE,
                            max_distance = 0.4,
                            warn = TRUE,
                            include_full_palette = FALSE,
                            backup_palette = NULL) {
  sources <- as.character(sources)
  if (!is.null(backup_palette) &&
      (!is.character(backup_palette) || anyNA(backup_palette))) {
    stop("`backup_palette` must be a character vector of palette names.", call. = FALSE)
  }
  if (identical(method, "auto")) method <- .match_methods
  bad <- setdiff(method, .match_methods)
  if (length(bad)) {
    stop("unknown matching method(s): ", paste(bad, collapse = ", "),
         ". Available: ", paste(.match_methods, collapse = ", "), call. = FALSE)
  }

  # Matching wants the widest lookup table, unlike the plotting default: data
  # may well say "Anthracite" or "Fossil Fuels".
  tab <- energypal_table(palette = palette, file = file, include_groups = TRUE)
  if (length(backup_palette)) {
    res <- .match_with_backups(sources, palette, file, method, backup_palette,
                               tab$palette[1], case_sensitive = case_sensitive,
                               max_distance = max_distance, warn = warn)
    return(.with_full_palette(res, tab, include_full_palette))
  }
  lut <- .lookup_table(tab)

  src <- unique(sources)
  res <- data.frame(original = src,
                    matched = rep(NA_character_, length(src)),
                    color = rep(NA_character_, length(src)),
                    method = rep(NA_character_, length(src)),
                    candidates = rep(NA_character_, length(src)),
                    stringsAsFactors = FALSE)
  if (!length(src)) return(res)

  canon_src <- .canonicalize(src)

  # Entries a precise stage identified but which this palette gives no colour.
  # Held back until the precise stages are exhausted: a colourless subtype must
  # not stop an alias from reaching its coloured parent.
  unpublished <- rep(NA_character_, length(src))

  for (stage in method) {
    if (!stage %in% .precise_methods) {
      settle <- which(is.na(res$matched) & !is.na(unpublished))
      res$matched[settle] <- unpublished[settle]
      res$method[settle] <- "unpublished"
    }

    todo <- which(is.na(res$matched))
    if (!length(todo)) break

    for (i in todo) {
      s <- src[i]
      cs <- canon_src[i]
      if (is.na(s) || !nzchar(s)) next

      hit <- switch(stage,
        exact = {
          if (case_sensitive) lut[lut$kind == "name" & lut$term == s, , drop = FALSE]
          else {
            h <- lut[lut$kind == "name" & tolower(lut$term) == tolower(s), , drop = FALSE]
            # names that differ only in case: the one written as given wins
            if (any(h$term == s)) h[h$term == s, , drop = FALSE] else h
          }
        },
        canonical = lut[lut$kind == "name" & lut$canon == cs, , drop = FALSE],
        alias     = lut[lut$kind != "name" & lut$canon == cs, , drop = FALSE],
        fuzzy     = {
          col <- lut[lut$has_color, , drop = FALSE]
          if (!nzchar(cs) || !nrow(col)) NULL else {
            d <- .norm_dist(col$canon, cs)
            m <- min(d)
            if (m <= max_distance) col[d <= m + 1e-8, , drop = FALSE] else NULL
          }
        },
        contains  = {
          col <- lut[lut$has_color, , drop = FALSE]
          if (!nzchar(cs) || !nrow(col)) NULL else .contains_hits(col, cs)
        }
      )

      if (is.null(hit) || !nrow(hit)) next

      # A name the palette knows but declares no colour for is an answer, not a
      # miss: the source publishes nothing for it. Remember it, and let the
      # remaining precise stages try for a colour before settling.
      if (!any(hit$has_color)) {
        if (is.na(unpublished[i])) unpublished[i] <- hit$name[1]
        next
      }
      hit <- hit[hit$has_color, , drop = FALSE]

      got <- .settle(hit, s, stage, warn)
      res$matched[i] <- got$name
      res$color[i] <- got$color
      res$method[i] <- got$method
      res$candidates[i] <- got$candidates
    }
  }

  # in case only precise stages were requested, so the loop never settled them
  settle <- which(is.na(res$matched) & !is.na(unpublished))
  res$matched[settle] <- unpublished[settle]
  res$method[settle] <- "unpublished"

  .with_full_palette(res, tab, include_full_palette)
}

# With backups, the precise stages run across the palette and every backup
# before any loose stage: an alias in a backup beats a near spelling in the
# palette itself ("Trade" is not read as "Crude").
.match_with_backups <- function(sources, palette, file, method, backups, main, ...) {
  precise <- intersect(method, .precise_methods)
  loose <- setdiff(method, .precise_methods)
  passes <- if (length(precise) && length(loose)) list(precise, loose)
            else list(c(precise, loose))
  cols <- c("matched", "color", "method", "candidates")
  open <- function(res) {
    which(is.na(res$color) & !is.na(res$original) & nzchar(res$original))
  }
  take <- function(res, todo, pal, fl, m, name) {
    if (!length(todo)) return(res)
    mb <- energypal_match(res$original[todo], palette = pal, file = fl, method = m, ...)
    got <- mb[match(res$original[todo], mb$original), cols]
    ok <- !is.na(got$color)
    res[todo[ok], cols] <- got[ok, ]
    res$palette[todo[ok]] <- name
    res
  }

  res <- energypal_match(sources, palette = palette, file = file,
                         method = passes[[1]], ...)
  res$palette <- ifelse(is.na(res$matched), NA_character_, main)
  for (k in seq_along(passes)) {
    # a label the palette knows but leaves uncoloured is settled for it, as
    # without backups; only the backups go on to the loose stages
    if (k > 1L) {
      res <- take(res, intersect(open(res), which(is.na(res$matched))),
                  palette, file, passes[[k]], main)
    }
    for (b in backups) res <- take(res, open(res), b, NULL, passes[[k]], b)
  }
  res
}

# Appends the entries of the palette that nothing matched.
.with_full_palette <- function(res, tab, include) {
  if (include) {
    missing <- setdiff(tab$name[!is.na(tab$color) & nzchar(tab$color)], res$matched)
    if (length(missing)) {
      keep <- !duplicated(tab$name)
      extra <- tab[keep & tab$name %in% missing, , drop = FALSE]
      extra <- data.frame(
        original = NA_character_, matched = extra$name, color = extra$color,
        method = "palette_fill", candidates = NA_character_,
        stringsAsFactors = FALSE
      )
      if (!is.null(res$palette)) extra$palette <- tab$palette[1]
      res <- rbind(res, extra)
    }
  }
  rownames(res) <- NULL
  res
}

#' Colours for a vector of data labels
#'
#' Maps the source labels of a dataset to colours, resolving them against a
#' palette with [energypal_match()]. Labels that cannot be resolved receive
#' `unmapped_color`.
#'
#' @inheritParams energypal_match
#' @param unmapped_color Colour for labels that no stage could resolve
#'   (default `"#999999"`).
#' @param gradient Logical; when several labels resolve to the *same* carrier,
#'   spread them into distinct shades of that carrier's colour instead of
#'   drawing them identically (default `FALSE`). Grouping is by resolved carrier,
#'   not by colour, so two carriers with the same hex code stay separate.
#' @param spread,along Passed to [energypal_gradient()] when `gradient = TRUE`.
#' @param adjust Optional list with `chroma` and/or `lightness`, passed to
#'   [energypal_adjust()] for the resolved colours, after any gradient.
#'   `unmapped_color` is left as given. `NULL` (default) uses the
#'   `energypal.adjust` option, so `options(energypal.adjust = list(chroma =
#'   1.25))` applies one adjustment to every chart of a session; `list()` turns
#'   it off for one call. The palette files are not changed.
#'
#' @return A character vector of colours, the same length and order as
#'   `sources`, named by the input labels.
#' @examples
#' energypal_colors(c("Coal", "Natural Gas", "Solar", "Wind"))
#'
#' # labels in other spellings resolve as well
#' energypal_colors(c("coal power", "nat gas", "solar pv", "COAL1"))
#'
#' # a different published palette, same labels
#' energypal_colors(c("Coal", "Natural Gas"), palette = "ipcc")
#'
#' # several series per carrier: three coal shades, one solar
#' energypal_colors(c("COAL1", "COAL2", "COAL3", "SOLAR_NY"), gradient = TRUE)
#'
#' # an unresolved label receives the fallback grey
#' energypal_colors(c("Coal", "Flux Capacitor"))
#'
#' # wind and solar from the default palette, where the first publishes none
#' energypal_colors(c("Coal", "Wind", "Solar"), palette = "ipcc",
#'                  backup_palette = "carriers")
#'
#' # more vivid colours, the palette itself unchanged
#' energypal_colors(c("Coal", "Natural Gas", "Wind"), adjust = list(chroma = 1.25))
#' @seealso [energypal_match()] to see how each label was resolved,
#'   [energypal_gradient()] for the shading itself, [energypal_adjust()] for
#'   chroma and lightness, [energypal()] for the palette.
#' @export
energypal_colors <- function(sources,
                             palette = NULL,
                             file = NULL,
                             method = "auto",
                             unmapped_color = "#999999",
                             case_sensitive = FALSE,
                             max_distance = 0.4,
                             warn = TRUE,
                             gradient = FALSE,
                             spread = 0.10,
                             along = c("lightness", "chroma"),
                             backup_palette = NULL,
                             adjust = NULL) {
  along <- match.arg(along)
  adjust <- .resolve_adjust(adjust)
  sources <- as.character(sources)
  m <- energypal_match(sources, palette = palette, file = file, method = method,
                       case_sensitive = case_sensitive, max_distance = max_distance,
                       warn = warn, include_full_palette = FALSE,
                       backup_palette = backup_palette)

  pos <- match(sources, m$original)
  col <- m$color[pos]
  matched <- m$matched[pos]
  col[is.na(col)] <- unmapped_color

  if (gradient) col <- .apply_gradient(col, matched, spread, along)
  hit <- !is.na(matched)
  col[hit] <- .apply_adjust(col[hit], adjust)
  stats::setNames(col, sources)
}

#' @rdname energypal_colors
#' @export
energypal_colours <- energypal_colors
