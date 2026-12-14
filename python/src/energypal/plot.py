"""matplotlib colormaps and the palette display.

The counterparts of R's continuous and binned ggplot2 scales and of
`energypal_show()`. Needs the optional matplotlib:
`pip install energypal[plot]`.

Discrete palettes need nothing from here: `energypal_colors(labels)` returns
the colours plotting libraries take, and `.as_dict()` the label-to-colour map.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ._colour import colour_ramp
from .adjust import _apply_adjust, _resolve_adjust
from ._utils import _chr1, _match_arg, _stop, options
from .palettes import _palette_type, energypal_spec
from .table import _flat, energypal, energypal_table

_BAR_HALF = 0.42
_EDGE = "#666666"


def _mpl() -> Any:
    try:
        import matplotlib
    except ImportError:
        _stop("this function needs matplotlib: pip install matplotlib")
    return matplotlib


def _need_continuous(palette: str | None, file: str | None, fn: str) -> dict:
    spec = energypal_spec(palette=palette, file=file)
    if _palette_type(spec) != "continuous":
        _stop("%s() needs a continuous palette; for a discrete one use "
              "energypal_colors()." % fn)
    return spec


def energypal_cmap(palette: str = "windatlas", file: str | None = None,
                   direction: float = 1, n: int = 256,
                   adjust: dict[str, float] | None = None) -> Any:
    """A continuous palette as a matplotlib `LinearSegmentedColormap` of `n`
    levels, its stops evenly spaced. Interpolation between stops is
    matplotlib's (in RGB). `adjust` is applied to the stops, as in
    `energypal()`."""
    mpl = _mpl()
    spec = _need_continuous(palette, file, "energypal_cmap")
    stops = list(energypal(palette=palette, file=file, direction=direction,
                           adjust=adjust))
    name = _chr1((spec.get("meta") or {}).get("name")) or "energypal"
    return mpl.colors.LinearSegmentedColormap.from_list(name, stops, N=n)


def energypal_binned(palette: str = "windatlas", file: str | None = None,
                     breaks: Sequence[float] | None = None,
                     direction: float = 1,
                     adjust: dict[str, float] | None = None) -> tuple[Any, Any]:
    """A continuous palette as `(cmap, norm)` for binned drawing: one declared
    colour per declared bin, whatever range the data spans. `breaks` defaults
    to the palette's own; values below the first and above the last take the
    first and last colour. Pass both to matplotlib: `cmap=cmap, norm=norm`.
    `adjust` is applied to the colours, as in `energypal()`."""
    mpl = _mpl()
    spec = _need_continuous(palette, file, "energypal_binned")
    brk = [float(b) for b in _flat(spec.get("breaks") if breaks is None else
                                   list(breaks))]
    if not brk:
        _stop("palette declares no `breaks:`; pass `breaks =` explicitly.")
    if len(brk) < 2:
        _stop("`breaks` must hold at least two values: matplotlib's BoundaryNorm "
              "needs one bounded bin.")
    brk = sorted(brk)
    cols = list(energypal(palette=palette, file=file, direction=direction,
                          adjust=adjust))
    # n breaks bound n + 1 bins; a palette with fewer colours repeats its last
    cols = [cols[min(i, len(cols) - 1)] for i in range(len(brk) + 1)]
    name = _chr1((spec.get("meta") or {}).get("name")) or "energypal"
    cmap = mpl.colors.ListedColormap(cols, name=name)
    norm = mpl.colors.BoundaryNorm(brk, ncolors=len(cols), extend="both")
    return cmap, norm


def energypal_show(palette: str | Sequence[str] | None = None,
                   n: float | None = None, file: str | None = None,
                   label_style: str = "default", include_groups: bool = False,
                   include_subtypes: bool = False, show_hex: bool = True,
                   layout: str = "auto", ncol: int | None = None,
                   adjust: dict[str, float] | None = None) -> Any:
    """Draw a palette, or several as aligned rows (one row per palette, one
    column per entry). With `layout="rows"`, each discrete palette is drawn
    on rows of its own: a swatch per entry with the palette's own label
    underneath, `ncol` swatches in a row. `adjust` is applied to the colours
    drawn, as in `energypal()`; {} shows the palette as published. Returns the
    matplotlib `Figure`."""
    _mpl()
    adjust = _resolve_adjust(adjust)
    label_style = _match_arg(label_style, ("default", "id", "short", "long"),
                             "label_style")
    layout = _match_arg(layout, ("auto", "rows"), "layout")
    if palette is None and file is None:
        palette = options.get("energypal.palette", "carriers")
    if isinstance(palette, (list, tuple)) and len(palette) == 1 and file is None:
        palette = palette[0]

    if layout == "rows":
        if ncol is not None and (isinstance(ncol, bool) or ncol != int(ncol)
                                 or ncol < 1):
            _stop("`ncol` must be a positive whole number")
        if file is not None:
            shown = [str(file).replace("\\", "/").rsplit("/", 1)[-1]]
            specs = [energypal_spec(file=file)]
        else:
            shown = [palette] if isinstance(palette, str) else list(palette)
            specs = [energypal_spec(palette=p) for p in shown]
        for nm, spec in zip(shown, specs, strict=True):
            if _palette_type(spec) == "continuous":
                _stop('`layout = "rows"` draws discrete palettes; `%s` is continuous'
                      % nm)
        pals = [energypal(palette=None if file is not None else p, n=n, file=file,
                          label_style=label_style, include_groups=include_groups,
                          include_subtypes=include_subtypes, adjust=adjust)
                for p in shown]
        return _show_rows(shown, pals, None if ncol is None else int(ncol))

    if file is not None or isinstance(palette, str):
        spec = energypal_spec(palette=palette, file=file)
        title = str(file).replace("\\", "/").rsplit("/", 1)[-1] if file else palette
        if _palette_type(spec) == "continuous":
            pal = energypal(palette=palette, n=n, file=file, adjust=adjust)
            return _show_ramp(list(pal), title,
                              [float(b) for b in _flat(spec.get("breaks"))],
                              _chr1((spec.get("meta") or {}).get("unit")))
        pal = energypal(palette=palette, n=n, file=file, label_style=label_style,
                        include_groups=include_groups,
                        include_subtypes=include_subtypes, adjust=adjust)
        return _show_one(pal, title, show_hex)

    names = list(palette)
    specs = [energypal_spec(palette=p) for p in names]
    continuous = [_palette_type(s) == "continuous" for s in specs]
    pals = [energypal(palette=p, n=n, label_style="id",
                      include_groups=include_groups,
                      include_subtypes=include_subtypes, adjust=adjust)
            for p in names]
    if all(continuous):
        return _show_ramps(names, pals, specs)
    labels = _common_labels([p for p, c in zip(names, continuous, strict=True)
                             if not c], label_style)
    return _show_many(names, pals, labels, continuous)


def _common_labels(palettes: list[str], label_style: str) -> dict[str, str]:
    """id -> display label, from the first palette that defines each id."""
    if label_style == "id":
        return {}
    col = "label_" + label_style
    out: dict[str, str] = {}
    for p in palettes:
        tab = energypal_table(p, include_groups=True)
        for nm, lab in zip(tab["name"].to_pylist(), tab[col].to_pylist(),
                           strict=True):
            if lab and nm not in out:
                out[nm] = lab
    return out


def _axes(width: float, height: float, xlim: tuple, ylim: tuple) -> tuple[Any, Any]:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(width, height), layout="constrained")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks([])
    ax.set_yticks([])
    return fig, ax


def _rect(ax: Any, x0: float, y0: float, x1: float, y1: float, **kw: Any) -> None:
    from matplotlib.patches import Rectangle

    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, **kw))


def _show_one(pal: Any, title: str, show_hex: bool) -> Any:
    k = len(pal)
    if not k:
        _stop("palette is empty")
    fig, ax = _axes(5, 0.6 + 0.28 * k, (0, 1), (k + 0.5, 0.5))
    ax.set_title(title)
    for i, (col, nm) in enumerate(zip(pal, pal.names, strict=True), start=1):
        _rect(ax, 0.02, i - 0.4, 0.22, i + 0.4, facecolor=col, edgecolor=_EDGE,
              linewidth=0.5)
        ax.text(0.26, i, "%s   %s" % (nm, col) if show_hex else nm, va="center",
                ha="left", fontsize=9)
    return fig


def _wrap3(lab: str, chars: int) -> list[str]:
    """The words of a label on up to three lines of about `chars` characters."""
    import textwrap

    lines = textwrap.wrap(lab, width=chars, break_long_words=False,
                          break_on_hyphens=False) or [lab]
    return lines if len(lines) <= 3 else lines[:2] + [" ".join(lines[2:])]


def _show_rows(names: list[str], pals: list, ncol: int | None) -> Any:
    """Each palette on rows of its own: a swatch per entry with its label
    underneath. A palette longer than a row continues on further rows of
    about equal length."""
    if not all(len(p) for p in pals):
        _stop("palette is empty")
    cap = ncol if ncol is not None else min(max(len(p) for p in pals), 11)
    rows = []
    for p, pal in enumerate(pals):
        labels, colours, at = list(pal.names), list(pal), 0
        for i, size in enumerate(_split_rows(len(pal), -(-len(pal) // cap))):
            rows.append((p, labels[at:at + size], colours[at:at + size], i == 0))
            at += size
    grid = ncol if ncol is not None else max(len(r[1]) for r in rows)
    chars, line, gap, swatch = 14, 0.15, 0.08, 0.32
    wrapped = [[_wrap3(lab, chars) for lab in r[1]] for r in rows]
    under = [max(len(w) for w in ws) * line + 0.05 for ws in wrapped]
    height = sum(under) + len(rows) * (gap + swatch) + 0.1
    fig, ax = _axes(1.3 + 0.85 * grid, height, (0, grid), (height, 0))
    y, ticks = 0.0, []
    for (p, _labels, colours, head), ws, room in zip(rows, wrapped, under,
                                                      strict=True):
        y0, y1 = y + gap, y + gap + swatch
        for j, (col, lines) in enumerate(zip(colours, ws, strict=True)):
            _rect(ax, j, y0, j + 1, y1, facecolor=col, edgecolor="white",
                  linewidth=0.6)
            longest = max(len(ln) for ln in lines)
            ax.text(j + 0.5, y1 + 0.03, "\n".join(lines), ha="center", va="top",
                    fontsize=8 * min(1, chars / longest))
        # a palette longer than a row: mark its further rows as its own
        ticks.append(((y0 + y1) / 2, names[p] if head else "(cont.)", head))
        y = y1 + room
    ax.set_yticks([t[0] for t in ticks])
    ax.set_yticklabels([t[1] for t in ticks], fontsize=9)
    for lab, (_, _, head) in zip(ax.get_yticklabels(), ticks, strict=True):
        if not head:
            lab.set_fontsize(8)
            lab.set_color("0.45")
    return fig


def _show_ramp(pal: list[str], title: str, breaks: list[float],
               unit: str | None) -> Any:
    k = len(pal)
    if not k:
        _stop("palette is empty")
    fig, ax = _axes(7, 1.7 if breaks else 1.1, (0.5, k + 0.5), (0, 1))
    ax.set_title(title if unit is None else "%s  (%s)" % (title, unit))
    for i, col in enumerate(pal, start=1):
        _rect(ax, i - 0.5, 0, i + 0.5, 1, facecolor=col, edgecolor="none")
    _rect(ax, 0.5, 0, k + 0.5, 1, facecolor="none", edgecolor=_EDGE, linewidth=0.5)
    if breaks:
        # breaks sit between bins: break j is the boundary after colour j
        idx = list(range(len(breaks)))
        if len(breaks) > 12:
            step = (len(breaks) - 1) / 9
            idx = sorted({round(j * step) for j in range(10)})
        ax.set_xticks([j + 1.5 for j in idx])
        ax.set_xticklabels(["%g" % breaks[j] for j in idx], rotation=90, fontsize=8)
        ax.tick_params(axis="x", length=3, color=_EDGE)
    return fig


def _show_ramps(names: list[str], pals: list, specs: list) -> Any:
    np_ = len(pals)
    fig, ax = _axes(7, 0.5 + 0.45 * np_, (0, 1), (np_ + 0.5, 0.5))
    ends = []
    for r, (pal, spec) in enumerate(zip(pals, specs, strict=True), start=1):
        k = len(pal)
        for j, col in enumerate(pal):
            _rect(ax, j / k, r - _BAR_HALF, (j + 1) / k, r + _BAR_HALF,
                  facecolor=col, edgecolor="none")
        _rect(ax, 0, r - _BAR_HALF, 1, r + _BAR_HALF, facecolor="none",
              edgecolor=_EDGE, linewidth=0.5)
        b = [float(v) for v in _flat(spec.get("breaks"))]
        unit = _chr1((spec.get("meta") or {}).get("unit")) or ""
        ends.append("%g - %g %s" % (min(b), max(b), unit) if b else "")
    ax.set_yticks(range(1, np_ + 1))
    ax.set_yticklabels(names, fontsize=9)
    right = ax.secondary_yaxis("right")
    right.set_yticks(range(1, np_ + 1))
    right.set_yticklabels(ends, fontsize=8)
    right.tick_params(length=0)
    right.spines["right"].set_visible(False)
    return fig


def _show_many(names: list[str], pals: list, labels: dict[str, str],
               continuous: list[bool]) -> Any:
    entries: list[str] = []
    for pal, cont in zip(pals, continuous, strict=True):
        if not cont:
            entries += [nm for nm in pal.names if nm not in entries]
    ne, np_ = len(entries), len(pals)
    if not ne:
        _stop("palettes are empty")
    fig, ax = _axes(max(5, 0.3 * ne + 1.5), 1.6 + 0.45 * np_, (0.5, ne + 0.5),
                    (np_ + 0.5, 0.5))
    for r, (pal, cont) in enumerate(zip(pals, continuous, strict=True), start=1):
        if cont:
            # no entries to align on: the ramp spans the row
            for c, col in enumerate(colour_ramp(list(pal), ne), start=1):
                _rect(ax, c - 0.5, r - _BAR_HALF, c + 0.5, r + _BAR_HALF,
                      facecolor=col, edgecolor="none")
            _rect(ax, 0.5, r - _BAR_HALF, ne + 0.5, r + _BAR_HALF, facecolor="none",
                  edgecolor=_EDGE, linewidth=0.5)
            continue
        have = pal.as_dict()
        for c, nm in enumerate(entries, start=1):
            if nm in have:
                _rect(ax, c - 0.5, r - _BAR_HALF, c + 0.5, r + _BAR_HALF,
                      facecolor=have[nm], edgecolor="white", linewidth=0.6)
    ax.set_yticks(range(1, np_ + 1))
    ax.set_yticklabels(names, fontsize=9)
    ax.set_xticks(range(1, ne + 1))
    ax.set_xticklabels([labels.get(nm, nm) for nm in entries], rotation=90,
                       fontsize=8)
    return fig


def energypal_show_nested(palette: str | Sequence[str] | None = None,
                          order: Any = None, direction: float = 1,
                          label_style: str = "default",
                          ncol: int = 1, link: str | None = None,
                          adjust: dict[str, float] | None = None) -> Any:
    """Draw palettes as nested, vertical charts of their trees: one column
    per level, as deep as the palette goes, one row per leaf, each entry
    spanning the leaves beneath it and an entry with nothing beneath it
    spanning the columns to its right. Several palettes are drawn side by
    side. With `link`, a last column shows the entries of that palette each
    entry is linked to (the carrier of a process, the processes of a
    carrier), through the property one of the two declares as naming entries
    of the other.
    With `order`, the ordering applies within each level, and each group
    follows its highest-ranked member. With `ncol` above 1, each palette is
    cut between groups into columns of about equal height, drawn side by
    side; a group is never split. `adjust` is applied to the colours drawn,
    as in `energypal()`; {} shows the palette as published. Returns the
    matplotlib `Figure`; the cells drawn are in its `energypal_cells`
    attribute."""
    _mpl()
    adjust = _resolve_adjust(adjust)
    import matplotlib.pyplot as plt

    label_style = _match_arg(label_style, ("default", "id", "short", "long"),
                             "label_style")
    if palette is None:
        palette = options.get("energypal.palette", "carriers")
    if not isinstance(ncol, int) or isinstance(ncol, bool) or ncol < 1:
        raise ValueError("`ncol` must be a positive whole number")
    names = [palette] if isinstance(palette, str) else list(palette)
    cells = {p: _nested_cells(p, order, direction, label_style, link)
             for p in names}
    for x in cells.values():
        for c, col in zip(x["cells"],
                          _apply_adjust([c["color"] for c in x["cells"]], adjust),
                          strict=True):
            c["color"] = col
    # one panel per column of each palette
    panels = []
    for p in names:
        x = cells[p]
        first = _nested_breaks(x, ncol)
        last = [f - 1 for f in first[1:]] + [x["rows"]]
        for i, (lo, hi) in enumerate(zip(first, last, strict=True)):
            part = [dict(c, **{"from": max(c["from"], lo) - lo + 1,
                               "to": min(c["to"], hi) - lo + 1})
                    for c in x["cells"] if c["to"] >= lo and c["from"] <= hi]
            panels.append((p if i == 0 else "",
                           {"cells": part, "frames": x["frames"],
                            "rows": hi - lo + 1}))
    rows = max(x["rows"] for _, x in panels)
    fig, axes = plt.subplots(1, len(panels), squeeze=False, layout="constrained",
                             figsize=(4.2 * len(panels), 0.9 + 0.17 * rows))
    texts = []
    for ax, (title, x) in zip(axes[0], panels, strict=True):
        texts += _draw_nested(ax, title, x, rows)
    # shrink each label to the width of its cell, as R does
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax, t, width in texts:
        avail = abs(ax.transData.transform((width, 0))[0]
                    - ax.transData.transform((0, 0))[0]) * 0.92
        used = t.get_window_extent(renderer).width
        if used > avail > 0:
            t.set_fontsize(t.get_fontsize() * avail / used)
    fig.energypal_cells = {p: c["cells"] for p, c in cells.items()}
    return fig


def _nested_breaks(x: dict, ncol: int) -> list[int]:
    """The first row of each of `ncol` columns of a nested chart: the chart is
    cut only where a cell of the first frame begins, so a group stays in one
    column, at the cut nearest to an equal share of the rows."""
    group = x["frames"][0]
    starts = sorted({c["from"] for c in x["cells"]
                     if c["frame"] == group and c["from"] > 1})
    if ncol < 2 or not starts:
        return [1]
    cuts = []
    for i in range(1, ncol):
        want = x["rows"] * i / ncol + 1
        cuts.append(min(starts, key=lambda s: (abs(s - want), s)))
    return sorted({1, *cuts})


def _palette_levels(palette: str, depth: int) -> list[str]:
    """The names of the first `depth` levels of a palette's tree: those it
    declares (`meta.levels`), else group, carrier and type, and "level k"
    beyond them."""
    lev = list((energypal_spec(palette).get("meta") or {}).get("levels")
               or ("group", "carrier", "type"))
    lev += [f"level {k}" for k in range(len(lev) + 1, depth + 1)]
    return lev[:depth]


def _split_rows(h: int, k: int) -> list[int]:
    """`h` rows shared out among `k` cells, as evenly as whole rows allow."""
    return [h // k + (1 if i < h % k else 0) for i in range(k)]


def _cell_label(r: dict, label_style: str) -> str:
    """The label of a palette table row in a label style; an entry with no
    label of that style shows its default one, in words."""
    col = {"id": "name", "default": "label_default", "short": "label_short",
           "long": "label_long"}[label_style]
    return r.get(col) or (r["name"] if label_style == "id" else r["label_default"])


def _entry_row(tab: list[dict], name: str) -> int | None:
    """The row of a palette table an entry name stands for: the entry itself
    where a group shares its name."""
    hits = [i for i, r in enumerate(tab) if r["name"] == name]
    if not hits:
        return None
    own = [i for i in hits if tab[i]["type"] != "group"]
    return own[0] if own else hits[0]


def _link_property(palette: str, target: str) -> str | None:
    """The property of `palette` whose values name entries of `target`, as its
    declaration says (`_palette:`); None where it has none."""
    props = energypal_spec(palette).get("properties") or {}
    for nm, p in props.items():
        if isinstance(p, Mapping) and _chr1(p.get("_palette")) == target:
            return str(nm)
    return None


def _nested_links(palette: str, link: Any, tab: list[dict],
                  label_style: str) -> dict:
    """The entries of the palette `link` that the entries of `palette` are
    linked to: by a property of `palette` naming them, or by a property of
    `link` naming entries of `palette`. Returns the header of the link column
    and, per row of `tab`, the linked entries."""
    if not isinstance(link, str) or not link:
        _stop("`link` must be the name of one palette.")
    other = energypal_table(link, include_groups=True).to_pylist()

    def entry(j: int) -> dict:
        return {"name": other[j]["name"],
                "label": _cell_label(other[j], label_style),
                "color": other[j]["color"]}

    own = _link_property(palette, link)
    back = _link_property(link, palette)
    of: dict[int, list[dict]] = {}
    if own is not None:
        for i, r in enumerate(tab):
            if r.get(own):
                j = _entry_row(other, r[own])
                if j is not None:
                    of[i] = [entry(j)]
        frame = own
    elif back is not None:
        for j, r in enumerate(other):
            if r.get(back):
                i = _entry_row(tab, r[back])
                if i is not None:
                    of.setdefault(i, []).append(entry(j))
        frame = link
    else:
        _stop(f"no link between '{palette}' and '{link}': neither declares a "
              "property that names the other's entries (`_palette:`).")
    return {"frame": frame, "of": of}


def _nested_cells(palette: str, order: Any, direction: float,
                  label_style: str, link: Any = None) -> dict:
    """The cells of one palette's nested chart, rows in drawing order. The
    chart has a column per level of the tree, as deep as the palette goes: a
    group is in the first, the entries of a branch follow one level to a
    column, and an entry with nothing beneath it spans the columns to its
    right. With `link`, a last column holds the entries of that palette each
    entry is linked to."""
    tab = energypal_table(palette, include_groups=True,
                          order="spec" if order is None else order,
                          direction=direction).to_pylist()
    paths = [r["path"] for r in tab]
    above = {p.rsplit(">", 1)[0] for p in paths if ">" in p}
    path_at: dict[str, int] = {}
    for i, p in enumerate(paths):
        path_at.setdefault(p, i)
    groups = {r["name"] for r in tab if r["type"] == "group"}
    leaves = [i for i, p in enumerate(paths) if p not in above]

    # Rows of `tab` on the way to each leaf, one column per level; names
    # repeat across levels, so by path. A branch that does not start at a
    # group starts in the second column.
    steps = []
    for i in leaves:
        p = paths[i].split(">")
        rows = [path_at.get(">".join(p[:n + 1])) for n in range(len(p))]
        steps.append(rows if p[0] in groups else [None, *rows])
    depth = max(len(s) for s in steps)
    idx = [s + [s[-1]] * (depth - len(s)) for s in steps]
    frames = _palette_levels(palette, depth)
    # a palette without groups has no column for them
    used = [j for j in range(depth) if any(r[j] is not None for r in idx)]
    idx = [[r[j] for j in used] for r in idx]
    frames = [frames[j] for j in used]
    k = len(frames)

    # ordering within each level: a member ranks by its first leaf
    best: list[dict] = [{} for _ in range(k)]
    for i, r in enumerate(idx):
        for j in range(k):
            key = tuple(r[:j + 1])
            best[j][key] = min(best[j].get(key, leaves[i]), leaves[i])
    ord_ = sorted(range(len(idx)), key=lambda i: tuple(
        best[j][tuple(idx[i][:j + 1])] for j in range(k)) + (i,))
    idx = [idx[i] for i in ord_]

    # rows: one to a leaf, more where an entry has more linked entries than
    # leaves, so that each of them gets a row of its own
    links = None if link is None else _nested_links(palette, link, tab, label_style)
    height = [1] * len(idx)
    blocks: list[tuple[int, int, int]] = []
    if links and links["of"]:
        # the linked entry a leaf belongs to: the deepest on its path
        owner = []
        for r in idx:
            hit = [c for c in r if c in links["of"]]
            owner.append(hit[-1] if hit else None)
        i = 0
        while i < len(owner):
            e = i
            while e + 1 < len(owner) and owner[e + 1] == owner[i]:
                e += 1
            if owner[i] is not None:
                blocks.append((owner[i], i, e))
                n = e - i + 1
                height[i:e + 1] = _split_rows(max(n, len(links["of"][owner[i]])), n)
            i = e + 1
    bottom = []
    for h in height:
        bottom.append((bottom[-1] if bottom else 0) + h)
    top = [b - h + 1 for b, h in zip(bottom, height, strict=True)]

    out = []
    for j in range(k):
        col = [idx[i][j] for i in range(len(idx))]
        if j > 0:
            # a cell that is also the entry of the next frame is drawn once,
            # spanning both
            col = [None if c is not None and c == idx[i][j - 1] else c
                   for i, c in enumerate(col)]
        i = 0
        while i < len(col):
            c = col[i]
            e = i
            while e + 1 < len(col) and col[e + 1] == c:
                e += 1
            if c is not None:
                span = j
                while span < k - 1 and idx[i][span + 1] == c:
                    span += 1
                r = tab[c]
                out.append({"frame": frames[j], "span": span - j + 1,
                            "name": r["name"], "label": _cell_label(r, label_style),
                            "color": r["color"], "from": top[i], "to": bottom[e]})
            i = e + 1
    # the link column: the linked entries of a block share its rows
    for entry, a, b in blocks:
        pos = top[a]
        linked = links["of"][entry]
        for x, size in zip(linked, _split_rows(bottom[b] - pos + 1, len(linked)),
                           strict=True):
            out.append({"frame": links["frame"], "span": 1, "name": x["name"],
                        "label": x["label"], "color": x["color"],
                        "from": pos, "to": pos + size - 1})
            pos += size
    return {"cells": out, "frames": frames + ([links["frame"]] if links else []),
            "rows": sum(height)}


def _draw_nested(ax: Any, title: str, x: dict, rows: int) -> list:
    from ._colour import to_hcl

    frames = x["frames"]
    k = len(frames)
    edge = [j / k for j in range(k + 1)]
    ax.set_xlim(0, 1)
    ax.set_ylim(rows + 0.5, 0.5)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.tick_params(length=0)
    ax.set_yticks([])
    ax.xaxis.set_ticks_position("top")
    ax.set_xticks([(edge[j] + edge[j + 1]) / 2 for j in range(k)], frames,
                  fontsize=8, color="0.3")
    ax.set_title(title, fontweight="bold")
    fs = max(3.0, min(8.0, 0.75 * 72 * ax.figure.get_figheight() / (rows + 6)))
    texts = []
    for c in x["cells"]:
        j = frames.index(c["frame"])
        x0, x1 = edge[j], edge[j + c["span"]]
        fill = c["color"]
        coloured = bool(fill)
        _rect(ax, x0, c["from"] - 0.5, x1, c["to"] + 0.5,
              facecolor=fill if coloured else "white",
              edgecolor="white" if coloured else "0.8", linewidth=0.5)
        ink = "0.45" if not coloured else (
            "white" if to_hcl(fill)[2] < 55 else "black")
        t = ax.text(x0 + 0.04 * (x1 - x0), (c["from"] + c["to"]) / 2, c["label"],
                    va="center", ha="left", fontsize=fs, color=ink, clip_on=True)
        texts.append((ax, t, x1 - x0))
    return texts

