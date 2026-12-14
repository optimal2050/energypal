"""Matching data labels to palette entries (port of R/mapping.R).

Real datasets say "Natural Gas", "nat gas", "COAL1" or "Solar PV" where the
palette says FossilGas, FossilCoal, SolarPV. Labels are resolved through
increasingly permissive stages, stopping at the first that succeeds:

  exact      the label is an entry name
  canonical  it is, once case, spacing, punctuation and digits are stripped
  alias      it is a declared `_aliases:` entry, or a _short/_long label
  fuzzy      it is within `max_distance` of one of the above
  contains   one of the above appears at either end of it ("Coal_Plant_2")
"""
from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

import pyarrow as pa

from ._utils import _match_arg, _stop, _unique, _warn
from .adjust import _apply_adjust, _resolve_adjust
from .gradient import _apply_gradient
from .table import NamedColors, energypal_table

MATCH_METHODS = ("exact", "canonical", "alias", "fuzzy", "contains")
_PRECISE = ("exact", "canonical", "alias")
_MIN_CONTAINS = 4
_TYPE_RANK = {"carrier": 1, "subtype": 2, "group": 3}
_MATCH_SCHEMA = pa.schema([(c, pa.string()) for c in
                           ("original", "matched", "color", "method", "candidates")])


def _canonicalize(x: str) -> str:
    return re.sub(r"[^a-z]+", "", x.lower())


def _levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _norm_dist(a: str, b: str) -> float:
    return _levenshtein(a, b) / max(len(a), len(b), 1)


def _lookup_table(tab: pa.Table) -> list[dict]:
    """Every string that may stand for an entry: its name, labels, aliases."""
    t = tab.to_pylist()
    out = []

    def add(col: str, kind: str) -> None:
        for r in t:
            s = r[col]
            if s is not None and s != "":
                out.append({"term": s, "name": r["name"], "color": r["color"],
                            "type": r["type"], "kind": kind})

    add("name", "name")
    add("label_short", "label")
    add("label_long", "label")
    for r in t:
        if r["aliases"] is not None and r["aliases"] != "":
            for a in r["aliases"].split(";"):
                out.append({"term": a.strip(" \t\r\n"), "name": r["name"],
                            "color": r["color"], "type": r["type"], "kind": "alias"})
    for r in out:
        r["has_color"] = r["color"] is not None and r["color"] != ""
        r["canon"] = _canonicalize(r["term"])
    return [r for r in out if r["canon"] != ""]


def _contains_hits(lut: list[dict], cs: str) -> list[dict] | None:
    ok = [r for r in lut if _MIN_CONTAINS <= len(r["canon"]) < len(cs)]
    anchored = [r for r in ok if cs.startswith(r["canon"]) or cs.endswith(r["canon"])]
    if not anchored:
        return None
    # longest match wins: "biogas" should not be taken for "gas"
    m = max(len(r["canon"]) for r in anchored)
    return [r for r in anchored if len(r["canon"]) == m]


def _settle(cands: list[dict], original: str, method: str, warn: bool) -> dict:
    if len({r["color"] for r in cands}) == 1:
        return {"name": cands[0]["name"], "color": cands[0]["color"],
                "method": method, "candidates": None}
    if len({r["name"] for r in cands}) == 1:
        pick = sorted(enumerate(cands), key=lambda ir: (
            _TYPE_RANK.get(ir[1]["type"], 99), ir[0]))[0][1]
        return {"name": pick["name"], "color": pick["color"], "method": method,
                "candidates": None}
    names = _unique(r["name"] for r in cands)
    choice = cands[0]
    if warn:
        _warn("Ambiguous energy source '%s' could be %s; using '%s'"
              % (original, ", ".join(names), choice["name"]))
    return {"name": choice["name"], "color": choice["color"],
            "method": method + "_ambiguous", "candidates": ";".join(names)}


