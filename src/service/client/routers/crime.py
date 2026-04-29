import http
import typing as t

import fastapi
from fastapi import Depends

from src.adapter.geocode.geopy import Geopy
from src.adapter.repository.crime import CrimeRepository
from src.adapter.repository.file import FileRepository
from src.adapter.repository.house import AgentRepository, OnTheMarketRepository
from src.domain.house import OnTheMarketHouseId
from src.domain.location import Location
from src.service.client import dep
from src.service.client.schema.crime import (
    CrimeSchemaResponse,
    SearchByLocation,
    SearchByOnTheMarketId,
)
from src.usecase.crime_search_usecase import CrimeSearchUseCase
from src.usecase.on_the_market_search_usecase import OnTheMarketSearchUsecase
from src.usecase.protocol.repo.session import PSession

router = fastapi.APIRouter(tags=["Crime"])


@router.api_route(
    "/v1/crime",
    methods=["POST"],
    status_code=http.HTTPStatus.OK,
    response_model=list[CrimeSchemaResponse],
)
def search_crime(
    query: SearchByLocation,
    db: t.Annotated[PSession, Depends(dep.session_manager)],  # type: ignore
) -> list[CrimeSchemaResponse]:
    session = db.get_session()

    crime_usecase = CrimeSearchUseCase(
        crime_repo=CrimeRepository(session),
    )

    location = Location(latitude=query.latitude, longitude=query.longitude)

    crimes = crime_usecase.location_search_radius_meters(location, query.radius, query.since)
    db.close_session()
    return [CrimeSchemaResponse.from_domain(crime) for crime in crimes]


@router.api_route(
    "/v1/crime/by_on_the_market_house_id",
    methods=["POST"],
    status_code=http.HTTPStatus.OK,
    response_model=list[CrimeSchemaResponse],
)
def search_crime_by_on_the_market_house_id(
    query: SearchByOnTheMarketId,
    db: t.Annotated[PSession, Depends(dep.session_manager)],  # type: ignore
    gcs_provider: dep.GCS = Depends(dep.gcs_provider),  # type: ignore
) -> list[CrimeSchemaResponse]:
    session = db.get_session()

    on_the_market_usecase = OnTheMarketSearchUsecase(
        on_the_market_search_repository=OnTheMarketRepository(session),
        file_repo=FileRepository(session),
        agent_repo=AgentRepository(session),
        external_file_dir=gcs_provider,
        geocode=Geopy(),
    )

    crime_usecase = CrimeSearchUseCase(
        crime_repo=CrimeRepository(session),
    )

    if search_result := on_the_market_usecase.get(OnTheMarketHouseId.from_uuid(query.id)):
        crimes = crime_usecase.location_search_radius_meters(
            search_result.house.location, query.radius, query.since
        )
        db.close_session()
        return [CrimeSchemaResponse.from_domain(crime) for crime in crimes]

    raise fastapi.HTTPException(
        status_code=http.HTTPStatus.NOT_FOUND,
        detail="OnTheMarketHouse not found",
    )
