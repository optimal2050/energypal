"""Palette flattening and colour extraction (port of R/energypal.R).

A palette specification is a tree of nodes; this turns it into a flat table
(one row per node: name, level, parent, color, type, path, branch, labels,
aliases, user properties, label_default, palette) and the table into named
colours.
"""
from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pyarrow as pa

from ._colour import colour_ramp
from ._utils import _chr1, _stop, options
from .palettes import _palette_file, _palette_stops, _palette_type, energypal_spec


def _id_words(x: str) -> str:
    """The label of an entry that declares none: its identifier in words (port
    of `.id_words()`)."""
    out = re.sub(r"_+", " ", x)
    out = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", out)
    out = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", out)
    return re.sub(r"^([a-z]) ", r"\1-", out)

_LABEL_KEYS = ("_color", "_short", "_long", "_aliases")
BASE_COLS = ("name", "level", "parent", "color", "type", "path", "branch",
             "label_short", "label_long", "aliases")
_PROV_KEYS = ("note", "source", "url", "unit")


class NamedColors(list):
    """Hex colours with names: R's named character vector.

    A list of colours (what plotting libraries take), with `names` alongside;
    indexing by a string returns the colour of the first entry of that name.
    """

    def __init__(self, colors: Sequence[str] = (),
                 names: Sequence[str | None] | None = None) -> None:
        super().__init__(colors)
        self.names = None if names is None else list(names)

    def __getitem__(self, i):
        if isinstance(i, str):
            if self.names is None or i not in self.names:
                raise KeyError(i)
            return list.__getitem__(self, self.names.index(i))
        out = list.__getitem__(self, i)
        if isinstance(i, slice):
            return NamedColors(out, None if self.names is None else self.names[i])
        return out

    def as_dict(self) -> dict[str | None, str]:
        """{name: colour}; with repeated names the first one wins."""
        out: dict = {}
        for k, v in zip(self.names or [], self, strict=False):
            out.setdefault(k, v)
        return out

    def __repr__(self) -> str:
        if self.names is None:
            return "NamedColors(%s)" % list.__repr__(self)
        return "NamedColors(%s)" % ", ".join("%s=%s" % kv for kv in
                                             zip(self.names, self, strict=True))


def _is_prop_key(k: str) -> bool:
    return k.startswith("_") and k not in _LABEL_KEYS


def _node_row(name: str, level: int, parent: str | None, color: Any, type: str,
              path: str, branch: str | None, label_short: Any = None,
              label_long: Any = None, aliases: Any = None,
              props: dict | None = None) -> dict:
    return {"name": name, "level": level, "parent": parent, "color": color,
            "type": type, "path": path, "branch": branch,
            "label_short": label_short, "label_long": label_long,
            "aliases": aliases, ".props": props or {}}


def _walk_nodes(x: Mapping, level: int = 1, parent: str | None = None,
                path_prefix: str | None = None, top_group: str | None = None,
                rows: list | None = None) -> list:
    rows = [] if rows is None else rows
    for nm, node in x.items():
        nm = str(nm)
        if node is None:
            continue
        current = nm if path_prefix is None else "%s>%s" % (path_prefix, nm)
        if isinstance(node, str):
            rows.append(_node_row(nm, level, parent, node, "carrier", current,
                                  nm if level == 1 else top_group))
            continue
        if not isinstance(node, Mapping):
            continue
        keys = [str(k) for k in node]
        color = _chr1(node.get("_color")) if node.get("_color") is not None else None
        subtypes = node.get("subtypes")
        has_subtypes = isinstance(subtypes, Mapping) and len(subtypes) > 0
        child_names = [k for k in keys if not k.startswith("_") and k != "subtypes"]
        has_children = len(child_names) > 0
        prop_keys = [k for k in keys if _is_prop_key(k)]
        type_ = "group" if level == 1 and has_children else "carrier"
        branch = nm if level == 1 else top_group
        aliases = node.get("_aliases")
        rows.append(_node_row(
            nm, level, parent, color, type_, current, branch,
            label_short=_chr1(node.get("_short")) if node.get("_short") is not None
            else None,
            label_long=_chr1(node.get("_long")) if node.get("_long") is not None
            else None,
            aliases=";".join(_chr1(a) or "NA" for a in
                             (aliases if isinstance(aliases, list) else [aliases]))
            if aliases is not None else None,
            props={k[1:]: node[k] for k in prop_keys}))
        if has_subtypes:
            for sn, scol in subtypes.items():
                # a subtype is a bare colour, or a map with a colour and labels
                sub = scol if isinstance(scol, Mapping) else {}
                al = sub.get("_aliases")
                rows.append(_node_row(
                    str(sn), level + 1, nm,
                    scol if isinstance(scol, str) else _chr1(sub.get("_color")),
                    "subtype", "%s>%s" % (current, sn), branch,
                    label_short=_chr1(sub.get("_short")),
                    label_long=_chr1(sub.get("_long")),
                    aliases=";".join(_chr1(a) or "NA" for a in
                                     (al if isinstance(al, list) else [al]))
                    if al is not None else None))
        if has_children:
            _walk_nodes({k: node[k] for k in child_names}, level + 1, nm, current,
                        nm if level == 1 else top_group, rows)
    return rows


