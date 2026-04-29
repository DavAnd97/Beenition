import io
import pathlib
import tempfile

import hamcrest as hc
import pytest
from google.cloud import storage

from src.adapter.file_operation.gcs import GCS
from src.common.config import config
from src.domain.types import URI


@pytest.fixture
def gcs_client() -> GCS:
    """Fixture to provide the GCS client and ensure cleanup."""
    gcs = GCS(config.GCS_CONFIG.BUCKET_NAME, config.GCS_CONFIG.PROJECT_ID)
    yield gcs

    # Cleanup: delete test files from the bucket after all tests are run
    storage_client = storage.Client()
    bucket = storage_client.bucket(config.GCS_CONFIG.BUCKET_NAME)
    bucket.delete_blobs(list(bucket.list_blobs(prefix="test_")))


@pytest.fixture
def tmp_path() -> pathlib.Path:
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield pathlib.Path(tmpdirname)


@pytest.fixture
def test_file(tmp_path: pathlib.Path) -> pathlib.Path:
    file_path = tmp_path / "test_file.txt"
    file_path.write_text("test file content")
    return file_path


@pytest.fixture
def test_data() -> bytes:
    return b"test data content"


@pytest.mark.online
def test_upload_data(gcs_client: GCS, test_data: bytes) -> None:
    # Arrange
    file_path = URI("test_upload_data.txt")
    data_stream = io.BytesIO(test_data)

    # Act
    uploaded_uri = gcs_client.upload_data(file_path, data_stream)

    # Assert
    retrieved_content = gcs_client.read_file(uploaded_uri)
    hc.assert_that(retrieved_content, hc.equal_to(test_data.decode("utf-8")))

    # Cleanup
    gcs_client.bucket.blob(file_path).delete()


@pytest.mark.online
def test_upload_file(gcs_client: GCS, test_file: pathlib.Path) -> None:
    # Arrange
    file_path = URI("test_upload_data.txt")

    # Act
    uploaded_uri = gcs_client.upload_file_or_folder(file_path, test_file)

    # Assert
    retrieved_content = gcs_client.read_file(uploaded_uri)
    expected_content = test_file.read_text()
    hc.assert_that(retrieved_content, hc.equal_to(expected_content))

    # Cleanup
    gcs_client.bucket.blob(file_path).delete()


@pytest.mark.online
def test_download_file(gcs_client: GCS, tmp_path: pathlib.Path) -> None:
    # Arrange
    file_path = URI("test_upload_data.txt")
    content = "download test content"
    blob = gcs_client.bucket.blob(file_path)
    blob.upload_from_string(content)

    destination = tmp_path / "downloaded_test_file.txt"

    # Act
    gcs_client.download_file_or_folder(file_path, destination)

    # Assert
    downloaded_content = destination.read_text()
    hc.assert_that(downloaded_content, hc.equal_to(content))

    # Cleanup
    blob.delete()


@pytest.mark.online
def test_read_file(gcs_client: GCS) -> None:
    # Arrange
    file_path = URI("test_upload_data.txt")
    content = "read test content"
    blob = gcs_client.bucket.blob(file_path)
    blob.upload_from_string(content)

    # Act
    retrieved_content = gcs_client.read_file(file_path)

    # Assert
    hc.assert_that(retrieved_content, hc.equal_to(content))

    # Cleanup
    blob.delete()
