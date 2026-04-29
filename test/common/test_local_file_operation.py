import pathlib
import shutil
import zipfile

from hamcrest import assert_that, equal_to, is_not, raises

from src.common import local_file_operation
from src.common.local_file_operation import ArchiveFormat, WriteMode


def test__archive_folder__success(tmp_path: pathlib.Path) -> None:
    # arrange
    folder = tmp_path / "folder"
    folder.mkdir()
    file1, file2 = folder / "file1.txt", folder / "file2.txt"
    file1.write_text("content1")
    file2.write_text("content2")
    archive_name = "archive"
    archive_path = folder / f"{archive_name}.zip"

    # act
    destination_path = local_file_operation.archive_folder(
        source=folder,
        destination_folder=folder,
        archive_name=archive_name,
        write_mode=WriteMode.OVERWRITE,
        archive_format=ArchiveFormat.ZIP,
    )

    # assert
    assert_that(destination_path, equal_to(archive_path))
    assert_that(archive_path.exists(), equal_to(True))
    with zipfile.ZipFile(archive_path, "r") as zf:
        assert_that(sorted(zf.namelist()), equal_to(sorted(["file1.txt", "file2.txt"])))

    # cleanup
    shutil.rmtree(folder)


def test__archive_folder_with_subfolder__success(tmp_path: pathlib.Path) -> None:
    # arrange
    folder = tmp_path / "folder"
    folder.mkdir()
    subfolder = folder / "subfolder"
    subfolder.mkdir()
    file1, file2 = subfolder / "file1.txt", subfolder / "file2.txt"
    file1.write_text("content1")
    file2.write_text("content2")
    archive_name = "archive"
    archive_path = folder / f"{archive_name}.zip"

    # act
    destination_path = local_file_operation.archive_folder(
        source=folder,
        destination_folder=folder,
        archive_name=archive_name,
        write_mode=WriteMode.OVERWRITE,
        archive_format=ArchiveFormat.ZIP,
    )

    # assert
    assert_that(destination_path, equal_to(archive_path))
    assert_that(archive_path.exists(), equal_to(True))
    with zipfile.ZipFile(archive_path, "r") as zf:
        assert_that(
            sorted(zf.namelist()),
            equal_to(sorted(["subfolder/file1.txt", "subfolder/file2.txt", "subfolder/"])),
        )

    # cleanup
    shutil.rmtree(folder)


def test__archive_folder_with_modes__success(tmp_path: pathlib.Path) -> None:
    # arrange
    folder = tmp_path / "to_archive"
    folder.mkdir()
    file1, file2 = folder / "file1.txt", folder / "file2.txt"
    file1.write_text("content1")
    file2.write_text("content2")

    archieve_modes_files: list[pathlib.Path] = []

    # act
    for mode in ArchiveFormat:
        archive_name = f"archive.{mode}"
        destination_path = local_file_operation.archive_folder(
            source=folder,
            destination_folder=folder,
            archive_name=archive_name,
            write_mode=WriteMode.OVERWRITE,
            archive_format=ArchiveFormat(mode),
        )
        archieve_modes_files.append(destination_path)

    # assert
    # Check if the files are created and have content
    for file in archieve_modes_files:
        assert_that(file.exists(), equal_to(True))
        assert_that(file.stat().st_size, is_not(equal_to(0)))

    # cleanup
    shutil.rmtree(folder)


def test__unarchive_folder__success(tmp_path: pathlib.Path) -> None:
    # arrange
    folder = tmp_path / "folder"
    folder.mkdir()
    file1, file2 = folder / "file1.txt", folder / "file2.txt"
    file1.write_text("content1")
    file2.write_text("content2")
    archive_name = "archive"
    archive_path = folder / f"{archive_name}.zip"

    # Create archive
    local_file_operation.archive_folder(
        source=folder,
        destination_folder=folder,
        archive_name=archive_name,
        write_mode=WriteMode.OVERWRITE,
        archive_format=ArchiveFormat.ZIP,
    )

    # Set up destination for unarchiving
    unarchive_dest = tmp_path / "unarchive_folder"

    # act
    local_file_operation.unarchive_folder(
        archive_path=archive_path,
        destination_folder=unarchive_dest,
        write_mode=WriteMode.OVERWRITE,
    )

    # assert
    assert_that(unarchive_dest.exists(), equal_to(True))
    assert_that((unarchive_dest / "file1.txt").read_text(), equal_to("content1"))
    assert_that((unarchive_dest / "file2.txt").read_text(), equal_to("content2"))

    # cleanup
    shutil.rmtree(folder)
    shutil.rmtree(unarchive_dest)


