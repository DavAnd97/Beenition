import contextlib
import pathlib
import tempfile
import typing as t

import pandas as pd

from src.adapter.data_source.data_source import PFileDataSource
from src.adapter.data_source.uk.crime.schema import StopAndSearchSchema, StreetSchema
from src.common import local_file_operation


class CrimeDataset:
    def __init__(self, file_data_source: PFileDataSource) -> None:
        self.file_data_source = file_data_source

    def _prepare_crime_folder(self, tmp_dir: pathlib.Path) -> pathlib.Path:
        tmp_dir = pathlib.Path(tmp_dir)
        file_path = self.file_data_source.get_file(tmp_dir / "crimes.zip")
        return local_file_operation.unarchive_folder(file_path, tmp_dir / "crimes")

    def get_street_crimes(self) -> t.Iterator[StreetSchema]:
        with tempfile.TemporaryDirectory() as tmpdirname:
            tmp_dir = pathlib.Path(tmpdirname)
            unarchived_folder = self._prepare_crime_folder(tmp_dir)
            # Find recursively all files in the unarchived folder which have -street in their name
            street_files = local_file_operation.find_files(unarchived_folder, "-street")
            for street_file in street_files:
                with street_file.open(encoding="ISO-8859-1") as opened_street_file:
                    street_file_df = pd.read_csv(opened_street_file, on_bad_lines="skip")
                    for row in street_file_df.to_dict(orient="records"):
                        # Replace NaN with None
                        cleaned_row = {k: v if pd.notna(v) else None for k, v in row.items()}
                        with contextlib.suppress(ValueError):
                            yield StreetSchema.parse_row(cleaned_row)

    def get_stop_and_search(self) -> t.Iterator[StopAndSearchSchema]:
        with tempfile.TemporaryDirectory() as tmpdirname:
            tmp_dir = pathlib.Path(tmpdirname)
            unarchived_folder = self._prepare_crime_folder(tmp_dir)
            # Find recursively all files in the unarchived folder which have -street in their name
            street_files = local_file_operation.find_files(unarchived_folder, "-stop-and-search")
            for street_file in street_files:
                with street_file.open(encoding="ISO-8859-1") as opened_street_file:
                    street_file_df = pd.read_csv(opened_street_file, on_bad_lines="skip")
                    for row in street_file_df.to_dict(orient="records"):
                        # Replace NaN with None
                        cleaned_row = {k: v if pd.notna(v) else None for k, v in row.items()}
                        yield StopAndSearchSchema.parse_row(cleaned_row)
