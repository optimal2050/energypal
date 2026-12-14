"""Palette store (port of R/palettes.R).

A palette is a YAML file with a `meta:` provenance block and a `colors:` map.
Built-in palettes are the R package's inst/extdata/palettes/ (bundled in the
wheel as energypal/palettes/); users can register their own or pass a path.
`meta.extends` names another palette to inherit from: the child is merged
over the parent, and inherits the parent's taxonomy but not its colours.
"""
from __future__ import annotations

import copy
import os
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from ._utils import (
    _CACHE,
    _chr1,
    _collate,
    _is_hex,
    _nz,
    _stop,
    _unique,
    options,
)

# Session registry of user palettes: name -> file path.
_REGISTRY: dict[str, str] = {}


def _palette_dir() -> Path:
    d = Path(__file__).resolve().parent / "palettes"
    if d.is_dir():
        return d
    # development: python/src/energypal -> the R package's inst/extdata/palettes
    alt = Path(__file__).resolve().parents[3] / "inst" / "extdata" / "palettes"
    if alt.is_dir():
        return alt
    _stop("palette directory not found (looked in the installed package and "
          "inst/extdata/palettes)")


def _norm(path: str | os.PathLike) -> str:
    return Path(path).resolve().as_posix()


def _read_yaml(path: str | os.PathLike) -> Any:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _palette_file(palette: str | None = None, file: str | None = None) -> str:
    """Resolve a palette name or path: explicit file > registered > built-in >
    family default."""
    if file is not None:
        if not Path(file).is_file():
            _stop("palette file not found: %s" % file)
        return _norm(file)
    if palette is None:
        palette = options.get("energypal.palette", "carriers")
    if not isinstance(palette, str):
        _stop("`palette` must be a single palette name.")
    if palette in _REGISTRY:
        return _REGISTRY[palette]
    f = _palette_dir() / (palette + ".yml")
    if f.is_file():
        return _norm(f)
    fam = _family_index()
    if palette in fam:
        d = fam[palette]["default"]
        if d is not None:
            return _norm(_palette_dir() / (d + ".yml"))
        _stop("'%s' is a palette family with no default member. Pick one of: %s"
              % (palette, ", ".join(fam[palette]["members"])))
    _stop("unknown palette '%s'. Available: %s%s%s" % (
        palette, ", ".join(_builtin_names()),
        " (families: %s)" % ", ".join(fam) if fam else "",
        " (registered: %s)" % ", ".join(sorted(_REGISTRY, key=_collate))
        if _REGISTRY else ""))


def _builtin_names() -> list[str]:
    return sorted((p.stem for p in _palette_dir().glob("*.yml")), key=_collate)


def _family_index() -> dict[str, dict]:
    """family -> {members, default, measures}, cached on the directory's mtime."""
    d = _palette_dir()
    key = ("families", d.as_posix(), d.stat().st_mtime)
    if key in _CACHE:
        return _CACHE[key]
    out: dict[str, dict] = {}
    for nm in _builtin_names():
        try:
            m = (_read_yaml(d / (nm + ".yml")) or {}).get("meta") or {}
        except Exception:
            m = {}
        fam = _chr1(m.get("family"))
        if fam is None or fam == "":
            continue
        f = out.setdefault(fam, {"members": [], "default": None, "measures": []})
        f["members"].append(nm)
        f["measures"].append(_chr1(m.get("measure")))
        if m.get("default") is True:
            f["default"] = nm
    _CACHE[key] = out
    return out


def _palette_type(spec: Mapping) -> str:
    """continuous when it says so, or when `colors:` is a sequence of stops."""
    t = _chr1((spec.get("meta") or {}).get("type"))
    if t is not None and t != "":
        if t not in ("discrete", "continuous"):
            _stop("meta$type must be 'discrete' or 'continuous', not '%s'" % t)
        return t
    return "discrete" if isinstance(spec.get("colors"), Mapping) else "continuous"


def _palette_stops(spec: Mapping) -> list[str]:
    c = spec.get("colors")
    if c is None:
        return []
    if isinstance(c, Mapping):
        return [str(v) for v in c.values()]
    return [str(v) for v in (c if isinstance(c, list) else [c])]


def energypal_spec(palette: str | None = None, file: str | None = None,
                   force: bool = False) -> dict:
    """The palette specification as read from YAML, with `meta.extends`
    resolved. Cached by path and modification time."""
    path = _palette_file(palette, file)
    key = ("spec", path, os.stat(path).st_mtime)
    if not force and key in _CACHE:
        return _CACHE[key]
    spec = _resolve_extends(_read_yaml(path), path)
    _CACHE[key] = spec
    return spec