def test__unarchive_folder_with_subfolder__success(tmp_path: pathlib.Path) -> None:
    # arrange
    folder = tmp_path / "folder"
    folder.mkdir()
    subfolder = folder / "subfolder"
    subfolder.mkdir()
    file1, file2 = subfolder / "file1.txt", subfolder / "file2.txt"
    file1.write_text("content1")
    file2.write_text("content2")
    archive_name = "archive"
    archive_path = folder / f"{archive_name}.zip"

    # Create archive
    local_file_operation.archive_folder(
        source=folder,
        destination_folder=folder,
        archive_name=archive_name,
        write_mode=WriteMode.OVERWRITE,
        archive_format=ArchiveFormat.ZIP,
    )

    # Set up destination for unarchiving
    unarchive_dest = tmp_path / "unarchive_folder"

    # act
    local_file_operation.unarchive_folder(
        archive_path=archive_path,
        destination_folder=unarchive_dest,
        write_mode=WriteMode.OVERWRITE,
    )

    # assert
    assert_that(unarchive_dest.exists(), equal_to(True))
    assert_that((unarchive_dest / "subfolder" / "file1.txt").read_text(), equal_to("content1"))
    assert_that((unarchive_dest / "subfolder" / "file2.txt").read_text(), equal_to("content2"))

    # cleanup
    shutil.rmtree(folder)
    shutil.rmtree(unarchive_dest)


def test__unarchive_folder_with_modes__success(tmp_path: pathlib.Path) -> None:
    # arrange
    folder = tmp_path / "to_archive"
    folder.mkdir()
    file1, file2 = folder / "file1.txt", folder / "file2.txt"
    file1.write_text("content1")
    file2.write_text("content2")

    unarchive_dest_base = tmp_path / "unarchive_test"

    # act and assert for each format
    for mode in ArchiveFormat:
        # Archive and unarchive each format
        archive_name = f"archive.{mode}"
        archive_path = local_file_operation.archive_folder(
            source=folder,
            destination_folder=folder,
            archive_name=archive_name,
            write_mode=WriteMode.OVERWRITE,
            archive_format=ArchiveFormat(mode),
        )

        # Set specific unarchive destination for each format
        unarchive_dest = unarchive_dest_base / mode
        unarchive_dest.mkdir(parents=True, exist_ok=True)

        # Perform unarchiving
        local_file_operation.unarchive_folder(
            archive_path=archive_path,
            destination_folder=unarchive_dest,
            write_mode=WriteMode.OVERWRITE,
        )

        # Validate unarchived content
        assert_that(unarchive_dest.exists(), equal_to(True))
        assert_that((unarchive_dest / "file1.txt").read_text(), equal_to("content1"))
        assert_that((unarchive_dest / "file2.txt").read_text(), equal_to("content2"))

        # Cleanup for next iteration
        shutil.rmtree(unarchive_dest)

    # final cleanup
    shutil.rmtree(folder)


def test__copy__success(tmp_path: pathlib.Path) -> None:
    # arrange
    source = tmp_path / "source"
    source.mkdir()
    # make a file in the source folder
    file = source / "file.txt"
    file.write_text("content")
    destination = tmp_path / "destination"
    destination.mkdir()

    # act
    local_file_operation.copy_file(source=file, destination_folder=destination)

    # assert
    assert_that(destination.exists(), equal_to(True))
    assert_that((destination / "file.txt").read_text(), equal_to("content"))

    # cleanup
    shutil.rmtree(source)
    shutil.rmtree(destination)


def test__copy__fail(tmp_path: pathlib.Path) -> None:
    # arrange
    source = tmp_path / "source"
    destination = tmp_path / "destination"

    # act and assert
    assert_that(
        lambda: local_file_operation.copy_file(source, destination), raises(FileNotFoundError)
    )


def test__move__success(tmp_path: pathlib.Path) -> None:
    # arrange
    source = tmp_path / "source"
    source.mkdir()
    # make a file in the source folder
    file = source / "file.txt"
    file.write_text("content")
    destination = tmp_path / "destination"
    destination.mkdir()

    # act
    local_file_operation.move_file(file, destination)

    # assert
    assert_that(destination.exists(), equal_to(True))
    assert_that((destination / "file.txt").read_text(), equal_to("content"))
    assert_that(file.exists(), equal_to(False))

    # cleanup
    shutil.rmtree(destination)


def test__move__fail(tmp_path: pathlib.Path) -> None:
    # arrange
    source = tmp_path / "source"
    destination = tmp_path / "destination"

    # act and assert
    assert_that(
        lambda: local_file_operation.move_file(source, destination), raises(FileNotFoundError)
    )