def energypal_match(sources: Sequence[str | None] | str, palette: str | None = None,
                    file: str | None = None, method: str | Sequence[str] = "auto",
                    case_sensitive: bool = False, max_distance: float = 0.4,
                    warn: bool = True, include_full_palette: bool = False,
                    backup_palette: str | Sequence[str] | None = None) -> pa.Table:
    """Resolve data labels to palette entries: one row per distinct label with
    the matched entry, its colour, the stage that matched, and the candidates
    of an ambiguous match. A label `palette` leaves without a colour is tried
    against each of `backup_palette` in turn; a `palette` column then names
    the palette that resolved each label. The exact, canonical and alias
    stages run across `palette` and every backup before the fuzzy and
    contains stages."""
    sources = [sources] if isinstance(sources, str) else [
        None if s is None else str(s) for s in sources]
    if backup_palette is not None:
        backup_palette = ([backup_palette] if isinstance(backup_palette, str)
                          else list(backup_palette))
        if not all(isinstance(b, str) for b in backup_palette):
            _stop("`backup_palette` must be a character vector of palette names.")
    stages = list(MATCH_METHODS) if method == "auto" else (
        [method] if isinstance(method, str) else list(method))
    bad = [m for m in stages if m not in MATCH_METHODS]
    if bad:
        _stop("unknown matching method(s): %s. Available: %s"
              % (", ".join(_unique(bad)), ", ".join(MATCH_METHODS)))
    tab = energypal_table(palette=palette, file=file, include_groups=True)
    if backup_palette:
        primary = tab["palette"][0].as_py() if tab.num_rows else None
        res = _match_with_backups(sources, palette, file, stages, backup_palette,
                                  primary, case_sensitive=case_sensitive,
                                  max_distance=max_distance, warn=warn)
        return _with_full_palette(res, tab, include_full_palette, True)
    lut = _lookup_table(tab)
    colored = [r for r in lut if r["has_color"]]
    src = _unique(sources)
    res = [{"original": s, "matched": None, "color": None, "method": None,
            "candidates": None} for s in src]
    canon = [None if s is None else _canonicalize(s) for s in src]
    unpublished: list[str | None] = [None] * len(src)

    def settle_unpublished() -> None:
        for i, r in enumerate(res):
            if r["matched"] is None and unpublished[i] is not None:
                r["matched"], r["method"] = unpublished[i], "unpublished"

    for stage in stages:
        if stage not in _PRECISE:
            settle_unpublished()
        todo = [i for i, r in enumerate(res) if r["matched"] is None]
        if not todo:
            break
        for i in todo:
            s, cs = src[i], canon[i]
            if s is None or s == "":
                continue
            if stage == "exact":
                hit = [r for r in lut if r["kind"] == "name" and (
                    r["term"] == s if case_sensitive
                    else r["term"].lower() == s.lower())]
                # names that differ only in case: the one written as given wins
                same = [r for r in hit if r["term"] == s]
                hit = same or hit
            elif stage == "canonical":
                hit = [r for r in lut if r["kind"] == "name" and r["canon"] == cs]
            elif stage == "alias":
                hit = [r for r in lut if r["kind"] != "name" and r["canon"] == cs]
            elif stage == "fuzzy":
                hit = None
                if cs and colored:
                    d = [_norm_dist(r["canon"], cs) for r in colored]
                    m = min(d)
                    if m <= max_distance:
                        hit = [r for r, z in zip(colored, d, strict=True)
                               if z <= m + 1e-8]
            else:
                hit = _contains_hits(colored, cs) if cs and colored else None
            if not hit:
                continue
            if not any(r["has_color"] for r in hit):
                # known, but this palette publishes no colour for it
                if unpublished[i] is None:
                    unpublished[i] = hit[0]["name"]
                continue
            got = _settle([r for r in hit if r["has_color"]], s, stage, warn)
            res[i].update(matched=got["name"], color=got["color"],
                          method=got["method"], candidates=got["candidates"])
    settle_unpublished()
    return _with_full_palette(res, tab, include_full_palette, False)


