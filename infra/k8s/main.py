from cdk8s import App, Chart
from cdk8s_plus_28 import EnvValue, Ingress

from infra.k8s.app.api import API
from infra.k8s.app.bootstrap import Bootstrap
from infra.k8s.app.metabase import Metabase
from infra.k8s.app.portal import Portal
from infra.k8s.app.postgres import Postgres
from infra.k8s.app.vision_llm import VisionLLM
from infra.k8s.util.enviroment import Environment
from src.common.config import Mode

if __name__ == "__main__":
    app: App
    env: Mode
    settings: dict[str, EnvValue]
    environment_ingress: Ingress
    chart: Chart

    with Environment(
        Mode.PROD, "beenition-static-ip", domains=["beenition.com", "api.beenition.com"]
    ) as (
        app,
        env,
        settings,
        environment_ingress,
        chart,
    ):
        Portal(environment_ingress=environment_ingress, chart=chart)
        postgres = Postgres(chart=chart)
        vision_llm = VisionLLM(chart=chart)
        API(
            environment_ingress=environment_ingress,
            chart=chart,
            postgres_service=postgres.service,
            llm_vision_service=vision_llm.service,
        )
        Bootstrap(chart=chart, postgres_service=postgres.service)
        Metabase(environment_ingress=environment_ingress, chart=chart)