def energypal_register(name: str, file: str) -> str | None:
    """Register a palette file under a name for this session; returns the path
    previously registered under it."""
    if not isinstance(name, str) or name == "":
        _stop("`name` must be a single non-empty string.")
    if not Path(file).is_file():
        _stop("palette file not found: %s" % file)
    energypal_validate(_read_yaml(file), strict=False)
    previous = _REGISTRY.get(name)
    _REGISTRY[name] = _norm(file)
    return previous


def _modify_list(x: Mapping, val: Mapping) -> dict:
    """R's utils::modifyList(): recursive for named lists, None removes."""
    x = dict(x)
    for k, v in val.items():
        if v is None:
            x.pop(k, None)
        elif isinstance(x.get(k), Mapping) and isinstance(v, Mapping):
            x[k] = _modify_list(x[k], v)
        else:
            x[k] = v
    return x


def _resolve_extends(spec: Any, path: str, seen: tuple = ()) -> Any:
    meta = (spec or {}).get("meta") or {}
    parent = meta.get("extends")
    if parent is None or parent == "":
        return spec
    if parent in seen:
        _stop("circular palette inheritance: %s" % " -> ".join([*seen, parent]))
    base = _read_yaml(_palette_file(parent))
    base = _resolve_extends(base, path, (*seen, parent))
    spec = dict(spec)
    declared = _declared_colors(spec.get("colors"))
    spec["colors"] = _blank_colors(_merge_nodes(copy.deepcopy(base.get("colors")),
                                                spec.get("colors")), declared)
    for k in ("orders", "properties"):
        merged = _modify_list(base.get(k) or {}, spec.get(k) or {})
        if merged:
            spec[k] = merged
        else:
            spec.pop(k, None)
    # the names of the levels go with the taxonomy
    levels = (base.get("meta") or {}).get("levels")
    if levels is not None and meta.get("levels") is None:
        spec["meta"] = {**meta, "levels": levels}
    return spec


def _kids(node: Mapping) -> list[str]:
    return [k for k in node if not str(k).startswith("_") and k != "subtypes"]


def _declared_colors(tree: Any) -> list[str]:
    """Names in a tree that carry a colour of their own, at any depth."""
    out: list[str] = []
    if not isinstance(tree, Mapping):
        return out
    for nm, node in tree.items():
        if isinstance(node, str):
            out.append(nm)
        elif isinstance(node, Mapping):
            if node.get("_color") is not None:
                out.append(nm)
            kids = _kids(node)
            if kids:
                out += _declared_colors({k: node[k] for k in kids})
            if isinstance(node.get("subtypes"), Mapping):
                out += _declared_colors(node["subtypes"])
    return _unique(out)


def _blank_colors(tree: Any, keep: list[str]) -> Any:
    """Drop the colour of every node not in `keep`, leaving the node in place."""
    if not isinstance(tree, Mapping):
        return tree
    tree = dict(tree)
    for nm in list(tree):
        node = tree[nm]
        if isinstance(node, str):
            if nm not in keep:
                tree[nm] = {}
            continue
        if not isinstance(node, Mapping):
            continue
        node = dict(node)
        if nm not in keep:
            node.pop("_color", None)
        kids = _kids(node)
        if kids:
            node.update(_blank_colors({k: node[k] for k in kids}, keep))
        if isinstance(node.get("subtypes"), Mapping) and node["subtypes"]:
            node["subtypes"] = _blank_colors(node["subtypes"], keep)
        tree[nm] = node
    return tree


def _merge_nodes(base: Any, over: Any) -> Any:
    """Apply each override wherever its name occurs in the base tree, at any
    depth; a name that occurs nowhere is added at the top level."""
    if base is None:
        return over
    if over is None:
        return base
    for nm, o in over.items():
        paths = _find_all_paths(base, nm)
        if not paths:
            if o is not None:
                base[nm] = o
            continue
        for p in paths:
            base = _apply_override(base, p, o)
    return base


def _find_all_paths(tree: Mapping, target: str, prefix: tuple = ()) -> list[tuple]:
    out: list[tuple] = []
    for nm, node in tree.items():
        path = (*prefix, nm)
        if nm == target:
            out.append(path)
        if isinstance(node, Mapping):
            kids = _kids(node)
            if kids:
                out += _find_all_paths({k: node[k] for k in kids}, target, path)
            sub = node.get("subtypes")
            if isinstance(sub, Mapping) and sub:
                out += _find_all_paths(sub, target, (*path, "subtypes"))
    return out