def _as_number(v: Any) -> float:
    if v is None:
        return math.nan
    if isinstance(v, list):
        if not v:
            return math.nan
        v = v[0]
    try:
        return float(v)
    except (TypeError, ValueError):
        return math.nan


def _palette_table(spec: Mapping, palette_name: str | None = None) -> pa.Table:
    """Flatten an already-loaded specification."""
    if not spec.get("colors"):
        _stop("palette has no `colors:` block")
    rows = _walk_nodes(spec["colors"])
    cols: dict[str, pa.Array] = {}
    for k in BASE_COLS:
        cols[k] = pa.array([r[k] for r in rows],
                           pa.int32() if k == "level" else pa.string())
    fields = [pa.field(k, cols[k].type) for k in BASE_COLS]
    prop_names = list(dict.fromkeys(p for r in rows for p in r[".props"]))
    props_meta = spec.get("properties") or {}
    for p in prop_names:
        vals = [r[".props"].get(p) for r in rows]
        num = [_as_number(v) for v in vals]
        if all(math.isnan(z) for z in num) and any(v is not None for v in vals):
            arr = pa.array([_chr1(v) for v in vals], pa.string())
        else:
            arr = pa.array([None if math.isnan(z) else z for z in num], pa.float64())
        meta = props_meta.get(p)
        md = None
        if meta is not None:
            md = {k: _chr1(meta.get("_" + k)) for k in _PROV_KEYS}
            md = {k.encode(): v.encode() for k, v in md.items() if v is not None}
        cols[p] = arr
        fields.append(pa.field(p, arr.type, metadata=md or None))
    lshort = cols["label_short"].to_pylist()
    llong = cols["label_long"].to_pylist()
    names = cols["name"].to_pylist()
    cols["label_default"] = pa.array(
        [lg if lg is not None and lg != "" else (sh if sh is not None and sh != ""
                                                 else _id_words(n))
         for lg, sh, n in zip(llong, lshort, names, strict=True)], pa.string())
    cols["palette"] = pa.array([palette_name] * len(rows), pa.string())
    fields += [pa.field("label_default", pa.string()), pa.field("palette", pa.string())]
    return pa.Table.from_arrays(list(cols.values()), schema=pa.schema(fields))


def _reverse(direction: Any) -> bool:
    try:
        return float(direction) == -1
    except (TypeError, ValueError):
        return False


def energypal_table(palette: str | None = None, file: str | None = None,
                    include_groups: bool = True, order: Any = None,
                    direction: float = 1) -> pa.Table:
    """The palette as a flat table, one row per entry (or per stop, for a
    continuous palette). Property columns carry their provenance (note,
    source, url, unit) as field metadata."""
    from .order import _resolve_order

    path = _palette_file(palette, file)
    nm = Path(path).name.removesuffix(".yml") if file is not None else (
        palette if palette is not None
        else options.get("energypal.palette", "carriers"))
    spec = energypal_spec(palette=palette, file=file)
    if _palette_type(spec) == "continuous":
        stops = _palette_stops(spec)
        brk = [float(b) for b in _flat(spec.get("breaks"))]
        k = len(stops)
        out = pa.table({
            "position": pa.array(range(1, k + 1), pa.int32()),
            "color": pa.array(stops, pa.string()),
            "break_min": pa.array(([None, *brk] + [None] * k)[:k] if brk
                                  else [None] * k, pa.float64()),
            "break_max": pa.array(([*brk, None] + [None] * k)[:k] if brk
                                  else [None] * k, pa.float64()),
            "type": pa.array(["stop"] * k, pa.string()),
            "palette": pa.array([nm] * k, pa.string())})
        if _reverse(direction):
            out = out.take(pa.array(range(k - 1, -1, -1)))
        return out
    df = _palette_table(spec, nm)
    if not include_groups:
        df = df.filter(pa.array([t != "group" for t in df["type"].to_pylist()]))
    return df.take(pa.array(_resolve_order(df, order, spec, direction), pa.int64()))


