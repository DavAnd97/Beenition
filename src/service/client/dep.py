from typing import Annotated

from fastapi import Depends

from src.adapter.data_source.uk.school.report.report_api import ReportAPI
from src.adapter.file_operation.gcs import GCS
from src.adapter.http.http_httpx import HttpHttpx
from src.adapter.session.postgresql_session_manager import PostgreSQLSessionManager
from src.common import config as common_config
from src.usecase.protocol.repo.session import PSession


def session_manager() -> PSession:
    return PostgreSQLSessionManager(db_url=common_config.config.DB_CONFIG.sqlalchemy_url)


def gcs_provider() -> GCS:
    return GCS(
        bucket_name=common_config.config.GCS_CONFIG.BUCKET_NAME,
        project_id=common_config.config.GCS_CONFIG.PROJECT_ID,
    )


def http_client() -> HttpHttpx:
    return HttpHttpx()


def school_report(http_provider: Annotated[HttpHttpx, Depends(http_client)]) -> ReportAPI:
    return ReportAPI(http_provider=http_provider)