def _apply_override(tree: dict, path: tuple, o: Any) -> dict:
    holder = tree
    for k in path[:-1]:
        holder = holder[k]
    cur = holder[path[-1]]
    if isinstance(cur, Mapping) and isinstance(o, str):
        # bare colour over a full node: change the colour, keep labels and aliases
        cur = dict(cur)
        cur["_color"] = o
        holder[path[-1]] = cur
    elif isinstance(cur, Mapping) and isinstance(o, Mapping):
        holder[path[-1]] = _merge_one(dict(cur), o)
    elif o is None:
        del holder[path[-1]]
    else:
        holder[path[-1]] = o
    return tree


def _as_vec(x: Any) -> list:
    if x is None:
        return []
    return list(x) if isinstance(x, list) else [x]


def _merge_one(base: dict, over: Mapping) -> dict:
    for k, v in over.items():
        if k == "_aliases":
            # aliases accumulate rather than replace
            base[k] = _unique([*_as_vec(base.get(k)), *_as_vec(v)])
        elif isinstance(base.get(k), Mapping) and isinstance(v, Mapping):
            base[k] = _merge_one(dict(base[k]), v)
        elif v is None:
            base.pop(k, None)
        else:
            base[k] = v
    return base


# Information ----------------------------------------------------------------

def energypal_info(family: str | None = None):
    """One row per palette: name, title, source, family, measure, default,
    type, n, nested, breaks, unit, builtin."""
    import pyarrow as pa

    from .table import _palette_table

    builtin = _builtin_names()
    registered = [n for n in sorted(_REGISTRY, key=_collate) if n not in builtin]
    rows = []
    for nm in [*builtin, *registered]:
        try:
            spec = energypal_spec(nm)
        except Exception:
            rows.append(_info_row(nm, builtin=nm in builtin))
            continue
        if _palette_type(spec) == "continuous":
            rows.append(_info_row(nm, spec, "continuous", len(_palette_stops(spec)),
                                  False, len(_as_vec(spec.get("breaks"))),
                                  nm in builtin))
            continue
        tab = _palette_table(spec, nm)
        cols = tab["color"].to_pylist()
        rows.append(_info_row(nm, spec, "discrete",
                              sum(1 for c in cols if c is not None and c != ""),
                              any(lv > 1 for lv in tab["level"].to_pylist()), 0,
                              nm in builtin))
    out = pa.Table.from_pylist(rows, schema=_INFO_SCHEMA)
    if family is not None:
        known = _unique(f for f in out["family"].to_pylist() if f is not None)
        if family not in known:
            _stop("unknown palette family '%s'. Available: %s" % (
                family, ", ".join(known) if known else "(none)"))
        out = out.filter(pa.array([f == family for f in out["family"].to_pylist()]))
    return out


def _info_schema():
    import pyarrow as pa

    s, i, b = pa.string(), pa.int32(), pa.bool_()
    return pa.schema([("name", s), ("title", s), ("source", s), ("family", s),
                      ("measure", s), ("default", b), ("type", s), ("n", i),
                      ("nested", b), ("breaks", i), ("unit", s), ("builtin", b)])


_INFO_SCHEMA = _info_schema()


def _info_row(nm: str, spec: Mapping | None = None, type: str | None = None,
              n: int | None = None, nested: bool | None = None,
              breaks: int | None = None, builtin: bool | None = None) -> dict:
    m = (spec or {}).get("meta") or {}
    return {"name": nm, "title": _chr1(m.get("title")),
            "source": _chr1(m.get("source")), "family": _chr1(m.get("family")),
            "measure": _chr1(m.get("measure")), "default": m.get("default") is True,
            "type": type, "n": n, "nested": nested, "breaks": breaks,
            "unit": _chr1(m.get("unit")), "builtin": builtin}


# Create, write, validate --------------------------------------------------------

