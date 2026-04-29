import pathlib
import tempfile
import typing as t

import pandas as pd
from loguru import logger

from src.adapter.data_source.uk.epc.schema import EPCSchema, ImprovementSchema, PropertyEnergySchema
from src.common import local_file_operation
from src.domain.types import URI
from src.usecase.protocol.external_data_directory import PExternalDataDirectory

DEFAULT_EPC_URI = URI("data_source/uk/epc/2024-11-08.zip")


class EPC:
    def __init__(
        self,
        data_provider: PExternalDataDirectory,
        zip_file: URI = DEFAULT_EPC_URI,
    ) -> None:
        self._zip_file = zip_file
        self._data_provider = data_provider

    def _download_zip_file(self, path: pathlib.Path) -> pathlib.Path:
        logger.info("Downloading Data")
        return self._data_provider.download_file_or_folder(
            file_path=self._zip_file, destination=path
        )

    def process_epc_data(
        self, certificate_csv: pathlib.Path, recommendation_csv: pathlib.Path
    ) -> t.Iterator[EPCSchema]:
        # Load and clean certificate and recommendation data
        certificate_df: pd.DataFrame = pd.read_csv(certificate_csv, na_values=float("nan"))
        recommendation_df: pd.DataFrame = pd.read_csv(recommendation_csv, na_values=float("nan"))

        # Merge certificate and recommendation data on 'LMK_KEY'
        merged_df = certificate_df.merge(
            recommendation_df, on="LMK_KEY", how="left", suffixes=("", "_rec")
        )

        groups = merged_df.groupby("LMK_KEY")

        # Group by 'LMK_KEY' to process records in bulk
        for lmk_key in certificate_df["LMK_KEY"].unique():
            group = groups.get_group(lmk_key)
            # Extract the certificate part for the group
            certificate = group.iloc[0][certificate_df.columns][
                group.iloc[0][certificate_df.columns].notna()
            ].to_dict()

            # Validate and create the property energy schema
            prop_energy_schema = PropertyEnergySchema.model_validate(certificate)
            improvements = []
            recommendations = group[recommendation_df.columns]

            # Remove all recommendations which are Null on all fields except LMK_KEY
            recommendations = recommendations[
                recommendations[recommendations.columns[1:]].notna().any(axis=1)  # type:ignore
            ]

            for _, rec in recommendations.iterrows():  # type:ignore
                # Validate and create the improvement schema
                improvement = ImprovementSchema.model_validate(rec[rec.notna()].to_dict())  # type:ignore
                improvements.append(improvement)

            # Yield the final EPCSchema object
            yield EPCSchema(epc_property=prop_energy_schema, epc_improvements=improvements)

    def get_epc_data(self) -> t.Iterator[EPCSchema]:
        with tempfile.TemporaryDirectory() as tmpdirname:
            tmp_dir = pathlib.Path(tmpdirname)
            # Downlaod the zip file
            zip_file = self._download_zip_file(tmp_dir / "all-domestic-certificates.zip")

            logger.info("Unarchiving data")
            # Unzip the file
            unzip_dir = local_file_operation.unarchive_folder(
                zip_file, tmp_dir / "all-domestic-certificates"
            )
            for folder in unzip_dir.rglob("*"):
                if (
                    folder.is_dir()
                    and folder / "certificates.csv" in folder.iterdir()
                    and folder / "recommendations.csv" in folder.iterdir()
                ):
                    logger.info("Converting data from folder", folder=folder)
                    yield from self.process_epc_data(
                        folder / "certificates.csv", folder / "recommendations.csv"
                    )
