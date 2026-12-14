"""What the R goldens do not reach: NamedColors, options, the registry and
cache, writing and re-reading a palette, the dataset."""
import json

import pytest

import energypal as ep
from energypal import palettes


def test_named_colors_behave_like_a_named_vector():
    p = ep.energypal("carriers", include_groups=True)
    assert isinstance(p, list) and len(p.names) == len(p)
    assert p["FossilCoal"] == "#4A5560"
    head = p[:3]
    assert isinstance(head, ep.NamedColors) and head.names == p.names[:3]
    assert p.as_dict()["FossilCoal"] == "#4A5560"
    with pytest.raises(KeyError):
        p["NoSuchEntry"]
    ramp = ep.energypal("windatlas", n=5)
    assert ramp.names is None and len(ramp) == 5


def test_default_palette_option(monkeypatch):
    monkeypatch.setitem(ep.options, "energypal.palette", "owid")
    assert ep.energypal_spec()["meta"]["name"] == "owid"
    assert set(ep.energypal_table()["palette"].to_pylist()) == {"owid"}


def test_register_returns_the_previous_path(tmp_path):
    f = tmp_path / "a.yml"
    ep.energypal_write({"X": "#000000"}, f)
    g = tmp_path / "b.yml"
    ep.energypal_write({"Y": "#FFFFFF"}, g)
    try:
        assert ep.energypal_register("mine", str(f)) is None
        assert ep.energypal_register("mine", str(g)) == f.resolve().as_posix()
        assert ep.energypal("mine").names == ["Y"]
        assert "mine" in ep.energypal_info()["name"].to_pylist()
    finally:
        palettes._REGISTRY.pop("mine", None)


def test_write_then_read_round_trips(tmp_path):
    spec = ep.energypal_create({"Coal": "#000000", "Natural Gas": "#4682B4"},
                               name="rt", title="Round: trip", extends="carriers")
    f = tmp_path / "rt.yml"
    ep.energypal_write(spec, f)
    back = ep.energypal_spec(file=str(f))
    assert back["meta"]["title"] == "Round: trip"
    # the taxonomy is inherited, the colours are not
    coal = back["colors"]["FossilFuels"]["FossilCoal"]
    assert "_color" not in coal and "coal" in coal["_aliases"]
    assert ep.energypal_colors(["Coal"], file=str(f))["Coal"] == "#000000"


def test_spec_cache_and_force(tmp_path):
    f = tmp_path / "c.yml"
    ep.energypal_write({"X": "#000000"}, f)
    a = ep.energypal_spec(file=str(f))
    assert ep.energypal_spec(file=str(f)) is a
    assert ep.energypal_spec(file=str(f), force=True) is not a


def test_dataset():
    t = ep.owid_energy_mix
    assert t.num_rows == 1475 and t.schema.field("year").type.bit_width == 32
    meta = json.loads(t.schema.metadata[b"metadata"])
    assert meta["license"] == "CC-BY 4.0" and len(meta["countries"]) == 7
    m = ep.energypal_match(t["source"].unique().to_pylist(), palette="owid",
                           warn=False)
    assert None not in m["matched"].to_pylist()


def test_matching_warns_on_genuine_ambiguity():
    with pytest.warns(ep.EnergypalWarning, match="Ambiguous energy source"):
        ep.energypal_match(["Bio gas"], palette="carriers", method="fuzzy",
                           max_distance=0.2)


def test_adjust_option_applies_and_empty_turns_it_off():
    base = ep.energypal_colors(["Natural Gas", "Wind"])
    boosted = ep.energypal_colors(["Natural Gas", "Wind"], adjust={"chroma": 1.25})
    assert list(boosted) != list(base)
    old = ep.options["energypal.adjust"]
    try:
        ep.options["energypal.adjust"] = {"chroma": 1.25}
        assert list(ep.energypal_colors(["Natural Gas", "Wind"])) == list(boosted)
        assert list(ep.energypal_colors(["Natural Gas", "Wind"], adjust={})) == list(base)
    finally:
        ep.options["energypal.adjust"] = old
    # the palette itself is untouched
    assert ep.energypal("carriers")["FossilGas"] == base[0]
