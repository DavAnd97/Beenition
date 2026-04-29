import datetime

from src.domain import epc as domain_epc
from src.domain import etl as domain_etl
from src.domain import location as domain_location
from src.usecase.etl.base_etl_usecase import BaseETLUseCase
from src.usecase.protocol.etl.epc_fetcher import PEpcFetcher
from src.usecase.protocol.repo.entity import PCRUDRepository


class UploadEPCUsecase(BaseETLUseCase):
    etl_job_name = "upload_epc"
    skip_time = datetime.timedelta(days=30)

    def __init__(
        self,
        building_repo: PCRUDRepository[domain_location.Building],
        epc_repo: PCRUDRepository[domain_epc.Epc],
        etl_job_repo: PCRUDRepository[domain_etl.ETLJob],
        epc_fetcher: PEpcFetcher,
    ) -> None:
        self._building_repo = building_repo
        self._epc_repo = epc_repo
        self.epc_fetcher = epc_fetcher
        super().__init__(etl_job_repo)

    def upload_epc(self) -> None:
        building: domain_location.Building
        epc: domain_epc.Epc
        epcs = []
        buildings = []
        for index, (building, epc) in enumerate(self.epc_fetcher.get_epc()):
            epcs.append(epc)
            buildings.append(building)
            if index % 100_000 == 0:
                # Remove any duplicates by id
                buildings = list({building.id: building for building in buildings}.values())
                self._building_repo.update_many(buildings)
                for set_epc in epcs:
                    if db_epc := self._epc_repo.get(
                        current_energy_rating=set_epc.current_energy_rating,
                        potential_energy_rating=set_epc.potential_energy_rating,
                        building_id=set_epc.building_id.value,
                        inspection_date=set_epc.inspection_date,
                    ):
                        epc_copy = set_epc.model_copy(update={"id": db_epc.id})
                        self._epc_repo.update(epc_copy)
                    else:
                        self._epc_repo.create(set_epc)
                buildings = []
                epcs = []
        buildings = list({building.id: building for building in buildings}.values())
        self._building_repo.update_many(buildings)
        for epc in epcs:
            if db_epc := self._epc_repo.get(
                current_energy_rating=epc.current_energy_rating,
                potential_energy_rating=epc.potential_energy_rating,
                building_id=epc.building_id.value,
                inspection_date=epc.inspection_date,
            ):
                epc_copy = epc.model_copy(update={"id": db_epc.id})
                self._epc_repo.update(epc_copy)
            else:
                self._epc_repo.create(epc)
