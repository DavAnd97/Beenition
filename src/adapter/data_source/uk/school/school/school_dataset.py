import pathlib
import tempfile
import typing as t

import pandas as pd

from src.adapter.data_source.data_source import PFileDataSource
from src.adapter.data_source.uk.school.school.schema import SchoolSchema


class SchoolDataset:
    def __init__(self, file_data_source: PFileDataSource) -> None:
        self.file_data_source = file_data_source

    def get_schools(self) -> t.Iterator[SchoolSchema]:
        with tempfile.TemporaryDirectory() as tmpdirname:
            tmp_dir = pathlib.Path(tmpdirname)
            file_path = self.file_data_source.get_file(tmp_dir / "school.csv")

            with file_path.open(encoding="ISO-8859-1") as school_file:
                school_df = pd.read_csv(school_file, on_bad_lines="skip")
                for row in school_df.to_dict(orient="records"):
                    # Replace NaN with None
                    cleaned_row = {k: v if pd.notna(v) else None for k, v in row.items()}
                    yield SchoolSchema.parse_row(cleaned_row)
