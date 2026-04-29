import http
import typing as t
import uuid

import fastapi
from fastapi import Depends

from src.adapter.geocode.google import GoogleGeocode
from src.adapter.repository.file import FileRepository
from src.adapter.repository.house import AgentRepository, OnTheMarketRepository
from src.domain.house import OnTheMarketHouseId
from src.service.client import dep
from src.usecase.on_the_market_search_usecase import (
    OnTheMarketSearchUsecase,
    SearchResult,
    SearchSchema,
)
from src.usecase.protocol.repo.session import PSession

router = fastapi.APIRouter(tags=["Search"])


@router.api_route(
    "/v1/search",
    methods=["POST"],
    status_code=http.HTTPStatus.OK,
)
def search(
    search_query: SearchSchema,
    db: t.Annotated[PSession, Depends(dep.session_manager)],  # type: ignore
    gcs_provider: dep.GCS = Depends(dep.gcs_provider),  # type: ignore
) -> list[SearchResult]:
    session = db.get_session()

    use_case = OnTheMarketSearchUsecase(
        on_the_market_search_repository=OnTheMarketRepository(session),
        file_repo=FileRepository(session),
        agent_repo=AgentRepository(session),
        external_file_dir=gcs_provider,
        geocode=GoogleGeocode(),
    )

    results = use_case.search(search_query)

    db.close_session()

    return results


@router.api_route(
    "/v1/list",
    methods=["GET"],
    status_code=http.HTTPStatus.OK,
)
def list_data(
    db: t.Annotated[PSession, Depends(dep.session_manager)],  # type: ignore
    gcs_provider: dep.GCS = Depends(dep.gcs_provider),  # type: ignore
) -> list[SearchResult]:
    session = db.get_session()

    use_case = OnTheMarketSearchUsecase(
        on_the_market_search_repository=OnTheMarketRepository(session),
        file_repo=FileRepository(session),
        agent_repo=AgentRepository(session),
        external_file_dir=gcs_provider,
        geocode=GoogleGeocode(),
    )

    results = use_case.get_list(10)

    db.close_session()

    return results


@router.api_route(
    "/v1/get",
    methods=["GET"],
    status_code=http.HTTPStatus.OK,
)
def get(
    id: uuid.UUID,
    db: t.Annotated[PSession, Depends(dep.session_manager)],
    gcs_provider: dep.GCS = Depends(dep.gcs_provider),  # type: ignore
) -> SearchResult | None:
    session = db.get_session()

    use_case = OnTheMarketSearchUsecase(
        on_the_market_search_repository=OnTheMarketRepository(session),
        file_repo=FileRepository(session),
        agent_repo=AgentRepository(session),
        external_file_dir=gcs_provider,
        geocode=GoogleGeocode(),
    )

    results = use_case.get(OnTheMarketHouseId.from_uuid(id))

    db.close_session()

    return results
