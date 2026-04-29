# ruff: noqa: ERA001
import pathlib
import tempfile
from typing import TYPE_CHECKING

import typer
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_fixed

from src.service.bootstrap import dep
from src.usecase.etl.ingest_house_usecase import IngestHouseUsecase
from src.usecase.etl.ingest_poi_usecase import IngestPOIUsecase
from src.usecase.etl.upload_buildings_usecase import UploadBuildingsUsecase
from src.usecase.etl.upload_crime_usecase import UploadCrimeUsecase
from src.usecase.etl.upload_epc_usecase import UploadEPCUsecase
from src.usecase.etl.upload_house_usecase import UploadHousesUsecase
from src.usecase.etl.upload_school_usecase import UploadSchoolUsecase

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

app = typer.Typer()
building_fetchers = [
    dep.get_uprn_building_fetcher(),
    dep.get_epc_building_fetcher(),
    dep.get_school_building_fetcher(),
    dep.get_historic_house_price_building_fetcher(),
]


def process_building_fetcher(building_fetcher_index: int) -> None:
    building_fetcher = building_fetchers[building_fetcher_index]
    session_manager = dep.session_manager()

    session: Session = session_manager.get_session()
    use_case = UploadBuildingsUsecase(
        building_repo=dep.get_building_repo(session),
        etl_job_repo=dep.get_etl_job_repo(session),
        building_fetcher=building_fetcher,
    )

    if use_case.skip_job(building_fetcher=building_fetcher.__class__.__name__):
        typer.echo(f"Skipping building upload for {building_fetcher.__class__.__name__}")
        return

    etl_job = use_case.create_etl_job(building_fetcher=building_fetcher.__class__.__name__)
    etl_job = use_case.start_etl_job(etl_job)
    try:
        typer.echo(f"Uploading buildings for {building_fetcher.__class__.__name__}")
        use_case.upload_latest_buildings()
        use_case.complete_etl_job(etl_job)
    except Exception as e:
        use_case.fail_etl_job(etl_job)
        typer.echo(f"Failed to upload buildings for {building_fetcher.__class__.__name__}")
        typer.echo(f"Error: {e}")
        raise

    session_manager.close_session()


@retry(stop=stop_after_attempt(5), wait=wait_fixed(5))
def bootstrap_buildings() -> None:
    for building_fetcher in building_fetchers:
        process_building_fetcher(building_fetcher_index=building_fetchers.index(building_fetcher))

    typer.echo("Building upload complete")


@retry(stop=stop_after_attempt(5), wait=wait_fixed(5))
def bootstrap_transactions() -> None:
    session_manager = dep.session_manager()
    session = session_manager.get_session()

    use_case = UploadHousesUsecase(
        house_repo=dep.get_house_repo(session),
        building_repo=dep.get_building_repo(session),
        house_transaction_repo=dep.get_house_transaction_repo(session),
        etl_job_repo=dep.get_etl_job_repo(session),
        house_transaction_fetcher=dep.get_house_transaction_fetcher(),
    )

    if use_case.skip_job():
        typer.echo("Skipping house transaction upload")
        return

    etl_job = use_case.create_etl_job()
    etl_job = use_case.start_etl_job(etl_job)
    try:
        typer.echo("Uploading house transactions")
        use_case.upload_house_transactions()
        use_case.complete_etl_job(etl_job)
    except Exception as e:
        use_case.fail_etl_job(etl_job)
        typer.echo("Failed to upload house transactions")
        typer.echo(f"Error: {e}")
        raise

    session_manager.close_session()

    typer.echo("House transaction upload complete")


@retry(stop=stop_after_attempt(5), wait=wait_fixed(5))
def bootstrap_epcs() -> None:
    session_manager = dep.session_manager()
    session = session_manager.get_session()

    use_case = UploadEPCUsecase(
        building_repo=dep.get_building_repo(session),
        epc_repo=dep.get_epc_repo(session),
        etl_job_repo=dep.get_etl_job_repo(session),
        epc_fetcher=dep.get_epc_fetcher(),
    )

    if use_case.skip_job():
        typer.echo("Skipping EPC upload")
        return

    etl_job = use_case.create_etl_job()
    etl_job = use_case.start_etl_job(etl_job)

    try:
        typer.echo("Uploading EPCs")
        use_case.upload_epc()
        use_case.complete_etl_job(etl_job)
    except Exception as e:
        use_case.fail_etl_job(etl_job)
        typer.echo("Failed to upload EPCs")
        typer.echo(f"Error: {e}")
        raise


