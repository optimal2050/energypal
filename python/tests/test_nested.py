"""energypal_scale(): the palette hierarchy as a nestedscales NestedScale."""
import pytest

import energypal as ep

ns = pytest.importorskip("nestedscales")

DISCRETE = [r["name"] for r in ep.energypal_info().to_pylist()
            if r["builtin"] and r["type"] == "discrete"]


@pytest.mark.parametrize("name", DISCRETE)
def test_every_discrete_palette_builds(name):
    s = ep.energypal_scale(name, frames=["group", "carrier", "type"])
    assert ns.scale_frames(s) == ["group", "carrier", "type"]
    own = (ep.energypal_spec(name).get("meta") or {}).get("levels")
    assert ns.scale_frames(ep.energypal_scale(name)) == list(
        own or ["group", "carrier", "type"])
    rows = ep.energypal_table(name).to_pylist()
    above = {r["path"].rsplit(">", 1)[0] for r in rows if ">" in r["path"]}
    assert set(ns.scale_members(s, "type")) == {
        r["name"] for r in rows if r["path"] not in above}
    assert set(ns.scale_members(s, "group")) == {
        r["name"] for r in rows if r["type"] == "group"}


def test_a_carrier_without_subtypes_is_its_own_leaf():
    s = ep.energypal_scale("carriers")
    assert "Electricity" in ns.scale_members(s, "category")
    assert "Electricity" in ns.scale_members(s, "type")


def test_aliases_resolve_labels():
    s = ep.energypal_scale("carriers")
    got = ns.scale_match(s, ["nat gas", "Lignite", "PV", "no such"])
    assert got["member"].to_pylist() == ["FossilGas", "Lignite", "Solar", None]
    assert got["frame"].to_pylist() == ["carrier", "type", "carrier", None]
    assert set(ns.scale_aliases(s)["source"].to_pylist()) == {"energypal"}


def test_frames_can_be_renamed_and_are_checked():
    s = ep.energypal_scale("carriers", frames=("sector", "carrier", "product"))
    assert ns.scale_frames(s) == ["sector", "carrier", "product"]
    with pytest.raises(ep.EnergypalError, match="three distinct"):
        ep.energypal_scale("carriers", frames=("a", "b"))
    with pytest.raises(ep.EnergypalError, match="three distinct"):
        ep.energypal_scale("carriers", frames=("a", "a", "b"))


def test_a_flat_palette_has_no_group_frame(tmp_path):
    f = tmp_path / "flat.yml"
    ep.energypal_write(
        ep.energypal_create({"Coal": "#2C2C2C", "Wind": "#00BFFF"}, name="flat"), f)
    s = ep.energypal_scale(file=str(f))
    assert ns.scale_frames(s) == ["carrier", "type"]
    assert set(ns.scale_members(s)) == {"Coal", "Wind"}


def test_a_continuous_palette_is_refused():
    with pytest.raises(ep.EnergypalError, match="discrete palette"):
        ep.energypal_scale("windatlas")


def test_a_deeper_palette_folds_onto_the_carrier_below_the_group():
    from pathlib import Path
    f = str(Path(__file__).resolve().parents[2] / "specs" / "fixtures" / "cased.yml")
    s = ep.energypal_scale(file=f)
    rows = ep.energypal_table(file=f).to_pylist()
    path = {r["name"]: r["path"] for r in rows}
    assert path["Seasonal"].endswith("Hydro>hydro>Seasonal")
    assert "Seasonal" in ns.scale_members(s, "type")
    assert "Hydro" in ns.scale_members(s, "carrier")
    for fr in ns.scale_frames(s):
        assert "hydro" not in ns.scale_members(s, fr)
    assert "hydro" not in ns.scale_aliases(s)["member"].to_pylist()


