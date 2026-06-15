from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import shapely
import pyarrow.parquet as pq

_DATA_PATH = Path(__file__).parent / "data" / "dpa.parquet"

_FIELDS = ("CUT_REG", "CUT_PROV", "CUT_COM", "REGION", "PROVINCIA", "COMUNA")


@dataclass(slots=True, frozen=True)
class GeocoderData:
    tree: shapely.STRtree
    attributes: dict[str, list]


def load_data() -> GeocoderData:
    table = pq.read_table(_DATA_PATH, columns=[*_FIELDS, "geometry"])
    geometries = shapely.from_wkb(table["geometry"].to_pylist())
    tree = shapely.STRtree(geometries)
    attributes = {f: table[f].to_pylist() for f in _FIELDS}
    return GeocoderData(tree=tree, attributes=attributes)
