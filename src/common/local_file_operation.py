import hashlib
import shutil
import tempfile
from enum import StrEnum, auto
from pathlib import Path


class WriteMode(StrEnum):
    """Enumeration for write modes."""

    OVERWRITE = auto()


class ArchiveFormat(StrEnum):
    """Enumeration for archive formats."""

    ZIP = "zip"
    TAR = "tar"
    GZ = "gztar"
    BZ2 = "bztar"


def archive_folder(
    source: Path,
    destination_folder: Path,
    archive_name: str,
    write_mode: WriteMode = WriteMode.OVERWRITE,
    archive_format: ArchiveFormat = ArchiveFormat.ZIP,
) -> Path:
    """
    Archives a folder.

    Args:
        source: Path - the source folder/file to archive
        destination_folder: Path - the destination folder to save the archive
        archive_name: str - the name of the archive. Do not include the extension.
        write_mode: WriteMode - the write mode. Default is WriteMode.OVERWRITE
        archive_format: ArchiveFormat - the archive format. Default is ArchiveFormat.ZIP.

    Returns:
        Path - the path to the archive file

    """
    destination = destination_folder / f"{archive_name}.{archive_format}"

    if write_mode == WriteMode.OVERWRITE and destination.exists():
        destination.unlink()

    with tempfile.TemporaryDirectory() as tmp_folder:
        tmp_destination = Path(tmp_folder) / archive_name
        tmp_archive = shutil.make_archive(str(tmp_destination), archive_format, source)
        return Path(shutil.move(tmp_archive, destination))


def unarchive_folder(
    archive_path: Path,
    destination_folder: Path,
    write_mode: WriteMode = WriteMode.OVERWRITE,
) -> Path:
    """
    Extracts an archive to a specified destination folder.

    Args:
        archive_path: Path - the archive file to extract
        destination_folder: Path - the destination folder to extract to
        write_mode: WriteMode - the write mode. Default is WriteMode.OVERWRITE

    Returns:
        Path - the path to the extracted folder

    """
    if not archive_path.exists():
        msg = f"Archive not found: {archive_path}"
        raise FileNotFoundError(msg)

    # Check if we need to overwrite the destination folder
    if destination_folder.exists() and write_mode == WriteMode.OVERWRITE:
        shutil.rmtree(destination_folder)
    elif destination_folder.exists() and write_mode != WriteMode.OVERWRITE:
        msg = f"Destination folder already exists: {destination_folder}"
        raise FileExistsError(msg)

    destination_folder.mkdir(parents=True, exist_ok=True)

    # Detect archive format and extract accordingly
    archive_format = archive_path.suffix.lstrip(".")
    if archive_format == ArchiveFormat.ZIP.value:
        shutil.unpack_archive(str(archive_path), str(destination_folder), "zip")
    elif archive_format in (
        ArchiveFormat.TAR.value,
        ArchiveFormat.GZ.value,
        ArchiveFormat.BZ2.value,
    ):
        shutil.unpack_archive(str(archive_path), str(destination_folder), archive_format)
    else:
        msg = f"Unsupported archive format: {archive_format}"
        raise ValueError(msg)

    return destination_folder


def copy_file(
    source: Path, destination_folder: Path, write_mode: WriteMode = WriteMode.OVERWRITE
) -> Path:
    """
    Copies a file to a specified destination folder.

    Args:
        source: Path - the source file to copy
        destination_folder: Path - the destination folder to copy to
        write_mode: WriteMode - the write mode. Default is WriteMode.OVERWRITE

    Returns:
        Path - the path to the copied file

    """
    if not source.exists():
        msg = f"Source file not found: {source}"
        raise FileNotFoundError(msg)

    destination = destination_folder / source.name

    if write_mode == WriteMode.OVERWRITE and destination.exists():
        destination.unlink()

    shutil.copy2(source, destination)

    return destination


def move_file(
    source: Path, destination_folder: Path, write_mode: WriteMode = WriteMode.OVERWRITE
) -> Path:
    """
    Moves a file to a specified destination folder.

    Args:
        source: Path - the source file to move
        destination_folder: Path - the destination folder to move to
        write_mode: WriteMode - the write mode. Default is WriteMode.OVERWRITE

    Returns:
        Path - the path to the moved file

    """
    if not source.exists():
        msg = f"Source file not found: {source}"
        raise FileNotFoundError(msg)

    destination = destination_folder / source.name

    if write_mode == WriteMode.OVERWRITE and destination.exists():
        destination.unlink()

    shutil.move(source, destination)

    return destination


def find_files(folder: Path, search: str) -> list[Path]:
    """
    Finds files in a folder that contain a search string.

    Args:
        folder: Path - the folder to search
        search: str - the search string

    """
    return [file for file in folder.rglob(f"*{search}*") if file.is_file()]


def generate_hash(file_or_folder: Path) -> str:
    """
    Generates a hash for a file or folder.
    For folders, the hash includes all files and folders recursively.
    """
    chunk_size = 8192
    hasher = hashlib.sha512()

    if file_or_folder.is_dir():
        # Process directories
        for item in sorted(file_or_folder.rglob("*")):  # Sort for consistent hash
            if item.is_file():
                with item.open("rb") as f:
                    while chunk := f.read(chunk_size):
                        hasher.update(chunk)
            elif item.is_dir() and not any(item.iterdir()):  # Empty directory
                hasher.update(str(item).encode())  # Include folder path in hash
    else:
        # Process a single file
        with file_or_folder.open("rb") as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)

    return hasher.hexdigest()
