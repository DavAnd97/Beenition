import http
import typing as t

import fastapi
from fastapi import Depends

from src.adapter.geocode.geopy import Geopy
from src.adapter.repository.file import FileRepository
from src.adapter.repository.house import AgentRepository, OnTheMarketRepository
from src.adapter.repository.location import BuildingRepository
from src.adapter.repository.school import SchoolRatingRepository, SchoolRepository
from src.domain.house import OnTheMarketHouseId
from src.domain.location import Location
from src.domain.school import SchoolId
from src.service.client import dep
from src.service.client.schema.school import (
    OffstedRatingPdfResponse,
    SchoolSchemaResponse,
    SearchByLocation,
    SearchByOnTheMarketId,
    SearchBySchoolId,
)
from src.usecase.on_the_market_search_usecase import OnTheMarketSearchUsecase
from src.usecase.protocol.repo.session import PSession
from src.usecase.school_search_usecase import SchoolSearchUsecase

if t.TYPE_CHECKING:
    from src.domain.types import URL

router = fastapi.APIRouter(tags=["School"])


@router.api_route(
    "/v1/school",
    methods=["POST"],
    status_code=http.HTTPStatus.OK,
    response_model=list[SchoolSchemaResponse],
)
def search_school(
    query: SearchByLocation,
    db: t.Annotated[PSession, Depends(dep.session_manager)],
    gcs_provider: dep.GCS = Depends(dep.gcs_provider),  # type: ignore
    school_report: dep.ReportAPI = Depends(dep.school_report),  # type: ignore
) -> list[SchoolSchemaResponse]:
    session = db.get_session()

    use_case = SchoolSearchUsecase(
        school_repo=SchoolRepository(session),
        school_ratings_repo=SchoolRatingRepository(session),
        building_repo=BuildingRepository(session),
        file_repo=FileRepository(session),
        external_storage=gcs_provider,
        school_report=school_report,
    )

    location = Location(latitude=query.latitude, longitude=query.longitude)

    schools = use_case.location_search_radius_meters(location, query.radius)
    db.close_session()
    return [
        SchoolSchemaResponse.from_domain(school, building, rating)
        for school, building, rating in schools
    ]


@router.api_route(
    "/v1/school/by_on_the_market_house_id",
    methods=["POST"],
    status_code=http.HTTPStatus.OK,
    response_model=list[SchoolSchemaResponse],
)
def search_school_by_on_the_market_house_id(
    query: SearchByOnTheMarketId,
    db: t.Annotated[PSession, Depends(dep.session_manager)],  # type: ignore
    gcs_provider: dep.GCS = Depends(dep.gcs_provider),  # type: ignore
    school_report: dep.ReportAPI = Depends(dep.school_report),  # type: ignore
) -> list[SchoolSchemaResponse]:
    session = db.get_session()

    on_the_market_usecase = OnTheMarketSearchUsecase(
        on_the_market_search_repository=OnTheMarketRepository(session),
        file_repo=FileRepository(session),
        agent_repo=AgentRepository(session),
        external_file_dir=gcs_provider,
        geocode=Geopy(),
    )

    school_usecase = SchoolSearchUsecase(
        school_repo=SchoolRepository(session),
        school_ratings_repo=SchoolRatingRepository(session),
        building_repo=BuildingRepository(session),
        file_repo=FileRepository(session),
        external_storage=gcs_provider,
        school_report=school_report,
    )

    if search_result := on_the_market_usecase.get(OnTheMarketHouseId.from_uuid(query.id)):
        schools = school_usecase.location_search_radius_meters(
            search_result.house.location, query.radius
        )
        db.close_session()
        return [
            SchoolSchemaResponse.from_domain(school, building, rating)
            for school, building, rating in schools
        ]

    raise fastapi.HTTPException(
        status_code=http.HTTPStatus.NOT_FOUND,
        detail="OnTheMarketHouse not found",
    )


@router.api_route(
    "/v1/school/get_offsted_rating",
    methods=["POST"],
    status_code=http.HTTPStatus.OK,
    response_model=OffstedRatingPdfResponse,
)
def get_offsted_rating_pdf(
    query: SearchBySchoolId,
    db: t.Annotated[PSession, Depends(dep.session_manager)],  # type: ignore
    gcs_provider: dep.GCS = Depends(dep.gcs_provider),  # type: ignore
    school_report: dep.ReportAPI = Depends(dep.school_report),  # type: ignore
) -> OffstedRatingPdfResponse:
    session = db.get_session()

    school_usecase = SchoolSearchUsecase(
        school_repo=SchoolRepository(session),
        school_ratings_repo=SchoolRatingRepository(session),
        building_repo=BuildingRepository(session),
        file_repo=FileRepository(session),
        external_storage=gcs_provider,
        school_report=school_report,
    )

    school_id = SchoolId.from_uuid(query.school_id)
    school = school_usecase.get_school(school_id)
    # Check if the school exists
    if not school:
        raise fastapi.HTTPException(
            status_code=http.HTTPStatus.NOT_FOUND,
            detail="School not found",
        )
    if not school.registration_number:
        raise fastapi.HTTPException(
            status_code=http.HTTPStatus.NOT_FOUND,
            detail="School registration number not found",
        )
    url: URL | None = school_usecase.get_offsted_rating_pdf(school.registration_number)

    db.close_session()
    if url:
        return OffstedRatingPdfResponse(url=url)
    raise fastapi.HTTPException(
        status_code=http.HTTPStatus.NOT_FOUND,
        detail="Could not find PDF",
    )