def _match_with_backups(sources: list, palette: str | None, file: str | None,
                        stages: list[str], backups: list[str], primary: str | None,
                        **kw: Any) -> list[dict]:
    """With backups, the precise stages run across the palette and every
    backup before any loose stage: an alias in a backup beats a near spelling
    in the palette itself."""
    precise = [m for m in stages if m in _PRECISE]
    loose = [m for m in stages if m not in _PRECISE]
    passes = [precise, loose] if precise and loose else [precise + loose]
    keys = ("matched", "color", "method", "candidates")

    def is_open(r: dict) -> bool:
        return r["color"] is None and bool(r["original"])

    def take(todo: list[dict], pal: str | None, fl: str | None,
             m: list[str], name: str | None) -> None:
        if not todo:
            return
        by: dict = {}
        for row in energypal_match([r["original"] for r in todo], palette=pal,
                                   file=fl, method=m, **kw).to_pylist():
            by.setdefault(row["original"], row)
        for r in todo:
            got = by.get(r["original"])
            if got is not None and got["color"] is not None:
                r.update({k: got[k] for k in keys}, palette=name)

    res = energypal_match(sources, palette=palette, file=file, method=passes[0],
                          **kw).to_pylist()
    for r in res:
        r["palette"] = None if r["matched"] is None else primary
    for k, m in enumerate(passes):
        # a label the palette knows but leaves uncoloured is settled for it, as
        # without backups; only the backups go on to the loose stages
        if k > 0:
            take([r for r in res if is_open(r) and r["matched"] is None],
                 palette, file, m, primary)
        for b in backups:
            take([r for r in res if is_open(r)], b, None, m, b)
    return res


def _with_full_palette(res: list[dict], tab: pa.Table, include: bool,
                       backups: bool) -> pa.Table:
    """Appends the entries of the palette that nothing matched."""
    schema = (_MATCH_SCHEMA.append(pa.field("palette", pa.string())) if backups
              else _MATCH_SCHEMA)
    if include:
        names, cols = tab["name"].to_pylist(), tab["color"].to_pylist()
        matched = {r["matched"] for r in res}
        missing = set(n for n, c in zip(names, cols, strict=True)
                      if c is not None and c != "" and n not in matched)
        seen: set = set()
        for n, c in zip(names, cols, strict=True):
            if n in seen:
                continue
            seen.add(n)
            if n in missing:
                row = {"original": None, "matched": n, "color": c,
                       "method": "palette_fill", "candidates": None}
                if backups:
                    row["palette"] = tab["palette"][0].as_py()
                res.append(row)
    return pa.Table.from_pylist(res, schema=schema)


def energypal_colors(sources: Sequence[str | None] | str, palette: str | None = None,
                     file: str | None = None, method: str | Sequence[str] = "auto",
                     unmapped_color: str = "#999999", case_sensitive: bool = False,
                     max_distance: float = 0.4, warn: bool = True,
                     gradient: bool = False, spread: float = 0.10,
                     along: str = "lightness",
                     backup_palette: str | Sequence[str] | None = None,
                     adjust: dict[str, float] | None = None) -> NamedColors:
    """A colour for each label, named by the label; unmatched labels get
    `unmapped_color`. With `gradient`, labels sharing an entry are spread
    into shades of its colour. `adjust` ({"chroma": .., "lightness": ..}) is
    applied to the resolved colours by `energypal_adjust()`; None uses
    `options["energypal.adjust"]`, and {} turns it off."""
    along = _match_arg(along, ("lightness", "chroma"), "along")
    adj = _resolve_adjust(adjust)
    sources = [sources] if isinstance(sources, str) else [
        None if s is None else str(s) for s in sources]
    m = energypal_match(sources, palette=palette, file=file, method=method,
                        case_sensitive=case_sensitive, max_distance=max_distance,
                        warn=warn, backup_palette=backup_palette).to_pylist()
    by = {}
    for r in m:
        by.setdefault(r["original"], r)
    col = [by[s]["color"] or unmapped_color for s in sources]
    matched = [by[s]["matched"] for s in sources]
    if gradient:
        col = _apply_gradient(col, matched, spread, along)
    hit = [k for k, m in enumerate(matched) if m is not None]
    for k, c in zip(hit, _apply_adjust([col[k] for k in hit], adj), strict=True):
        col[k] = c
    return NamedColors(col, sources)


energypal_colours = energypal_colors
