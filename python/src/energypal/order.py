"""Palette ordering (port of R/order.R).

EVERYTHING HERE ARRANGES VISUALS. Orderings and the numeric properties behind
them order legends and chart series; they are indicative, not validated
figures, and must never be used in calculations.

An ordering is resolved from, in precedence order: an explicit sequence of
entry ids; a name declared in the palette's `orders:` block; a property
column, sorted descending; a computed ordering (spec, alpha, hue, lightness,
chroma).
"""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

import pyarrow as pa

from ._colour import to_hcl
from ._utils import _chr1, _collate, options
from .palettes import energypal_spec
from .table import BASE_COLS, _palette_table

COMPUTED_ORDERS = ("spec", "alpha", "hue", "lightness", "chroma")


def _spec_orders(spec: Mapping | None) -> dict[str, list[str]]:
    o = (spec or {}).get("orders")
    if not o:
        return {}
    out = {}
    for k, x in o.items():
        if isinstance(x, (str, list)):
            out[k] = [str(z) for z in (x if isinstance(x, list) else [x])]
        else:
            seq = (x or {}).get("_order")
            out[k] = [str(z) for z in (seq if isinstance(seq, list) else
                                       ([] if seq is None else [seq]))]
    return out


def _spec_order_meta(spec: Mapping, nm: str) -> dict:
    x = (spec.get("orders") or {}).get(nm)
    if x is None or isinstance(x, (str, list)):
        return {"note": None, "source": None, "url": None}
    return {"note": _chr1(x.get("_note")), "source": _chr1(x.get("_source")),
            "url": _chr1(x.get("_url"))}


def _resolve_order(tab: pa.Table, order: Any = None, spec: Mapping | None = None,
                   direction: float = 1) -> list[int]:
    """Row indices of `tab` in the requested order."""
    idx = list(range(tab.num_rows))
    if order is not None:
        seq = [order] if isinstance(order, str) else [str(z) for z in order]
        declared = _spec_orders(spec)
        if len(seq) > 1 or seq[0] not in (*COMPUTED_ORDERS, *declared,
                                           *tab.column_names):
            idx = _order_by_ids(tab, seq)
        else:
            key = seq[0]
            if key in declared:
                # a declared sequence wins over a like-named property
                idx = _order_by_ids(tab, declared[key])
            elif key in COMPUTED_ORDERS:
                idx = _order_computed(tab, key)
            else:
                # a property column, descending, entries without a value last
                v = _inherit_from_parent(tab[key].to_pylist(), tab)
                r = _xtfrm(v)
                idx = sorted(range(len(v)), key=lambda i: (
                    r[i] is None, 0 if r[i] is None else -r[i], i))
    try:
        if float(direction) == -1:
            idx = idx[::-1]
    except (TypeError, ValueError):
        pass
    return idx


def _missing(v: Any) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v))


def _xtfrm(v: list) -> list:
    """R's xtfrm(): numbers as they are, strings by rank (ties at the minimum)."""
    if all(_missing(z) or isinstance(z, (int, float)) for z in v):
        return [None if _missing(z) else z for z in v]
    keys = sorted({z for z in v if not _missing(z)}, key=_collate)
    rank, pos = {}, 1
    for z in keys:
        rank[z] = pos
        pos += sum(1 for w in v if w == z)
    return [None if _missing(z) else rank[z] for z in v]


def _first_index(tab: pa.Table) -> tuple[dict, dict]:
    parent_of: dict = {}
    idx_of: dict = {}
    for i, (n, p) in enumerate(zip(tab["name"].to_pylist(), tab["parent"].to_pylist(),
                                   strict=True)):
        parent_of.setdefault(n, p)
        idx_of.setdefault(n, i)
    return parent_of, idx_of


def _order_by_ids(tab: pa.Table, ids: list[str]) -> list[int]:
    """Order by a sequence of ids, an unnamed entry sorting right after its
    nearest named ancestor; entries with none go last, in file order."""
    anchor = _lift_to_set(tab["name"].to_pylist(), tab, set(ids))
    pos = {v: i for i, v in reversed(list(enumerate(ids)))}
    rank = [pos.get(a, len(ids)) if a is not None else len(ids) for a in anchor]
    return sorted(range(tab.num_rows), key=lambda i: (rank[i], i))


def _lift_to_set(names: list, tab: pa.Table, keep: set) -> list:
    parent_of, _ = _first_index(tab)
    out = []
    for nm in names:
        hit = None
        for _ in range(8):
            if nm is None:
                break
            if nm in keep:
                hit = nm
                break
            nm = parent_of.get(nm)
        out.append(hit)
    return out


def _inherit_from_parent(v: list, tab: pa.Table) -> list:
    """A subtype without its own figure takes its nearest ancestor's."""
    v = [None if _missing(z) else z for z in v]
    parent_of, idx_of = _first_index(tab)
    parents = tab["parent"].to_pylist()
    for i in [i for i, z in enumerate(v) if z is None]:
        nm = parents[i]
        for _ in range(8):
            if nm is None:
                break
            j = idx_of.get(nm)
            if j is not None and v[j] is not None:
                v[i] = v[j]
                break
            nm = parent_of.get(nm)
    return v


