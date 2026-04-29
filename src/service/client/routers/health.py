import http
import typing as t

import fastapi
from fastapi import Depends

from src.service.client import dep
from src.service.client.schema import health as health_schema
from src.usecase.protocol.repo.session import PSession

router = fastapi.APIRouter(tags=["Health"])


@router.api_route(
    "/v1/liveness",
    methods=["GET", "HEAD"],
    status_code=http.HTTPStatus.OK,
    response_model=health_schema.HealthCheckOutSchema,
)
def liveness() -> health_schema.HealthCheckOutSchema:
    return health_schema.HealthCheckOutSchema()


@router.api_route(
    "/v1/readiness",
    methods=["GET", "HEAD"],
    status_code=http.HTTPStatus.OK,
    response_model=health_schema.HealthCheckOutSchema,
)
def readiness(
    db: t.Annotated[PSession, Depends(dep.session_manager)],
) -> health_schema.HealthCheckOutSchema:
    # Check that we can connect to each of our external services
    db_connection: bool = db.check_connection()
    if all([db_connection]):
        return health_schema.HealthCheckOutSchema()
    raise fastapi.HTTPException(
        status_code=http.HTTPStatus.SERVICE_UNAVAILABLE,
        detail=http.HTTPStatus.SERVICE_UNAVAILABLE.phrase,
    )
