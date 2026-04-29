import pathlib
from unittest.mock import MagicMock

import hamcrest as hc
import pytest

from src.adapter.data_source.uk.epc.building_fetcher import EpcBuildingFetcher
from src.adapter.data_source.uk.epc.epc import EPC
from src.usecase.protocol.external_data_directory import PExternalDataDirectory


@pytest.fixture
def data_provider() -> PExternalDataDirectory:
    return MagicMock(spec=PExternalDataDirectory)


@pytest.fixture
def epc(data_provider: PExternalDataDirectory) -> EPC:
    return EPC(data_provider=data_provider)


@pytest.fixture
def building_fetcher(epc: EPC) -> EpcBuildingFetcher:
    return EpcBuildingFetcher(epc=epc)


@pytest.fixture
def epc_test_data(test_data_path: pathlib.Path) -> pathlib.Path:
    epc_test_data_path: pathlib.Path = test_data_path / "epc.zip"
    hc.assert_that(epc_test_data_path.exists(), hc.is_(True))
    return epc_test_data_path


@pytest.mark.slow
def test__get_epc_data__success(
    building_fetcher: EpcBuildingFetcher,
    data_provider: PExternalDataDirectory,
    epc_test_data: pathlib.Path,
) -> None:
    # Arrange
    data_provider.download_file_or_folder.return_value = epc_test_data
    counter = 0
    # Act
    for building in building_fetcher.get_buildings():
        counter += 1
        hc.assert_that(building.registration_number, hc.is_not(None))

    # Assert
    hc.assert_that(counter, hc.is_(66177))