def _flat(x: Any) -> list:
    if x is None:
        return []
    if isinstance(x, list):
        return [z for v in x for z in _flat(v)]
    return [x]


def energypal(palette: str | None = None, n: float | None = None,
              file: str | None = None, order: Any = None, direction: float = 1,
              include_groups: bool = False, include_carriers: bool = True,
              include_subtypes: bool = False, label_style: str = "id",
              drop_na_colors: bool = True, unique_names: bool = True,
              adjust: dict[str, float] | None = None) -> NamedColors:
    """The palette's colours, named; for a continuous palette the stops, or `n`
    colours interpolated along them (unnamed). `adjust` ({"chroma": ..,
    "lightness": ..}) is applied to the returned colours by
    `energypal_adjust()`; None uses `options["energypal.adjust"]`, {} turns
    it off. `energypal_table()` keeps the original colours."""
    from ._utils import _match_arg
    from .adjust import _apply_adjust, _resolve_adjust
    from .order import _resolve_order

    adj = _resolve_adjust(adjust)

    label_style = _match_arg(label_style, ("id", "short", "long", "default"),
                             "label_style")
    spec = energypal_spec(palette=palette, file=file)
    if _palette_type(spec) == "continuous":
        stops = _palette_stops(spec)
        if _reverse(direction):
            stops = stops[::-1]
        if n is None:
            return NamedColors(_apply_adjust(stops, adj))
        if not _is_count(n):
            _stop("`n` must be a single positive number.")
        return NamedColors(_apply_adjust(colour_ramp(stops, n), adj))
    tab = energypal_table(palette=palette, file=file, include_groups=True)
    types = tab["type"].to_pylist()
    keep = [(include_groups and t == "group") or (include_carriers and t == "carrier")
            or (include_subtypes and t == "subtype") for t in types]
    tab = tab.filter(pa.array(keep, pa.bool_()))
    if drop_na_colors:
        tab = tab.filter(pa.array([c is not None and c != ""
                                   for c in tab["color"].to_pylist()], pa.bool_()))
    if tab.num_rows == 0:
        return NamedColors([], [])
    tab = tab.take(pa.array(_resolve_order(tab, order, spec, direction), pa.int64()))
    name = tab["name"].to_pylist()

    def pick(col: str) -> list[str]:
        return [v if v is not None and v != "" else _id_words(n_)
                for v, n_ in zip(tab[col].to_pylist(), name, strict=True)]

    names = {"id": name, "short": pick("label_short"), "long": pick("label_long"),
             "default": tab["label_default"].to_pylist()}[label_style]
    if unique_names:
        counts: dict = {}
        for z in names:
            counts[z] = counts.get(z, 0) + 1
        seen: dict = {}
        out = []
        for z in names:
            seen[z] = seen.get(z, 0) + 1
            out.append("%s_%d" % (z, seen[z]) if counts[z] > 1 else z)
        names = out
    res = NamedColors(tab["color"].to_pylist(), names)
    if n is not None:
        if not _is_count(n):
            _stop("`n` must be a single positive number.")
        if n > len(res):
            from ._utils import _num

            _stop("palette has %d colours; `n = %s` is too many." % (len(res), _num(n)))
        res = res[:int(n)]
    return NamedColors(_apply_adjust(list(res), adj), res.names)


def _is_count(n: Any) -> bool:
    return isinstance(n, (int, float)) and not isinstance(n, bool) and n >= 1
