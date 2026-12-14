## Chroma and lightness adjustment of resolved colours
#
# The palette files are never changed: the adjustment is applied to the hex
# codes after they are looked up. Chroma is scaled at fixed OKLAB lightness and
# hue, so a family of shades keeps its proportions, and is capped just inside
# the sRGB gamut rather than clipped, which would rotate the hue.

# OKLAB -> linear sRGB with farver's encoding constants, so that "in gamut" here
# means the same as an unclipped farver::encode_colour(). l * l * l rather than
# l^3 keeps the arithmetic identical to the Python port.
.oklab_in_gamut <- function(L, a, b) {
  l <- L + 0.3963377774 * a + 0.2158037573 * b
  m <- L - 0.1055613458 * a - 0.0638541728 * b
  s <- L - 0.0894841775 * a - 1.2914855480 * b
  l <- l * l * l
  m <- m * m * m
  s <- s * s * s
  r <- 4.0767245293 * l - 3.3072168827 * m + 0.2307590544 * s
  g <- -1.2681437731 * l + 2.6093323231 * m - 0.3411344290 * s
  bl <- -0.0041119885 * l - 0.7034763098 * m + 1.7068625689 * s
  tol <- 1e-6
  r >= -tol & r <= 1 + tol & g >= -tol & g <= 1 + tol & bl >= -tol & bl <= 1 + tol
}

# Share of the gamut limit kept when a target chroma falls outside it.
.GAMUT_MARGIN <- 0.995

# Largest factor in [0, hi] by which a and b can be scaled and stay in gamut.
.gamut_scale <- function(L, a, b, hi) {
  lo <- rep(0, length(L))
  hi <- rep(hi, length(L))
  for (i in seq_len(40L)) {
    mid <- (lo + hi) / 2
    fits <- .oklab_in_gamut(L, a * mid, b * mid)
    lo[fits] <- mid[fits]
    hi[!fits] <- mid[!fits]
  }
  lo
}

# OKLAB rows brought inside sRGB by lowering chroma at fixed lightness and hue,
# where clipping each channel would rotate the hue. Rows inside are untouched.
.fit_gamut <- function(lab) {
  L <- lab[, 1]
  inside <- .oklab_in_gamut(L, lab[, 2], lab[, 3])
  if (all(inside)) return(lab)
  k <- ifelse(inside, 1, .gamut_scale(L, lab[, 2], lab[, 3], 1) * .GAMUT_MARGIN)
  lab[, 2:3] <- lab[, 2:3] * k
  lab
}

.check_adjust <- function(adjust) {
  if (is.null(adjust) || !length(adjust)) return(list(chroma = 1, lightness = 0))
  if (!is.list(adjust) || is.null(names(adjust)) ||
      !all(names(adjust) %in% c("chroma", "lightness"))) {
    stop("`adjust` must be a list with elements `chroma` and/or `lightness`.",
         call. = FALSE)
  }
  out <- list(chroma = adjust$chroma %||% 1, lightness = adjust$lightness %||% 0)
  if (!is.numeric(out$chroma) || length(out$chroma) != 1L || is.na(out$chroma) ||
      out$chroma < 0) {
    stop("`chroma` must be a single non-negative number.", call. = FALSE)
  }
  if (!is.numeric(out$lightness) || length(out$lightness) != 1L ||
      is.na(out$lightness) || abs(out$lightness) > 1) {
    stop("`lightness` must be a single number between -1 and 1.", call. = FALSE)
  }
  out
}

#' Adjust the chroma and lightness of colours
#'
#' Scales the chroma (colourfulness) of colours and shifts their lightness,
#' with hue held fixed. The palette files are untouched: the adjustment is
#' applied to the colours themselves, which is how [energypal_colors()] and
#' [scale_fill_energy()] apply their `adjust` argument.
#'
#' The work is done in OKLCh, the polar form of OKLAB, so the same factor looks
#' like the same step on any hue. Every colour receives the same factor, so the
#' lightness steps within a family keep their proportions, and greys stay grey.
#' A target chroma outside the sRGB gamut is reduced to just inside it, at the
#' same lightness and hue, rather than clipped, which would rotate the hue.
#' Colours already at the gamut edge therefore change little.
#'
#' @param color A character vector of colours, as hex or any name
#'   [grDevices::col2rgb()] accepts. `NA` and `""` (an entry without a
#'   colour) are returned as they are, and an alpha channel is kept.
#' @param chroma Factor applied to the chroma (default `1`). Values above `1`
#'   make colours more vivid; below `1`, more muted; `0` gives greys.
#' @param lightness Shift in OKLAB lightness, on its 0 to 1 scale (default
#'   `0`). Small values such as `-0.05` or `0.05` are usually enough.
#'
#' @return A character vector of hex colours, the same length as `color`, with
#'   its names.
#' @examples
#' energypal_adjust(c(gas = "#4682B4", wind = "#87CEEB"), chroma = 1.25)
#'
#' # a colour at the gamut edge has little room to gain
#' energypal_adjust("#FFD700", chroma = 1.25)
#'
#' # darker and more muted
#' energypal_adjust("#4682B4", chroma = 0.8, lightness = -0.05)
#' @seealso [energypal_colors()] and [scale_fill_energy()], whose `adjust`
#'   argument applies this to the colours they resolve.
#' @export
energypal_adjust <- function(color, chroma = 1, lightness = 0) {
  a <- .check_adjust(list(chroma = chroma, lightness = lightness))
  chroma <- a$chroma
  lightness <- a$lightness
  out <- as.character(color)
  names(out) <- names(color)
  ok <- !is.na(color) & nzchar(color)
  if (!any(ok)) return(out)
  # farver writes an alpha of 1 as "FF" for a single colour, so pass none then
  alpha <- unname(farver::decode_colour(unname(color[ok]), alpha = TRUE)[, "alpha"])
  if (all(alpha == 1)) alpha <- NULL
  if (chroma == 1 && lightness == 0) {
    rgb <- farver::decode_colour(unname(color[ok]))
    out[ok] <- toupper(farver::encode_colour(rgb, alpha = alpha))
    return(out)
  }
  lab <- farver::decode_colour(unname(color[ok]), to = "oklab")
  L <- pmin(pmax(lab[, 1] + lightness, 0), 1)
  a0 <- lab[, 2]
  b0 <- lab[, 3]

  # largest factor in [0, chroma] that stays in gamut at the new lightness
  k <- ifelse(.oklab_in_gamut(L, a0 * chroma, b0 * chroma), chroma,
              .gamut_scale(L, a0, b0, chroma) * .GAMUT_MARGIN)
  # at its own lightness the input is in gamut, so a boost never mutes it
  if (lightness == 0) k <- pmax(k, min(chroma, 1))

  out[ok] <- toupper(farver::encode_colour(cbind(L, a0 * k, b0 * k), alpha = alpha,
                                           from = "oklab"))
  out
}

# The `adjust` argument as passed, or the energypal.adjust option.
.resolve_adjust <- function(adjust) {
  .check_adjust(adjust %||% getOption("energypal.adjust"))
}

.apply_adjust <- function(cols, adjust) {
  if (adjust$chroma == 1 && adjust$lightness == 0) return(cols)
  energypal_adjust(cols, chroma = adjust$chroma, lightness = adjust$lightness)
}
