"""Replay specs/json/*.json, written by tools/specs/make_json_goldens.R from
the R sources and palettes: the store and validation, tables, colours,
matching, orderings and gradients -- results, warnings and error messages.
Colours are compared exactly."""
import json
import math
import warnings
from pathlib import Path

import pyarrow as pa
import pytest

import energypal as ep
from energypal import _colour, palettes

ROOT = Path(__file__).resolve().parents[2]
JSON = ROOT / "specs" / "json"
TOPICS = ["spec", "table", "palette", "match", "order", "gradient"]
CASES = [(t, i, c) for t in TOPICS
         for i, c in enumerate(json.loads((JSON / ("%s.json" % t)).read_text(
             encoding="utf-8"))["cases"])]


# helpers the R generator defines, by name ----------------------------------------

def reg_call(regs, fn, *args, **kwargs):
    try:
        for nm, f in regs.items():
            ep.energypal_register(nm, f)
        return resolve(fn)(*args, **kwargs)
    finally:
        for nm in regs:
            palettes._REGISTRY.pop(nm, None)


def write_text(pal, *args, **kwargs):
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "p.yml"
        ep.energypal_write(pal, f)
        return f.read_text(encoding="utf-8").rstrip("\n")


def create_write(x, **kwargs):
    return write_text(ep.energypal_create(x, **kwargs))


def table_names(*args, **kwargs):
    return ep.energypal_table(*args, **kwargs)["name"].to_pylist()


HELPERS = {"reg_call": reg_call, "write_text": write_text,
           "create_write": create_write, "table_names": table_names,
           "sort_levels": ep.energypal_sort, "ramp": _colour.colour_ramp}


def resolve(fn):
    return HELPERS.get(fn) or getattr(ep, fn)


def decode(a):
    if isinstance(a, dict) and set(a) == {"named"}:
        nm, v = a["named"]["names"], a["named"]["value"]
        nm, v = (nm, v) if isinstance(nm, list) else ([nm], [v])
        return dict(zip(nm, v, strict=True))
    return a


def call_args(args):
    if isinstance(args, list):
        return [decode(v) for v in args], {}
    pos = [decode(v) for k, v in args.items() if k.isdigit() or k == ""]
    kw = {k.lstrip("."): decode(v) for k, v in args.items()
          if not (k.isdigit() or k == "")}
    return pos, kw


def norm(v):
    """JSON-comparable: R unboxes length-1 vectors and writes empty lists as []."""
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    if isinstance(v, (int, float)):
        v = float(v)
        return None if math.isnan(v) else float("%.12g" % v)
    if isinstance(v, dict):
        return {k: norm(z) for k, z in v.items()} if v else []
    if isinstance(v, (list, tuple)):
        if len(v) == 1:
            return norm(v[0])
        return [norm(z) for z in v]
    return v


def as_list(v):
    return v if isinstance(v, list) else [v]


def compare(got, want):
    kind = want["kind"]
    if kind == "null":
        assert got is None
    elif kind == "table":
        assert isinstance(got, pa.Table)
        assert got.column_names == as_list(want["columns"])
        have = [{k: norm(z) for k, z in r.items()} for r in got.to_pylist()]
        exp = [{k: norm(z) for k, z in r.items()} for r in as_list(want["value"])]
        assert have == exp
        prov = want.get("prov") or {}
        prov = {} if isinstance(prov, list) else prov
        for f in got.schema:
            md = {k.decode(): v.decode() for k, v in (f.metadata or {}).items()}
            exp_md = {k: v for k, v in (prov.get(f.name) or {}).items()
                      if v is not None}
            assert md == exp_md, f.name
    elif kind == "named":
        assert isinstance(got, ep.NamedColors)
        assert list(got) == as_list(want["value"])
        assert got.names == as_list(want["names"])
    elif kind == "character":
        assert as_list(got) == as_list(want["value"])
    elif kind == "logical":
        assert got is True or got is False
        assert [got] == as_list(want["value"])
    else:
        assert norm(got) == norm(want["value"])


def label(c):
    return "%s:%s(%s)" % (c[0], c[2]["fn"], c[1])


@pytest.fixture(autouse=True)
def _at_root(monkeypatch):
    monkeypatch.chdir(ROOT)
    from energypal._utils import _cache_clear

    _cache_clear()


@pytest.mark.parametrize("case", CASES, ids=[label(c) for c in CASES])
def test_json_golden(case):
    _, _, c = case
    fn = resolve(c["fn"])
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        pos, kw = call_args(c["args"])
        if c["error"]:
            with pytest.raises(ep.EnergypalError) as e:
                fn(*pos, **kw)
            msg = c["message"]
            if msg.startswith("'arg' should be one of"):  # R's own match.arg()
                assert str(e.value).startswith("'arg' should be one of")
            else:
                assert str(e.value) == msg
            return
        got = fn(*pos, **kw)
    assert [str(w.message) for w in rec] == as_list(c["warnings"]) if c["warnings"] \
        else not rec
    compare(got, c["value"])