def _order_computed(tab: pa.Table, key: str) -> list[int]:
    n = tab.num_rows
    if key == "spec":
        return list(range(n))
    if key == "alpha":
        names = tab["name"].to_pylist()
        return sorted(range(n), key=lambda i: (_collate(names[i]), i))
    pos = {"hue": 0, "chroma": 1, "lightness": 2}[key]
    val = [to_hcl(c)[pos] if c is not None and c != "" else None
           for c in tab["color"].to_pylist()]
    return sorted(range(n), key=lambda i: (val[i] is None, val[i] or 0.0, i))


def energypal_orders(palette: str | None = None, file: str | None = None) -> pa.Table:
    """The orderings a palette offers: declared, numeric properties, computed;
    with each one's note, source and url."""
    spec = energypal_spec(palette=palette, file=file)
    tab = _palette_table(spec, palette if palette is not None
                         else options.get("energypal.palette", "carriers"))
    declared = _spec_orders(spec)
    rows = []
    for nm, seq in declared.items():
        m = _spec_order_meta(spec, nm)
        rows.append({"order": nm, "kind": "declared", "n": len(seq), **m})
    skip = {*BASE_COLS, "label_default", "palette"}
    for f in tab.schema:
        if f.name in skip or f.name in declared or not pa.types.is_floating(f.type):
            continue
        md = {k.decode(): v.decode() for k, v in (f.metadata or {}).items()}
        rows.append({"order": f.name, "kind": "property",
                     "n": tab[f.name].length() - tab[f.name].null_count,
                     "note": md.get("note"), "source": md.get("source"),
                     "url": md.get("url")})
    for c in COMPUTED_ORDERS:
        rows.append({"order": c, "kind": "computed", "n": tab.num_rows,
                     "note": "Computed from the palette itself. Presentation only.",
                     "source": None, "url": None})
    s = pa.string()
    return pa.Table.from_pylist(rows, schema=pa.schema([
        ("order", s), ("kind", s), ("n", pa.int32()), ("note", s), ("source", s),
        ("url", s)]))


def energypal_sort(x: Sequence[str | None] | str, order: Any,
                   palette: str | None = None, file: str | None = None,
                   direction: float = 1,
                   backup_palette: str | Sequence[str] | None = None) -> list[str]:
    """The distinct labels of `x` in the order of a palette ordering.

    Labels are resolved with `energypal_match()`; one that cannot be resolved,
    or that the ordering does not reach, is placed last. Labels resolved in a
    `backup_palette` follow those of `palette`, in the backup's ordering of
    the same name. R returns a factor; here the ordered labels serve as
    `hue_order`, `category_orders` or the categories of a
    `pandas.Categorical`. Presentation only.
    """
    from .mapping import energypal_match
    from .table import energypal_table

    x = [x] if isinstance(x, str) else list(x)
    levels = list(dict.fromkeys(str(v) for v in x if not _missing(v)))
    if not levels:
        return []
    backups = ([] if backup_palette is None else [backup_palette]
               if isinstance(backup_palette, str) else list(backup_palette))
    m = energypal_match(levels, palette=palette, file=file, warn=False,
                        backup_palette=backups or None)
    matched = dict(zip(m["original"].to_pylist(), m["matched"].to_pylist(),
                       strict=True))
    found_in = (dict(zip(m["original"].to_pylist(), m["palette"].to_pylist(),
                         strict=True)) if backups else {})
    tab = energypal_table(palette=palette, file=file, include_groups=True,
                          order=order)
    main = tab["palette"][0].as_py() if tab.num_rows else None

    def positions(t: pa.Table) -> dict:
        pos: dict = {}
        for i, n in enumerate(t["name"].to_pylist()):
            pos.setdefault(n, i)
        return pos

    pos = positions(tab)
    rank: list = []
    for lv in levels:
        p = found_in.get(lv)
        rank.append(None if p is not None and p != main else pos.get(matched.get(lv)))
    base = tab.num_rows
    for b in backups:
        here = [i for i, lv in enumerate(levels) if found_in.get(lv) == b]
        if not here:
            continue
        btab = energypal_table(palette=b, include_groups=True, order=order)
        bpos = positions(btab)
        for i in here:
            r = bpos.get(matched.get(levels[i]))
            rank[i] = None if r is None else base + r
        base += btab.num_rows
    for i, r in enumerate(rank):
        if r is None:
            rank[i], base = base, base + 1
    out = [levels[i] for i in sorted(range(len(levels)), key=lambda i: (rank[i], i))]
    try:
        if float(direction) == -1:
            out = out[::-1]
    except (TypeError, ValueError):
        pass
    return out
