import pathlib
import typing as t

import geopandas

from src.domain.poi import POI


class PPOIFetcher(t.Protocol):
    def download_data(self, destination: pathlib.Path) -> pathlib.Path: ...
    def extract_data(self, path: pathlib.Path) -> geopandas.GeoDataFrame: ...
    def transform_data(self, df: geopandas.GeoDataFrame) -> t.Iterator[POI]: ...
