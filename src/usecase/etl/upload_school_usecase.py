import datetime

from src.domain import etl as domain_etl
from src.domain import location as domain_location
from src.domain import school as domain_school
from src.usecase.etl.base_etl_usecase import BaseETLUseCase
from src.usecase.protocol.etl.school_fetcher import PSchoolFetcher
from src.usecase.protocol.repo.entity import PBatchCRUDRepository, PCRUDRepository


class UploadSchoolUsecase(BaseETLUseCase):
    etl_job_name = "upload_school"
    skip_time = datetime.timedelta(days=30)

    def __init__(
        self,
        building_repo: PBatchCRUDRepository[domain_location.Building],
        school_repo: PBatchCRUDRepository[domain_school.School],
        school_rating_repo: PBatchCRUDRepository[domain_school.SchoolRating],
        etl_job_repo: PCRUDRepository[domain_etl.ETLJob],
        school_fetcher: PSchoolFetcher,
    ) -> None:
        self._building_repo = building_repo
        self._school_repo = school_repo
        self._school_rating_repo = school_rating_repo
        self.school_fetcher = school_fetcher
        super().__init__(etl_job_repo)

    def create_building(self, building: domain_location.Building) -> domain_location.Building:
        return self._building_repo.create(building)

    def upload_schools(self) -> None:
        building: domain_location.Building
        school: domain_school.School
        school_rating: domain_school.SchoolRating | None

        create_buildings = []
        create_schools = []
        create_school_ratings = []

        for counter, (building, school, school_rating) in enumerate(
            self.school_fetcher.get_school()
        ):
            create_buildings.append(building)
            create_schools.append(school)

            if school_rating:
                create_school_ratings.append(school_rating)

            if counter % 10_000 == 0:
                # Remove duplicate buildings
                create_buildings = list(
                    {building.id.value: building for building in create_buildings}.values()
                )

                self._building_repo.upsert_many(create_buildings)

                self._school_repo.upsert_many(create_schools)
                self._school_rating_repo.upsert_many(create_school_ratings)
                create_buildings = []
                create_schools = []
                create_school_ratings = []

        create_buildings = list(
            {building.id.value: building for building in create_buildings}.values()
        )
        self._building_repo.upsert_many(create_buildings)
        self._school_repo.upsert_many(create_schools)
        self._school_rating_repo.upsert_many(create_school_ratings)