@retry(stop=stop_after_attempt(5), wait=wait_fixed(5))
def bootstrap_school() -> None:
    session_manager = dep.session_manager()
    session = session_manager.get_session()

    use_case = UploadSchoolUsecase(
        building_repo=dep.get_building_repo(session),
        school_repo=dep.get_school_repo(session),
        school_rating_repo=dep.get_school_rating_repo(session),
        etl_job_repo=dep.get_etl_job_repo(session),
        school_fetcher=dep.get_school_fetcher(),
    )

    if use_case.skip_job():
        typer.echo("Skipping school upload")
        return

    etl_job = use_case.create_etl_job()
    etl_job = use_case.start_etl_job(etl_job)

    try:
        typer.echo("Uploading Schools")
        use_case.upload_schools()
        use_case.complete_etl_job(etl_job)
    except Exception as e:
        use_case.fail_etl_job(etl_job)
        typer.echo("Failed to upload Schools")
        typer.echo(f"Error: {e}")
        raise


@retry(stop=stop_after_attempt(5), wait=wait_fixed(5))
def bootstrap_crime() -> None:
    session_manager = dep.session_manager()
    session = session_manager.get_session()

    use_case = UploadCrimeUsecase(
        crime_repo=dep.get_crime_repo(session),
        etl_job_repo=dep.get_etl_job_repo(session),
        crime_fetcher=dep.get_crime_fetcher(),
    )

    if use_case.skip_job():
        typer.echo("Skipping crime upload")
        return

    etl_job = use_case.create_etl_job()
    etl_job = use_case.start_etl_job(etl_job)

    try:
        typer.echo("Uploading Crimes")
        use_case.upload_crime()
        use_case.complete_etl_job(etl_job)
    except Exception as e:
        use_case.fail_etl_job(etl_job)
        typer.echo("Failed to upload Crimes")
        typer.echo(f"Error: {e}")
        raise


@retry(stop=stop_after_attempt(5), wait=wait_fixed(5))
def ingest_on_the_market_houses() -> None:
    session_manager = dep.session_manager()
    session = session_manager.get_session()
    with tempfile.TemporaryDirectory() as temp_dir:
        path_dir = pathlib.Path(temp_dir)
        use_case = IngestHouseUsecase(
            etl_job_repo=dep.get_etl_job_repo(session),
            on_the_market_house_repo=dep.get_on_the_market_repo(session),
            file_repo=dep.get_file_repo(session),
            agent_repo=dep.get_agent_repo(session),
            get_scraped_house=dep.get_benhams_on_the_market_fetcher(path_dir),
            external_storage=dep.get_gcs_provider(),
            generate_content=dep.get_on_the_house_generate_content(),
        )

        if use_case.skip_job():
            typer.echo("Skipping On The Market Houses Ingestion")
            return

        etl_job = use_case.create_etl_job()
        etl_job = use_case.start_etl_job(etl_job)

        try:
            typer.echo("Upserting Agents")
            use_case.upsert_agents()
            typer.echo("Ingesting On The Market Houses")
            use_case.process_scraped_houses()
            use_case.complete_etl_job(etl_job)
        except Exception as e:
            use_case.fail_etl_job(etl_job)
            typer.echo("Failed to ingest On The Market Houses")
            typer.echo(f"Error: {e}")
            raise

    session_manager.close_session()


@retry(stop=stop_after_attempt(5), wait=wait_fixed(5))
def bootstrap_poi() -> None:
    session_manager = dep.session_manager()
    session = session_manager.get_session()
    logger.debug("Setting up usecase")
    use_case = IngestPOIUsecase(
        etl_job_repo=dep.get_etl_job_repo(session),
        poi_repo=dep.get_poi_repo(session),
        poi_fetcher=dep.get_poi_fetcher(dep.get_poi_datasource()),
    )

    if use_case.skip_job():
        logger.debug("Skipping POI ingest as already ingested.")
        return

    etl_job = use_case.create_etl_job()
    etl_job = use_case.start_etl_job(etl_job)
    with tempfile.TemporaryDirectory() as temp_dir:
        path = pathlib.Path(temp_dir)
        try:
            logger.debug("Downloading POI")
            path_to_dir = use_case.download_poi(path)
            logger.debug("Extracting POI")
            df_poi = use_case.extract_data(path_to_dir)
            logger.debug("Transforming POI")
            pois = use_case.transform_data(df_poi)
            logger.debug("Loading POI")
            use_case.load_data(pois)
            use_case.complete_etl_job(etl_job)
        except Exception as e:
            use_case.fail_etl_job(etl_job)
            logger.error("Failed to ingest POI", error=e)
            raise
        finally:
            session_manager.close_session()


if __name__ == "__main__":
    ingest_on_the_market_houses()
    bootstrap_poi()
    bootstrap_school()
    bootstrap_crime()
    bootstrap_transactions()
    bootstrap_buildings()
    bootstrap_epcs()
