from cdk8s import Size, Chart, Duration, Cron
from cdk8s_plus_28 import (
    ContainerProps,
    Service,
    ContainerResources,
    CpuResources,
    Cpu,
    MemoryResources,
    ContainerSecurityContextProps,
    EnvValue,
    CronJob,
    ServiceAccount,
    ConcurrencyPolicy,
)

from infra.k8s.util.image import get_image_by_tag


class Bootstrap:
    def __init__(self, chart: Chart, postgres_service: Service):
        service_account = ServiceAccount(
            chart,
            "bootstrap-service-account",
            automount_token=True,
            metadata={"name": "bootstrap-service-account"},
        )

        deploy = CronJob(
            chart,
            "bootstrap-deployment",
            schedule=Cron.daily(),
            concurrency_policy=ConcurrencyPolicy.FORBID,
            init_containers=[
                ContainerProps(
                    name="alembic",
                    image=get_image_by_tag("main"),
                    env_variables={
                        "MODE": EnvValue.from_value("prod"),
                        "DB_CONFIG__HOST": EnvValue.from_value(postgres_service.name),
                        "DB_CONFIG__USER": EnvValue.from_value("beenition"),
                        "DB_CONFIG__PASSWORD": EnvValue.from_value("beenition"),
                        "DB_CONFIG__DATABASE": EnvValue.from_value("beenition"),
                    },
                    command=["bash", "-c", "poetry run alembic upgrade head"],
                    resources=ContainerResources(
                        cpu=CpuResources(request=Cpu.millis(100)),
                        memory=MemoryResources(
                            limit=Size.mebibytes(128), request=Size.mebibytes(128)
                        ),
                    ),
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                )
            ],
            containers=[
                ContainerProps(
                    name="bootstrap",
                    # volume_mounts=VolumeMount.,
                    image=get_image_by_tag("main"),
                    resources=ContainerResources(
                        cpu=CpuResources(request=Cpu.millis(100), limit=Cpu.millis(2000)),
                        memory=MemoryResources(request=Size.mebibytes(128)),
                    ),
                    env_variables={
                        "MODE": EnvValue.from_value("prod"),
                        "DB_CONFIG__HOST": EnvValue.from_value(postgres_service.name),
                        "DB_CONFIG__USER": EnvValue.from_value("beenition"),
                        "DB_CONFIG__PASSWORD": EnvValue.from_value("beenition"),
                        "DB_CONFIG__DATABASE": EnvValue.from_value("beenition"),
                        "NEW_RELIC_APP_NAME": EnvValue.from_value("client-service-prod"),
                        "NEW_RELIC_CONFIG_FILE": EnvValue.from_value("newrelic.ini"),
                    },
                    command=[
                        "bash",
                        "-c",
                        "poetry run python -m src.service.bootstrap.main",
                    ],
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                ),
            ],
            automount_service_account_token=True,
            service_account=service_account,
        )