def test_nested_view_matches_the_r_layout():
    pytest.importorskip("matplotlib")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = ep.energypal_show_nested("costs")
    x = fig.energypal_cells["costs"]
    inv = [c for c in x if c["frame"] == "carrier" and c["name"] == "Investment"][0]
    assert (inv["from"], inv["to"]) == (1, 3)
    assert [c["span"] for c in x if c["name"] == "FixedOM"] == [2]

    fig = ep.energypal_show_nested("carriers", order="carbon_intensity")
    y = fig.energypal_cells["carriers"]
    assert [c["name"] for c in y if c["frame"] == "carrier"][:3] == [
        "FossilCoal", "FossilOil", "FossilGas"]
    groups = [c["name"] for c in y if c["frame"] == "category"]
    assert len(groups) == len(set(groups))

    fig = ep.energypal_show_nested(["processes", "costs"])
    a, b = (fig.energypal_cells[p] for p in ("processes", "costs"))
    assert b == x

    # columns: cut between sectors, at the rows R cuts, the cells unchanged
    from energypal.plot import _nested_breaks, _nested_cells

    fig = ep.energypal_show_nested("processes", ncol=2)
    assert len(fig.axes) == 2
    assert fig.energypal_cells["processes"] == a
    tree = _nested_cells("processes", None, 1, "default")
    assert tree["frames"] == ["sector", "process", "variant"]
    assert _nested_breaks(tree, 2) == [1, 56]
    assert _nested_breaks(tree, 3) == [1, 35, 62]
    plt.close("all")


def test_a_palette_of_groups_and_their_entries_has_two_columns(tmp_path):
    from energypal.plot import _nested_cells

    f = tmp_path / "two.yml"
    f.write_text("\n".join([
        "meta:", "  name: two", "  levels: [group, sector]", "colors:",
        "  North:", '    _color: "#1B4F72"', '    Hill: "#2E86C1"',
        '    Lake: "#85C1E9"',
        "  South:", '    _color: "#7B241C"', '    Coast: "#CB4335"', ""]),
        encoding="utf-8")
    ep.energypal_register("two", str(f))
    try:
        x = _nested_cells("two", None, 1, "default")
    finally:
        from energypal.palettes import _REGISTRY
        _REGISTRY.pop("two", None)
    assert x["frames"] == ["group", "sector"]
    assert {c["name"] for c in x["cells"]} == {
        "North", "Hill", "Lake", "South", "Coast"}
    assert all(c["span"] == 1 for c in x["cells"])



def test_a_nested_chart_ends_in_the_entries_of_a_linked_palette():
    from energypal.plot import _nested_cells

    tech = _nested_cells("processes", None, 1, "default", "carriers")
    assert tech["frames"] == ["sector", "process", "variant", "carrier"]
    coal = next(c for c in tech["cells"]
                if c["frame"] == "process" and c["name"] == "CoalFired")
    car = next(c for c in tech["cells"]
               if c["frame"] == "carrier" and c["from"] == coal["from"])
    assert (car["name"], car["to"]) == ("FossilCoal", coal["to"])
    plain = _nested_cells("processes", None, 1, "default")
    assert [c for c in tech["cells"] if c["frame"] != "carrier"] == plain["cells"]

    car = _nested_cells("carriers", None, 1, "default", "processes")
    assert car["frames"] == ["category", "carrier", "type", "processes"]
    rows = ep.energypal_table("processes").to_pylist()
    coal = next(c for c in car["cells"]
                if c["frame"] == "carrier" and c["name"] == "FossilCoal")
    linked = [c for c in car["cells"] if c["frame"] == "processes"
              and coal["from"] <= c["from"] and c["to"] <= coal["to"]]
    assert [c["name"] for c in linked] == [
        r["name"] for r in rows if r.get("carrier") == "FossilCoal"]
    heat = next(c for c in car["cells"]
                if c["frame"] == "carrier" and c["name"] == "Heat")
    assert heat["to"] - heat["from"] + 1 == sum(
        r.get("carrier") == "Heat" for r in rows) > 1
    assert car["rows"] == max(c["to"] for c in car["cells"])

    with pytest.raises(ep.EnergypalError, match="no link between"):
        _nested_cells("costs", None, 1, "default", "carriers")


def test_a_nested_chart_has_a_column_for_every_level():
    from pathlib import Path

    from energypal.plot import _nested_cells

    f = Path(__file__).resolve().parents[2] / "specs" / "fixtures" / "cased.yml"
    ep.energypal_register("deep4", str(f))
    try:
        x = _nested_cells("deep4", None, 1, "default")
    finally:
        from energypal.palettes import _REGISTRY
        _REGISTRY.pop("deep4", None)
    assert x["frames"] == ["group", "carrier", "type", "level 4"]
    assert [c["name"] for c in x["cells"]] == ["Water", "Hydro", "hydro", "Seasonal"]