def energypal_create(x: Mapping[str, str], name: str = "custom",
                     title: str | None = None, extends: str | None = None) -> dict:
    """A palette specification from named colours, e.g. for energypal_write()."""
    if not isinstance(x, Mapping) or not all(isinstance(v, str) for v in x.values()) \
            or any(not isinstance(k, str) or k == "" for k in x):
        _stop("`x` must be a named character vector of colours.")
    bad = [(k, v) for k, v in x.items() if not _is_hex(v)]
    if bad:
        _stop("not valid hex colours: %s" % ", ".join("%s = '%s'" % kv for kv in bad))
    meta = {"name": name, "title": title if title is not None else name,
            "version": "0.1.0"}
    if extends is not None:
        meta["extends"] = extends
    return {"meta": meta, "colors": dict(x)}


def energypal_write(pal: Mapping, file: str | os.PathLike) -> str | os.PathLike:
    """Write a palette as a commented YAML file."""
    if isinstance(pal, Mapping) and pal and all(isinstance(v, str)
                                                for v in pal.values()):
        pal = energypal_create(pal)
    if not isinstance(pal, Mapping) or pal.get("colors") is None:
        _stop("`pal` must be an energypal_create or a named colour vector.")
    meta = pal.get("meta") or {"name": "custom"}
    lines = ["# energypal palette", "#",
             "# Each entry may be a bare colour, or a map with _color, _short, "
             "_long and",
             "# _aliases. Add detail to individual entries as needed; the rest can "
             "stay simple.", "", "meta:"]
    lines += ["  %s: %s" % (k, _yaml_scalar(v)) for k, v in meta.items()]
    lines += ["", "colors:"]
    lines += _emit_nodes(pal["colors"], "  ")
    with open(file, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return file


def _yaml_scalar(x: Any) -> str:
    x = _chr1(x)
    if x is None:
        x = "NA"
    if re.fullmatch(r"[A-Za-z0-9_. -]+", x):
        return x
    return '"%s"' % x.replace('"', '\\"')


def _emit_nodes(nodes: Mapping, indent: str) -> list[str]:
    out: list[str] = []
    for nm, v in nodes.items():
        if isinstance(v, str):
            out.append('%s%s: "%s"' % (indent, nm, v))
        elif isinstance(v, Mapping):
            out.append("%s%s:" % (indent, nm))
            for k, vk in v.items():
                if isinstance(vk, list) and len(vk) > 1:
                    out.append("%s  %s: [%s]" % (indent, k, ", ".join(map(str, vk))))
                elif isinstance(vk, Mapping):
                    out.append("%s  %s:" % (indent, k))
                    out += _emit_nodes(vk, indent + "    ")
                else:
                    out.append("%s  %s: %s" % (indent, k, _yaml_scalar(vk)))
    return out


def _collect_colors(nodes: Any, prefix: str = "") -> dict[str, str]:
    """Every colour in a tree, keyed by path, for the validator's hex check."""
    out: dict[str, str] = {}
    if not isinstance(nodes, Mapping):
        return out
    for nm, v in nodes.items():
        key = "%s>%s" % (prefix, nm) if prefix else str(nm)
        if isinstance(v, str):
            out[key] = v
        elif isinstance(v, Mapping) and v:
            if v.get("_color") is not None:
                out[key] = _chr1(v["_color"])
            children = {k: c for k, c in v.items() if not str(k).startswith("_")}
            if children:
                out.update(_collect_colors(children, key))
    return out


def _check_breaks(breaks: Any, n_stops: int) -> list[str]:
    """Problems with the declared breaks of a continuous palette. Breaks are
    optional; when present there is one fewer than the stops and they increase."""
    if breaks is None:
        return []
    brk = [b for b in (breaks if isinstance(breaks, list) else [breaks])
           if b is not None]
    if not brk:
        return []
    if not all(isinstance(b, (int, float)) and not isinstance(b, bool) and b == b
               for b in brk):
        return ["`breaks:` must be numeric"]
    out = []
    if any(brk[i + 1] <= brk[i] for i in range(len(brk) - 1)):
        out.append("`breaks:` must be strictly increasing")
    if len(brk) != n_stops - 1:
        out.append("%d breaks for %d colour stops - a continuous palette needs one "
                   "break fewer than its stops" % (len(brk), n_stops))
    return out


def energypal_validate(x: Any, name: str | None = None, strict: bool = True) -> bool:
    """Check a palette (a specification or a path): structure, hex colours,
    provenance, the presentation-only notes and the family convention."""
    if isinstance(x, (str, os.PathLike)) and Path(x).is_file():
        x = _read_yaml(x)
    if not isinstance(x, Mapping):
        _stop("palette must be a list or a path to a palette file.")
    problems: list[str] = []
    meta = x.get("meta")
    m = meta if isinstance(meta, Mapping) else {}
    if meta is None:
        problems.append("missing `meta:` block")
    nm_x = _chr1(m.get("name"))
    if m.get("name") is None or nm_x is None or nm_x == "":
        problems.append("missing `meta$name`")
    elif name is not None and nm_x != name:
        problems.append("meta$name is '%s' but the palette is named '%s'"
                        % (nm_x, name))
    colors = x.get("colors")
    if colors is None or not colors:
        problems.append("missing or empty `colors:` block")
    ext = m.get("extends")
    if ext is not None and ext != "":
        try:
            _palette_file(ext)
        except Exception:
            problems.append("`extends: %s` names a palette that does not exist" % ext)
    if colors:
        # A sequence of stops has no named entries for the tree walk to visit.
        stops = not isinstance(colors, Mapping)
        if stops:
            seq = colors if isinstance(colors, list) else [colors]
            cols = {"stop %d" % (i + 1): str(v) for i, v in enumerate(seq)}
        else:
            cols = _collect_colors(colors)
        bad = {k: v for k, v in cols.items() if v is not None and not _is_hex(v)}
        if bad:
            problems.append("not valid hex colours: %s" % ", ".join(
                "%s = '%s'" % kv for kv in bad.items()))
        if stops:
            problems += _check_breaks(x.get("breaks"), len(cols))
    lic = _chr1(m.get("license"))
    if not strict:
        pass
    elif lic is None or lic == "":
        problems.append("no `meta$license:` - every palette must state how its "
                        "colours were obtained")
    elif "CC BY" in lic:
        att = _chr1(m.get("attribution"))
        if att is None or att == "":
            problems.append("`meta$license` declares CC BY but there is no "
                            "`meta$attribution:` - that licence requires a citation, "
                            "so the palette must carry one")
        if "https://" not in lic:
            problems.append("`meta$license` declares CC BY but links no licence deed "
                            "- include the https:// URI the licence asks you to "
                            "provide")
    for nm, o in (x.get("orders") or {}).items():
        if isinstance(o, (str, list)):
            continue
        o = o or {}
        if not _as_vec(o.get("_order")):
            problems.append("ordering '%s' has no `_order:` sequence" % nm)
        note = _chr1(o.get("_note"))
        if not _nz(note) or note is None:
            problems.append("ordering '%s' has no `_note:` - every declared ordering "
                            "must state that it is for presentation only" % nm)
    for nm, p in (x.get("properties") or {}).items():
        note = _chr1((p or {}).get("_note"))
        if not _nz(note) or note is None:
            problems.append("property '%s' has no `_note:` - every declared property "
                            "must state that it is for presentation only" % nm)
    fam = _chr1(m.get("family"))
    if fam is not None and fam != "":
        measure = _chr1(m.get("measure"))
        if measure is None or measure == "":
            problems.append("palette declares `family: %s` but no `measure:` - "
                            "siblings in a family must name the quantity they style"
                            % fam)
        want = "%s_%s" % (fam, "NA" if measure is None else measure)
        if nm_x is not None and nm_x != want:
            problems.append("name '%s' does not follow the family convention - "
                            "expected '%s'" % (nm_x, want))
    if problems:
        _stop("invalid palette%s:\n%s" % (
            " '%s'" % name if name is not None else "",
            "\n".join("  - " + p for p in problems)))
    return True


def energypal_validate_families() -> bool:
    """Check the built-in palette families: one default per family, distinct
    measures, no name clash with a palette file."""
    fam = _family_index()
    problems: list[str] = []
    for nm, f in fam.items():
        if len(f["members"]) > 1 and f["default"] is None:
            problems.append("family '%s' has %d members but none marked "
                            "`default: true` (%s)" % (nm, len(f["members"]),
                                                      ", ".join(f["members"])))
        seen: set = set()
        dups = _unique(z for z in f["measures"] if z in seen or seen.add(z))
        if dups:
            problems.append("family '%s' repeats measure(s): %s" % (
                nm, ", ".join("NA" if z is None else z for z in dups)))
        if any(z is None for z in f["measures"]):
            problems.append("family '%s' has a member with no `measure:`" % nm)
    clash = [n for n in fam if n in _builtin_names()]
    if clash:
        problems.append("family name(s) collide with palette file names: %s"
                        % ", ".join(clash))
    if problems:
        _stop("invalid palette families:\n%s" % "\n".join("  - " + p
                                                          for p in problems))
    return True
