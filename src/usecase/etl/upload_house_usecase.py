import datetime

from src.domain import etl as domain_etl
from src.domain import house as domain_house
from src.domain import location as domain_location
from src.usecase.etl.base_etl_usecase import BaseETLUseCase
from src.usecase.protocol.etl.house_transaction_fetcher import PHouseTransactionFetcher
from src.usecase.protocol.repo.entity import PCRUDRepository


class UploadHousesUsecase(BaseETLUseCase):
    etl_job_name = "upload_houses"
    skip_time = datetime.timedelta(days=30)

    def __init__(
        self,
        house_repo: PCRUDRepository[domain_house.House],
        building_repo: PCRUDRepository[domain_location.Building],
        house_transaction_repo: PCRUDRepository[domain_house.HouseTransaction],
        etl_job_repo: PCRUDRepository[domain_etl.ETLJob],
        house_transaction_fetcher: PHouseTransactionFetcher,
    ) -> None:
        self._house_repo = house_repo
        self._building_repo = building_repo
        self._house_transaction_repo = house_transaction_repo
        self.house_transaction_fetcher = house_transaction_fetcher
        super().__init__(etl_job_repo)

    def create_building(self, building: domain_location.Building) -> domain_location.Building:
        return self._building_repo.create(building)

    def create_house(
        self, house: domain_house.House, building: domain_location.Building
    ) -> domain_house.House:
        if not self._building_repo.get(registration_number=building.registration_number):
            self.create_building(building)
        return self._house_repo.create(house)

    def create_transactions(
        self,
        house_transaction: domain_house.HouseTransaction,
        house: domain_house.House,
        building: domain_location.Building,
    ) -> domain_house.HouseTransaction:
        # Check if house exists in house table
        linked_house = self._house_repo.get(
            building_id=building.id.value,
        )
        if not linked_house:
            linked_house = self.create_house(house, building)

        return self._house_transaction_repo.create(
            house_transaction.model_copy(update={"house_id": linked_house.id})
        )

    def upload_house_transactions(self) -> None:
        building: domain_location.Building
        house: domain_house.House
        house_transactions: domain_house.HouseTransaction
        for (
            building,
            house,
            house_transactions,
        ) in self.house_transaction_fetcher.get_transactions():
            self.create_transactions(house_transactions, house, building)
