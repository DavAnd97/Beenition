import datetime
import io
import pathlib

from google.cloud import storage

from src.domain.types import URI, URL
from src.usecase.protocol.external_data_directory import PExternalDataDirectory


class GCS(PExternalDataDirectory):
    def __init__(self, bucket_name: str, project_id: str) -> None:
        self.bucket_name = bucket_name
        self.client = storage.Client(project=project_id)
        self.bucket = self.client.bucket(bucket_name)

    def read_file(self, file_path: URI) -> str:
        blob = self.bucket.blob(file_path)
        # Check if the file exists
        if not blob.exists():
            msg = f"File {file_path} not found"
            raise FileNotFoundError(msg)
        blob_str: bytes = blob.download_as_string()
        return blob_str.decode("utf-8")

    def upload_data(self, file_path: URI, data: io.BytesIO) -> URI:
        blob = self.bucket.blob(file_path)
        blob.upload_from_file(data)
        return file_path

    def upload_file_or_folder(self, file_path: URI, source: pathlib.Path) -> URI:
        if not source.exists():
            msg = f"File {source} not found"
            raise FileNotFoundError(msg)
        with pathlib.Path.open(source, "rb") as file:
            blob = self.bucket.blob(file_path)
            blob.upload_from_file(file)
        return file_path

    def download_file_or_folder(self, file_path: URI, destination: pathlib.Path) -> pathlib.Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        blob = self.bucket.blob(file_path)
        if destination.is_dir():
            file_name: str | None = blob.name
            if file_name is None:
                raise ValueError("File name not found")
            destination = destination / file_name
            destination.parent.mkdir(parents=True, exist_ok=True)
        blob.download_to_filename(str(destination.absolute()))
        return destination

    def list(self, file_path: URI | None = None) -> list[URI]:
        blob = self.bucket.blob(file_path)
        if not blob.name or not blob.name.endswith("/"):
            raise RuntimeError("Cannot open file as it's not a folder.")
        blobs = self.client.list_blobs(self.bucket_name, prefix=file_path)
        return [URI(blob.name) for blob in blobs]

    def create_public_url(self, file_path: URI, ttl: datetime.timedelta | None) -> URL:
        # https://storage.googleapis.com/beenition/images/local/file_data/52f15e56-b367-11ef-a49f-a15fbedadd46.jpg
        return URL(f"https://storage.googleapis.com/{self.bucket_name}/{file_path}")
