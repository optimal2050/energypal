"""Build hook: carry the palette files into the wheel and the source archive.

The palettes are the R package's (`inst/extdata/palettes`), outside this
project's directory. A source archive takes a copy at its root (`palettes/`),
so a wheel built from that archive finds them there.
"""
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class PaletteHook(BuildHookInterface):
    def initialize(self, version, build_data):
        root = Path(self.root)
        repo = root.parent / "inst" / "extdata" / "palettes"
        archived = root / "palettes"
        if self.target_name == "wheel":
            src = repo if repo.is_dir() else archived
            build_data["force_include"][str(src)] = "energypal/palettes"
        elif repo.is_dir():
            build_data["force_include"][str(repo)] = "palettes"
