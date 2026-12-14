"""matplotlib colormaps and the palette display."""
import pytest

import energypal as ep

mpl = pytest.importorskip("matplotlib")
mpl.use("Agg")

from matplotlib.colors import to_hex  # noqa: E402

CONTINUOUS = [r["name"] for r in ep.energypal_info().to_pylist()
              if r["builtin"] and r["type"] == "continuous"]


@pytest.fixture(autouse=True)
def _close_figures():
    yield
    import matplotlib.pyplot as plt

    plt.close("all")


def _hex(cmap, norm, value):
    return to_hex(cmap(norm(value))).upper()


@pytest.mark.parametrize("name", CONTINUOUS)
def test_binned_gives_the_declared_colour_in_every_bin(name):
    stops = [c.upper() for c in ep.energypal(name)]
    brk = [float(b) for b in ep.energypal_spec(name)["breaks"]]
    cmap, norm = ep.energypal_binned(name)
    assert _hex(cmap, norm, brk[0] - 1e6) == stops[0]
    assert _hex(cmap, norm, brk[-1] + 1e6) == stops[-1]
    for j in range(len(brk) - 1):
        assert _hex(cmap, norm, (brk[j] + brk[j + 1]) / 2) == stops[j + 1]
    # a value on a break belongs to the bin above it, as in R
    assert _hex(cmap, norm, brk[0]) == stops[1]
    assert _hex(cmap, norm, brk[-1]) == stops[-1]


def test_binned_direction_and_custom_breaks():
    stops = [c.upper() for c in ep.energypal("windatlas")]
    cmap, norm = ep.energypal_binned("windatlas", direction=-1)
    assert _hex(cmap, norm, -1e6) == stops[-1]
    cmap, norm = ep.energypal_binned("windatlas", breaks=[10, 5])
    assert [_hex(cmap, norm, v) for v in (0, 7, 20)] == stops[:3]


def test_binned_on_an_array():
    np = pytest.importorskip("numpy")
    stops = [c.upper() for c in ep.energypal("windatlas")]
    brk = [float(b) for b in ep.energypal_spec("windatlas")["breaks"]]
    cmap, norm = ep.energypal_binned("windatlas")
    rgba = cmap(norm(np.array([brk[0] - 1, (brk[3] + brk[4]) / 2, brk[-1] + 1])))
    assert [to_hex(c).upper() for c in rgba] == [stops[0], stops[4], stops[-1]]


@pytest.mark.parametrize("name", CONTINUOUS)
def test_cmap_keeps_the_ends_and_reverses(name):
    stops = [c.upper() for c in ep.energypal(name)]
    cmap = ep.energypal_cmap(name)
    assert to_hex(cmap(0.0)).upper() == stops[0]
    assert to_hex(cmap(1.0)).upper() == stops[-1]
    rev = ep.energypal_cmap(name, direction=-1)
    assert to_hex(rev(0.0)).upper() == stops[-1]
    assert ep.energypal_cmap(name, n=7).N == 7


def test_a_discrete_palette_is_refused():
    with pytest.raises(ep.EnergypalError, match="continuous palette"):
        ep.energypal_cmap("carriers")
    with pytest.raises(ep.EnergypalError, match="continuous palette"):
        ep.energypal_binned("carriers")


def test_binned_needs_breaks(tmp_path):
    f = tmp_path / "ramp.yml"
    f.write_text('meta:\n  name: ramp\ncolors:\n  - "#000000"\n  - "#FF0000"\n'
                 '  - "#FFFFFF"\n')
    with pytest.raises(ep.EnergypalError, match="declares no `breaks:`"):
        ep.energypal_binned(file=str(f))
    with pytest.raises(ep.EnergypalError, match="at least two values"):
        ep.energypal_binned(file=str(f), breaks=[0.5])
    cmap, norm = ep.energypal_binned(file=str(f), breaks=[1, 2])
    assert [_hex(cmap, norm, v) for v in (0, 1.5, 3)] == [
        "#000000", "#FF0000", "#FFFFFF"]


@pytest.mark.parametrize("palette", [
    "carriers", "windatlas", ["carriers", "eia", "owid"],
    ["windatlas", "solaratlas_ghi"], ["carriers", "windatlas"],
])
def test_show_returns_a_figure(palette):
    from matplotlib.figure import Figure

    fig = ep.energypal_show(palette)
    assert isinstance(fig, Figure)
    fig.canvas.draw()


def test_show_draws_one_swatch_per_entry():
    fig = ep.energypal_show("carriers", show_hex=False)
    texts = [t.get_text() for t in fig.axes[0].texts]
    assert len(texts) == len(ep.energypal("carriers"))
    assert len(fig.axes[0].patches) == len(texts)
    assert "#" not in "".join(texts)
    with pytest.raises(ep.EnergypalError):
        ep.energypal_show("carriers", label_style="nope")


def test_palettes_can_be_drawn_on_rows_of_their_own():
    fig = ep.energypal_show(["eia", "pypsa"], layout="rows")
    ax = fig.axes[0]
    fig.canvas.draw()
    # a swatch and a label per entry, each palette in its own words
    n = len(ep.energypal("eia")) + len(ep.energypal("pypsa"))
    assert len(ax.patches) == n and len(ax.texts) == n
    texts = [t.get_text().replace("\n", " ") for t in ax.texts]
    assert "Petroleum" in texts and "Onshore Wind" in texts
    # pypsa is longer than a row; its second row is marked as a continuation
    assert [t.get_text() for t in ax.get_yticklabels()] == ["eia", "pypsa", "(cont.)"]
    one = ep.energypal_show("eia", layout="rows", ncol=4, label_style="id")
    assert [t.get_text() for t in one.axes[0].texts][:2] == ["FossilCoal", "FossilOil"]
    with pytest.raises(ep.EnergypalError):
        ep.energypal_show("windatlas_speed", layout="rows")
    with pytest.raises(ep.EnergypalError):
        ep.energypal_show("eia", layout="rows", ncol=0)
    with pytest.raises(ep.EnergypalError):
        ep.energypal_show("eia", layout="columns")


def test_cmap_binned_and_show_take_adjust():
    adj = {"chroma": 1.25}
    stops = list(ep.energypal("windatlas", adjust=adj))
    cmap = ep.energypal_cmap("windatlas", adjust=adj)
    assert to_hex(cmap(0.0)).upper() == stops[0]
    cmap, norm = ep.energypal_binned("windatlas", adjust=adj)
    brk = [float(b) for b in ep.energypal_spec("windatlas")["breaks"]]
    assert _hex(cmap, norm, brk[0] - 1) == stops[0]
    old = ep.options["energypal.adjust"]
    try:
        ep.options["energypal.adjust"] = adj
        cmap, norm = ep.energypal_binned("windatlas")
        assert _hex(cmap, norm, brk[0] - 1) == stops[0]
        fig = ep.energypal_show_nested("carriers")
        plain = ep.energypal_show_nested("carriers", adjust={})
        got = [c["color"] for c in fig.energypal_cells["carriers"]]
        want = ep.energypal_adjust([c["color"] for c in
                                    plain.energypal_cells["carriers"]], chroma=1.25)
        assert got == want
    finally:
        ep.options["energypal.adjust"] = old
    fig = ep.energypal_show("carriers", adjust=adj)
    fig.canvas.draw()
