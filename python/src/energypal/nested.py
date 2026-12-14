"""A palette's hierarchy as a nested scale (port of R/nested.R).

Needs the optional `nestedscales` package: `pip install energypal[nested]`.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from ._utils import _stop
from .palettes import _palette_type, energypal_spec
from .table import energypal_table


def energypal_scale(palette: str | None = None, file: str | None = None,
                    frames: Sequence[str] | None = None) -> Any:
    """The taxonomy of a discrete palette as a `nestedscales.NestedScale`:
    groups, the carriers within them and the types (subtypes) within those,
    with the palette's aliases attached.

    Every entry with nothing beneath it is a leaf. A carrier without subtypes
    is its own leaf, an entry outside any group has no code at the group
    frame, and a palette with no groups gives a scale without that frame.
    Where a palette nests deeper than three levels, the carrier of a leaf is
    the top entry of its branch below the group, and the entries in between
    are not members of the scale."""
    try:
        import nestedscales as ns
    except ImportError:
        _stop("energypal_scale() needs the nestedscales package: "
              "pip install nestedscales")
    if frames is None:
        # the names the palette declares, else the carriers' ones
        frames = ((energypal_spec(palette=palette, file=file).get("meta") or {})
                  .get("levels") or ("group", "carrier", "type"))
    frames = [frames] if isinstance(frames, str) else list(frames)
    if (len(frames) != 3 or not all(isinstance(f, str) and f for f in frames)
            or len(set(frames)) != 3):
        _stop("`frames` must be three distinct names, coarsest first.")
    if _palette_type(energypal_spec(palette=palette, file=file)) != "discrete":
        _stop("energypal_scale() needs a discrete palette; a continuous one has "
              "no hierarchy.")
    tab = energypal_table(palette=palette, file=file, include_groups=True)
    rows = tab.select(
        ["name", "parent", "type", "path", "branch", "aliases", "palette"]).to_pylist()

    # By path, not by name: a group and the carrier inside it may share a name.
    above = {r["path"].rsplit(">", 1)[0] for r in rows if ">" in r["path"]}
    leaves = [r for r in rows if r["path"] not in above]
    seen: set[str] = set()
    dup: list[str] = []
    for r in leaves:
        if r["name"] in seen and r["name"] not in dup:
            dup.append(r["name"])
        seen.add(r["name"])
    if dup:
        _stop("the palette repeats leaf name(s), which a nested scale cannot hold: %s"
              % ", ".join(dup))
    groups = {r["name"] for r in rows if r["type"] == "group"}

    # The carrier of an entry is the top entry of its branch below the group.
    def top(r: dict[str, Any]) -> str:
        p = r["path"].split(">")
        return p[1] if p[0] in groups else p[0]

    cols = {
        frames[0]: [r["branch"] if r["branch"] in groups else None for r in leaves],
        frames[1]: [top(r) for r in leaves],
        frames[2]: [r["name"] for r in leaves],
    }
    # A flat palette has no groups, and a frame cannot be empty.
    used = [f for f in frames if any(v is not None for v in cols[f])]

    # An entry between a carrier and its leaves is a member of no frame.
    def frame_of(r: dict[str, Any]) -> str | None:
        if r["type"] == "group":
            return frames[0]
        if top(r) == r["name"] and r["type"] != "subtype":
            return frames[1]
        return None if r["path"] in above else frames[2]

    al: dict[str, list[str]] = {"frame": [], "member": [], "alias": [], "source": []}
    done: set[tuple[str, str, str]] = set()
    for r in rows:
        frame = frame_of(r)
        if frame is None:
            continue
        for a in (r["aliases"] or "").split(";"):
            key = (frame, r["name"], a.strip())
            if key[2] == "" or key in done:
                continue
            done.add(key)
            for k, v in zip(("frame", "member", "alias"), key, strict=True):
                al[k].append(v)
            al["source"].append("energypal")

    return ns.scale_from_leaftable(
        {f: cols[f] for f in used}, frames=used, leaf=frames[2],
        name=rows[0]["palette"], aliases=al if al["alias"] else None,
    )
