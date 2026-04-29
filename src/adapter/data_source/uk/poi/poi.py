import pathlib
import typing as t

import geopandas
import pydantic

from src.adapter.data_source.data_source import PFileDataSource
from src.common import local_file_operation
from src.domain.location import Location
from src.domain.poi import POI, Category, POIId
from src.usecase.protocol.etl.poi_fetcher import PPOIFetcher


class POIDataset(PPOIFetcher):
    def __init__(self, file_data_source: PFileDataSource) -> None:
        self.file_data_source = file_data_source

    def download_data(self, destination: pathlib.Path) -> pathlib.Path:
        return self.file_data_source.get_file(destination / "poi.zip")

    def _unzip_data(self, path_to_zip: pathlib.Path) -> pathlib.Path:
        # Assume that the path_to_zip is in the tmp directory
        return local_file_operation.unarchive_folder(path_to_zip, path_to_zip.parent / "poi")

    def extract_data(self, path: pathlib.Path) -> geopandas.GeoDataFrame:
        unzipped_folder = self._unzip_data(path)
        # Process the data
        return geopandas.read_file(
            f"{unzipped_folder}/poi_uk.gpkg", engine="pyogrio", use_arrow=True
        )

    def transform_data(self, df: geopandas.GeoDataFrame) -> t.Iterator[POI]:
        df["sub_categoryies"] = df["alternate_category"].str.split("|")
        # primary_name,main_category,sub_categoryies,lat,long

        class Row(pydantic.BaseModel):
            primary_name: str
            main_category: str | None
            sub_categoryies: list[str] | None
            lat: float
            long: float

        for row in df[
            ["primary_name", "main_category", "sub_categoryies", "lat", "long"]
        ].itertuples(index=False):
            parsed_row = Row.model_validate(
                {
                    "primary_name": row.primary_name,  # type: ignore
                    "main_category": row.main_category,  # type: ignore
                    "sub_categoryies": row.sub_categoryies,  # type: ignore
                    "lat": row.lat,  # type: ignore
                    "long": row.long,  # type: ignore
                }
            )

            main_category = (
                Category(parsed_row.main_category) if parsed_row.main_category else Category.OTHER
            )
            sub_categories = (
                [Category(sub_category) for sub_category in parsed_row.sub_categoryies]
                if parsed_row.sub_categoryies
                else []
            )
            location = Location(latitude=parsed_row.lat, longitude=parsed_row.long)

            yield POI(
                id=POIId.build(location=location, name=parsed_row.primary_name),
                name=parsed_row.primary_name,
                category=main_category,
                sub_category=sub_categories,
                location=location,
            )
