import http
import typing as t

import fastapi
from fastapi import Depends

from src.adapter.repository.poi import POIRepository
from src.domain.location import Location
from src.service.client import dep
from src.service.client.schema.poi import POIResponse, SearchByLocation
from src.usecase.poi_search_usecase import POISearchUsecase
from src.usecase.protocol.repo.session import PSession

router = fastapi.APIRouter(tags=["Poi"])


@router.api_route(
    "/v1/poi",
    methods=["POST"],
    status_code=http.HTTPStatus.OK,
    response_model=list[POIResponse],
)
def get_poi(
    query: SearchByLocation,
    db: t.Annotated[PSession, Depends(dep.session_manager)],
) -> list[POIResponse]:
    session = db.get_session()

    use_case = POISearchUsecase(
        poi_search_repository=POIRepository(session),
    )

    location = Location(latitude=query.latitude, longitude=query.longitude)

    pois = use_case.location_search_radius_meters(location, query.radius, query.category)
    db.close_session()
    return [POIResponse.from_domain(poi) for poi in pois]
