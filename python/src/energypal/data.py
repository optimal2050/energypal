"""The shipped dataset `owid_energy_mix` (port of R/data.R), exported from
the R package's data/ by tools/python_data.R and loaded on first access."""
from __future__ import annotations

import functools
import json
from importlib import resources

import pyarrow as pa

_TYPES = {"character": pa.string(), "integer": pa.int32(), "numeric": pa.float64()}


@functools.cache
def owid_energy_mix() -> pa.Table:
    """Electricity generation by source for seven countries, 2000-2024, from
    Our World in Data (CC BY 4.0), long form; the snapshot's provenance is in
    the schema metadata."""
    d = json.loads(resources.files(__package__).joinpath(
        "data", "owid_energy_mix.json").read_text(encoding="utf-8"))
    t = pa.table({k: pa.array(v, _TYPES[d["types"][k]])
                  for k, v in d["columns"].items()})
    return t.replace_schema_metadata({"metadata": json.dumps(d["metadata"])})
