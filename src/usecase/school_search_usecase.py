import pathlib
import tempfile
import typing as t
import uuid

from src.common.config import config
from src.common.local_file_operation import generate_hash
from src.domain.file import File, FileId, FileType, StorageType
from src.domain.location import Building, Location
from src.domain.school import School, SchoolId, SchoolOpen, SchoolRating
from src.domain.types import URI, URL
from src.usecase.protocol.external_data_directory import PExternalDataDirectory
from src.usecase.protocol.get_school_report import PGetSchoolReport, Report
from src.usecase.protocol.repo.entity import PCRUDRepository
from src.usecase.protocol.repo.school import PSchoolRepo


class SchoolSearchUsecase:
    FILE_DATA_LOCATION = URI(f"school_reports/{config.MODE}/")

    def __init__(
        self,
        school_repo: PSchoolRepo,
        school_ratings_repo: PCRUDRepository[SchoolRating],
        building_repo: PCRUDRepository[Building],
        school_report: PGetSchoolReport,
        file_repo: PCRUDRepository[File],
        external_storage: PExternalDataDirectory,
    ) -> None:
        self.school_repo = school_repo
        self.school_ratings_repo = school_ratings_repo
        self.building_repo = building_repo
        self.school_report = school_report
        self.file_repo = file_repo
        self.external_storage = external_storage

    def upload_report(self, report: Report, school: School) -> File:
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = pathlib.Path(temp_dir)
            file_name = f"{school.registration_number}-{uuid.uuid4()}.pdf"
            file_location = folder / file_name
            report.file(file_location)
            file_hash = generate_hash(pathlib.Path(file_location))

            # Check if the file already exists
            existing_file = self.file_repo.get(
                file_hash=file_hash,
                model_entity_uuid_ref=school.id.value,
                model_entity_prefix_ref=SchoolId.entity_id_prefix,
            )
            if existing_file:
                return existing_file

            # Upload the file to the file repo
            self.external_storage.upload_file_or_folder(
                source=file_location, file_path=URI(self.FILE_DATA_LOCATION + file_name)
            )
            # Create a file object
            file = File(
                id=FileId.new(),
                storage_path=URI(self.FILE_DATA_LOCATION + file_name),
                storage_type=StorageType.GCP,
                file_type=FileType.PDF,
                extension="pdf",
                model_entity_prefix_ref=SchoolId.entity_id_prefix,
                model_entity_uuid_ref=school.id.value,
                file_hash=file_hash,
                active=True,
            )
            return self.file_repo.create(file)

    def get_offsted_rating_pdf(self, registration_number: str) -> URL | None:
        school = self.school_repo.get(registration_number=registration_number)
        if not school:
            raise ValueError("School not found")
        reports = self.school_report.get_reports(school_registration_number=registration_number)
        latest_report: Report | None = None
        if reports:
            # Get all reports that are of type School Inspection
            school_inspection_reports: list[Report] = list(
                filter(lambda x: x.report_type == "School Inspection", reports)
            )
            if len(school_inspection_reports) > 0:
                # Remove reports that do not have a date of inspection
                filtered_reports: list[Report] = list(
                    filter(lambda x: x.report_date is not None, school_inspection_reports)
                )
                if len(filtered_reports) > 0:
                    latest_report = max(filtered_reports, key=lambda x: x.report_date)  # type: ignore

                else:
                    latest_report = school_inspection_reports[0]
        if latest_report:
            file = self.upload_report(latest_report, school)
            return self.external_storage.create_public_url(file.storage_path, ttl=None)
        return None

    def location_search_radius_meters(
        self, location: Location, radius: float
    ) -> t.Iterator[tuple[School, Building, SchoolRating | None]]:
        schools = self.school_repo.location_search_radius_meters(location=location, radius=radius)
        for school in schools:
            building = self.building_repo.get_by_id(school.building_id)
            ratings: list[SchoolRating] = list(
                self.school_ratings_repo.list(school_id=school.id.value)
            )
            if ratings:
                # Date of inspection can be None so filter out those
                filtered_ratings = list(filter(lambda x: x.date_of_inspection is not None, ratings))
                if len(filtered_ratings) > 0:
                    latest_rating = max(filtered_ratings, key=lambda x: x.date_of_inspection)  # type: ignore
                elif len(ratings) > 0:
                    latest_rating = ratings[0]
                else:
                    latest_rating = None
            else:
                latest_rating = None
            # Ensure that the school is open
            if school.school_open == SchoolOpen.OPEN and building:
                yield school, building, latest_rating

    def get_school(self, school_id: SchoolId) -> School | None:
        return self.school_repo.get_by_id(school_id)
